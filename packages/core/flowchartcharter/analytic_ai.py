"""/analytic-ai contract layer — metric contracts, scoreboard, root cause.

All numeric work uses Decimal. Missing observations stay unknown; the engine
never fabricates baseline, target, or observed values.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence, Union

import yaml

SCHEMA_CONTRACT = "fcc.metric_contract.v1"
SCHEMA_SCOREBOARD = "fcc.scoreboard.v1"
SCHEMA_ROOT_CAUSE = "fcc.root_cause.v1"

DIRECTIONS = ("higher_is_better", "lower_is_better")
REQUIRED_CONTRACT_FIELDS = (
    "id",
    "baseline",
    "target",
    "unit",
    "direction",
    "source",
    "freshness",
)

_DURATION = re.compile(
    r"^P(?:(?P<days>\d+)D)?(?:T(?:(?P<hours>\d+)H)?(?:(?P<minutes>\d+)M)?(?:(?P<seconds>\d+)S)?)?$",
    re.IGNORECASE,
)
_SHORT_AGE = re.compile(r"^(?P<n>\d+)(?P<u>[dhms])$", re.IGNORECASE)


class MetricContractError(ValueError):
    """Metric contract or observation payload failed deterministic validation."""


def parse_decimal(value: Any, *, field: str) -> Decimal:
    if isinstance(value, Decimal):
        return value
    if isinstance(value, bool) or value is None:
        raise MetricContractError(f"{field} must be an exact number, got {value!r}")
    if isinstance(value, int):
        return Decimal(value)
    if isinstance(value, float):
        return Decimal(str(value))
    text = str(value).strip()
    if not text:
        raise MetricContractError(f"{field} is empty")
    try:
        return Decimal(text)
    except (InvalidOperation, ValueError) as exc:
        raise MetricContractError(f"{field} is not an exact number: {value!r}") from exc


def decimal_str(value: Optional[Decimal]) -> Optional[str]:
    if value is None:
        return None
    return format(value, "f")


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    digest.update(path.read_bytes())
    return digest.hexdigest()


def _parse_freshness(raw: str) -> Optional[timedelta]:
    text = (raw or "").strip()
    if not text:
        return None
    short = _SHORT_AGE.match(text)
    if short:
        n = int(short.group("n"))
        unit = short.group("u").lower()
        if unit == "d":
            return timedelta(days=n)
        if unit == "h":
            return timedelta(hours=n)
        if unit == "m":
            return timedelta(minutes=n)
        return timedelta(seconds=n)
    match = _DURATION.match(text)
    if not match:
        return None
    days = int(match.group("days") or 0)
    hours = int(match.group("hours") or 0)
    minutes = int(match.group("minutes") or 0)
    seconds = int(match.group("seconds") or 0)
    if days == hours == minutes == seconds == 0 and text.upper() not in {"PT0S", "P0D"}:
        return None
    return timedelta(days=days, hours=hours, minutes=minutes, seconds=seconds)


def _parse_ts(raw: Any) -> Optional[datetime]:
    if raw is None or raw == "":
        return None
    text = str(raw).strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        stamp = datetime.fromisoformat(text)
    except ValueError:
        return None
    if stamp.tzinfo is None:
        stamp = stamp.replace(tzinfo=timezone.utc)
    return stamp.astimezone(timezone.utc)


@dataclass(frozen=True)
class MetricContract:
    id: str
    baseline: Decimal
    target: Decimal
    unit: str
    direction: str
    source: str
    freshness: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "schema": SCHEMA_CONTRACT,
            "id": self.id,
            "baseline": decimal_str(self.baseline),
            "target": decimal_str(self.target),
            "unit": self.unit,
            "direction": self.direction,
            "source": self.source,
            "freshness": self.freshness,
        }


def validate_metric_contract(raw: Mapping[str, Any]) -> MetricContract:
    if not isinstance(raw, Mapping):
        raise MetricContractError("metric contract must be a mapping")
    missing = [name for name in REQUIRED_CONTRACT_FIELDS if raw.get(name) in (None, "")]
    if missing:
        raise MetricContractError(f"metric contract missing fields: {', '.join(missing)}")
    metric_id = str(raw["id"]).strip()
    if not metric_id:
        raise MetricContractError("metric contract id is empty")
    direction = str(raw["direction"]).strip()
    if direction not in DIRECTIONS:
        raise MetricContractError(f"direction must be one of {DIRECTIONS}, got {direction!r}")
    freshness = str(raw["freshness"]).strip()
    if _parse_freshness(freshness) is None:
        raise MetricContractError(
            f"freshness must be an ISO-8601 duration or Nd/Nh/Nm/Ns, got {freshness!r}"
        )
    return MetricContract(
        id=metric_id,
        baseline=parse_decimal(raw["baseline"], field=f"{metric_id}.baseline"),
        target=parse_decimal(raw["target"], field=f"{metric_id}.target"),
        unit=str(raw["unit"]).strip(),
        direction=direction,
        source=str(raw["source"]).strip(),
        freshness=freshness,
    )


def load_contracts(
    source: Union[str, Path, Mapping[str, Any], Sequence[Any]],
) -> List[MetricContract]:
    raw: Any = source
    path: Optional[Path] = None
    if isinstance(source, (str, Path)):
        path = Path(source)
        text = path.read_text(encoding="utf-8")
        if path.suffix.lower() in {".yaml", ".yml"}:
            raw = yaml.safe_load(text)
        else:
            raw = json.loads(text)
    if isinstance(raw, Mapping):
        rows = raw.get("metric_contracts") or raw.get("metrics") or raw.get("contracts")
        if rows is None and "id" in raw:
            rows = [raw]
    else:
        rows = raw
    if not isinstance(rows, Sequence) or isinstance(rows, (str, bytes)):
        raise MetricContractError("contracts source must contain a list of metric contracts")
    contracts = [validate_metric_contract(row) for row in rows]
    if not contracts:
        raise MetricContractError("no metric contracts found")
    ids = [c.id for c in contracts]
    if len(ids) != len(set(ids)):
        raise MetricContractError("duplicate metric contract ids")
    return contracts


def load_observations(source: Union[str, Path, Mapping[str, Any]]) -> Dict[str, Any]:
    path: Optional[Path] = None
    if isinstance(source, Mapping):
        blob = dict(source)
    else:
        path = Path(source)
        text = path.read_text(encoding="utf-8")
        if path.suffix.lower() in {".yaml", ".yml"}:
            loaded = yaml.safe_load(text)
        else:
            loaded = json.loads(text)
        if not isinstance(loaded, Mapping):
            raise MetricContractError("observations must be a mapping")
        blob = dict(loaded)
    metrics = blob.get("metrics") or blob.get("observations") or {}
    if not isinstance(metrics, Mapping):
        raise MetricContractError("observations.metrics must be a mapping")
    evidence = blob.get("evidence") or []
    if evidence and not isinstance(evidence, list):
        raise MetricContractError("observations.evidence must be a list")
    provenance = {
        "path": str(path) if path is not None else "",
        "sha256": _sha256_file(path) if path is not None and path.is_file() else "",
        "evaluated_at": blob.get("evaluated_at") or "",
        "source": blob.get("source") or (str(path) if path is not None else "inline"),
    }
    return {
        "metrics": dict(metrics),
        "evidence": list(evidence),
        "simulated": bool(blob.get("simulated")),
        "evaluated_at": blob.get("evaluated_at") or "",
        "provenance": provenance,
    }


def _observation_row(raw: Any, metric_id: str) -> Dict[str, Any]:
    if raw is None:
        return {"value": None, "as_of": "", "source": "", "missing": True}
    if isinstance(raw, Mapping):
        return {
            "value": raw.get("value", raw.get("observed")),
            "as_of": raw.get("as_of") or raw.get("ts") or "",
            "source": raw.get("source") or "",
            "missing": raw.get("value", raw.get("observed")) in (None, ""),
        }
    return {"value": raw, "as_of": "", "source": "", "missing": False}


def _status_for(
    contract: MetricContract,
    observed: Optional[Decimal],
    *,
    stale: bool,
) -> str:
    if observed is None:
        return "unknown"
    if stale:
        return "stale"
    if contract.direction == "higher_is_better":
        return "hit_target" if observed >= contract.target else "miss"
    if contract.direction == "lower_is_better":
        return "hit_target" if observed <= contract.target else "miss"
    raise MetricContractError(f"unhandled direction {contract.direction}")


def _confidence(*, observed: Optional[Decimal], stale: bool, simulated: bool) -> Decimal:
    if observed is None:
        return Decimal("0")
    score = Decimal("1")
    if stale:
        score -= Decimal("0.4")
    if simulated:
        score -= Decimal("0.5")
    if score < 0:
        score = Decimal("0")
    return score


def _freshness_state(
    contract: MetricContract,
    as_of: str,
    evaluated_at: str,
) -> str:
    window = _parse_freshness(contract.freshness)
    observed_at = _parse_ts(as_of)
    evaluated = _parse_ts(evaluated_at)
    if window is None:
        return "unknown"
    if observed_at is None or evaluated is None:
        return "unknown"
    age = evaluated - observed_at
    if age < timedelta(0):
        return "unknown"
    return "stale" if age > window else "fresh"


def build_scoreboard(
    contracts: Sequence[MetricContract],
    observations: Mapping[str, Any],
    *,
    simulated: Optional[bool] = None,
) -> Dict[str, Any]:
    obs = load_observations(observations) if "metrics" not in observations else dict(observations)
    if "provenance" not in obs:
        obs = load_observations(obs)
    sim = bool(obs.get("simulated") if simulated is None else simulated)
    evaluated_at = str(obs.get("evaluated_at") or "")
    rows: List[Dict[str, Any]] = []
    hits = 0
    misses = 0
    unknowns = 0
    for contract in contracts:
        raw_row = (obs.get("metrics") or {}).get(contract.id)
        parsed = _observation_row(raw_row, contract.id)
        observed: Optional[Decimal]
        if parsed["missing"]:
            observed = None
        else:
            observed = parse_decimal(parsed["value"], field=f"{contract.id}.observed")
        freshness_state = _freshness_state(contract, str(parsed["as_of"] or ""), evaluated_at)
        stale = freshness_state == "stale"
        status = _status_for(contract, observed, stale=stale)
        if status == "hit_target":
            hits += 1
        elif status == "unknown":
            unknowns += 1
        else:
            misses += 1
        delta_baseline = None if observed is None else observed - contract.baseline
        delta_target = None if observed is None else observed - contract.target
        conf = _confidence(observed=observed, stale=stale, simulated=sim)
        rows.append(
            {
                "id": contract.id,
                "unit": contract.unit,
                "direction": contract.direction,
                "baseline": decimal_str(contract.baseline),
                "target": decimal_str(contract.target),
                "observed": decimal_str(observed),
                "delta_vs_baseline": decimal_str(delta_baseline),
                "delta_vs_target": decimal_str(delta_target),
                "status": status,
                "freshness": contract.freshness,
                "freshness_state": freshness_state,
                "as_of": parsed["as_of"] or "",
                "source": parsed["source"] or contract.source,
                "confidence": decimal_str(conf),
                "claim": "unknown" if observed is None else ("simulated" if sim else "verified"),
            }
        )
    evidence_status = "simulated" if sim else "verified"
    if unknowns == len(rows):
        evidence_status = "unverified"
    return {
        "schema": SCHEMA_SCOREBOARD,
        "status": evidence_status,
        "simulated": sim,
        "evaluated_at": evaluated_at,
        "counts": {
            "metrics": len(rows),
            "hit_target": hits,
            "miss": misses,
            "unknown": unknowns,
        },
        "metrics": rows,
        "provenance": dict(obs.get("provenance") or {}),
        "fabricated": False,
    }


def build_root_cause(
    scoreboard: Mapping[str, Any],
    observations: Mapping[str, Any],
    *,
    simulated: Optional[bool] = None,
) -> Dict[str, Any]:
    obs = load_observations(observations) if "metrics" not in observations else dict(observations)
    if "evidence" not in obs:
        obs = load_observations(obs)
    sim = bool(scoreboard.get("simulated") if simulated is None else simulated)
    evidence_rows = list(obs.get("evidence") or [])
    causes: List[Dict[str, Any]] = []
    for metric in scoreboard.get("metrics") or []:
        if str(metric.get("status") or "") not in {"miss", "stale"}:
            continue
        metric_id = str(metric.get("id") or "")
        matched = []
        for item in evidence_rows:
            if not isinstance(item, Mapping):
                continue
            if str(item.get("metric_id") or item.get("id") or "") != metric_id:
                continue
            weight_raw = item.get("weight")
            weight = (
                parse_decimal(weight_raw, field=f"{metric_id}.weight")
                if weight_raw not in (None, "")
                else None
            )
            matched.append(
                {
                    "evidence_id": str(item.get("id") or item.get("evidence_id") or ""),
                    "metric_id": metric_id,
                    "note": str(item.get("note") or item.get("text") or ""),
                    "source": str(item.get("source") or metric.get("source") or ""),
                    "weight": decimal_str(weight),
                    "claim": "simulated" if sim else "verified",
                }
            )
        matched.sort(
            key=lambda row: (
                Decimal(row["weight"]) if row.get("weight") is not None else Decimal("-1"),
                row.get("evidence_id") or "",
            ),
            reverse=True,
        )
        if matched:
            top = matched[0]
            confidence = top.get("weight") or "0"
            claim = top.get("claim")
            cause = top.get("note") or "evidence attached without a note"
        else:
            confidence = "0"
            claim = "unknown"
            cause = "no evidence pointer for this miss"
        causes.append(
            {
                "metric_id": metric_id,
                "status": metric.get("status"),
                "observed": metric.get("observed"),
                "target": metric.get("target"),
                "cause": cause,
                "claim": claim,
                "confidence": confidence,
                "evidence": matched,
            }
        )
    return {
        "schema": SCHEMA_ROOT_CAUSE,
        "status": "simulated" if sim else ("verified" if causes else "verified"),
        "simulated": sim,
        "scoreboard_schema": scoreboard.get("schema"),
        "misses": len(causes),
        "causes": causes,
        "provenance": dict(obs.get("provenance") or scoreboard.get("provenance") or {}),
        "fabricated": False,
    }


def write_artifact(path: Union[str, Path], payload: Mapping[str, Any]) -> str:
    dest = Path(path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return str(dest)


def run_scoreboard(
    contracts_source: Union[str, Path, Mapping[str, Any], Sequence[Any]],
    observations_source: Union[str, Path, Mapping[str, Any]],
    *,
    out_path: Optional[Union[str, Path]] = None,
    simulated: Optional[bool] = None,
) -> Dict[str, Any]:
    contracts = load_contracts(contracts_source)
    observations = load_observations(observations_source)
    board = build_scoreboard(contracts, observations, simulated=simulated)
    if out_path is not None:
        board["artifact"] = write_artifact(out_path, board)
    return board


def run_root_cause(
    scoreboard_source: Union[str, Path, Mapping[str, Any]],
    observations_source: Union[str, Path, Mapping[str, Any]],
    *,
    out_path: Optional[Union[str, Path]] = None,
    simulated: Optional[bool] = None,
) -> Dict[str, Any]:
    if isinstance(scoreboard_source, Mapping):
        board = dict(scoreboard_source)
    else:
        board = json.loads(Path(scoreboard_source).read_text(encoding="utf-8"))
    observations = load_observations(observations_source)
    report = build_root_cause(board, observations, simulated=simulated)
    if out_path is not None:
        report["artifact"] = write_artifact(out_path, report)
    return report


def execute_analytic_unit(
    *,
    mode: str,
    contracts: Any,
    observations: Any,
    out_dir: Optional[Path] = None,
    simulated: Optional[bool] = None,
) -> Dict[str, Any]:
    kind = (mode or "scoreboard").strip().lower().replace("-", "_")
    dest = Path(out_dir) if out_dir is not None else None
    if kind in {"scoreboard", "analytic"}:
        out = None if dest is None else dest / "scoreboard.json"
        board = run_scoreboard(contracts, observations, out_path=out, simulated=simulated)
        return {
            "ok": True,
            "unit_kind": "analytic",
            "analytic_mode": "scoreboard",
            "simulated": bool(board.get("simulated")),
            "artifact": board.get("artifact") or "",
            "data": board,
            "gate": {"valid": True, "data": board, "entanglement_delta": 0},
        }
    if kind in {"root_cause", "rootcause"}:
        board = run_scoreboard(contracts, observations, simulated=simulated)
        out = None if dest is None else dest / "root_cause.json"
        report = run_root_cause(board, observations, out_path=out, simulated=simulated)
        return {
            "ok": True,
            "unit_kind": "analytic",
            "analytic_mode": "root_cause",
            "simulated": bool(report.get("simulated")),
            "artifact": report.get("artifact") or "",
            "data": report,
            "gate": {"valid": True, "data": report, "entanglement_delta": 0},
        }
    raise MetricContractError(f"unknown analytic mode {mode!r}")
