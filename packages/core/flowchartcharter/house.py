"""Personal house — durable notebook, first day, world-mouth ActionUnit."""

from __future__ import annotations

import base64
import hashlib
import json
import os
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)
from cryptography.hazmat.primitives.serialization import (
    Encoding,
    NoEncryption,
    PrivateFormat,
    PublicFormat,
)

from .extras.live_model import LiveModel
from .extras.llm_providers import provider_is_simulated

KeyLike = Union[str, bytes, Path]

STARTER_CHARTER = "First Day — finish one small job, then stop"

STARTER_DOCS: List[Dict[str, str]] = [
    {
        "source_id": "house-welcome",
        "text": (
            "FlowChartCharter is an open cookbook. The Charter is the map. "
            "The harness is the car. Halt is the stop button. "
            "You do not need a paid key to start."
        ),
    },
    {
        "source_id": "house-shelves",
        "text": (
            "Two shelves. The world mouth is Grok or a house chef you chose. "
            "The house notebook is your jobs and receipts. "
            "The notebook starts small. The mouth is optional."
        ),
    },
    {
        "source_id": "house-halt",
        "text": (
            "If something goes wrong press Halt. New side effects freeze. "
            "Done is not a wink. A checker signs the receipt."
        ),
    },
]


def starter_seeded(kg: object) -> bool:
    data = getattr(kg, "data", {}) or {}
    units = data.get("text_units") or []
    return any(
        isinstance(u, dict) and str(u.get("source_id") or "").startswith("house-") for u in units
    )


def house_enabled() -> bool:
    if os.environ.get("FCC_HARNESS_PERSIST") == "0":
        return False
    if (os.environ.get("FCC_HOUSE_PATH") or "").strip():
        return True
    return os.environ.get("FCC_HARNESS_PERSIST") == "1"


def starter_on() -> bool:
    return os.environ.get("FCC_STARTER_HOUSE", "1") != "0"


def house_path() -> Path:
    raw = (os.environ.get("FCC_HOUSE_PATH") or "").strip()
    if raw:
        return Path(raw).expanduser().resolve()
    from .kill_law import persist_dir

    return persist_dir() / "house.jsonl"


def _append(row: Dict[str, Any]) -> None:
    if not house_enabled():
        return
    path = house_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, default=str) + "\n")


def load_house(system: Any) -> int:
    if not house_enabled():
        return 0
    path = house_path()
    if not path.is_file():
        return 0
    from .extras.charter_memory import ingest_text

    n = 0
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue
        if row.get("kind") == "note" and row.get("text"):
            rec = ingest_text(
                system.knowledge,
                str(row["text"]),
                source_id=str(row.get("source_id") or f"house-{n}"),
            )
            if rec.get("merge") is None:
                system.knowledge.append_text_unit(rec["unit"])
            n += 1
        elif row.get("kind") == "receipt":
            system.last_receipt = row
    return n


def open_house(system: Any) -> Dict[str, Any]:
    """Load file. Seed welcome notes once if the attic is empty."""
    loaded = load_house(system)
    seeded = False
    if house_enabled() and starter_on() and not starter_seeded(system.knowledge):
        seed = seed_starter_house(system)
        seeded = bool(seed.get("seeded"))
        if seeded:
            for doc in STARTER_DOCS:
                _append({"kind": "note", **doc})
    return {"loaded": loaded, "seeded": seeded}


def seed_starter_house(system: Any) -> Dict[str, Any]:
    from .extras.charter_memory import ingest_text

    if starter_seeded(system.knowledge):
        units = (system.knowledge.data or {}).get("text_units") or []
        return {"ok": True, "seeded": False, "text_units": len(units)}
    added = 0
    for doc in STARTER_DOCS:
        ingest_text(system.knowledge, doc["text"], source_id=doc["source_id"])
        added += 1
    units = (system.knowledge.data or {}).get("text_units") or []
    return {"ok": True, "seeded": True, "added": added, "text_units": len(units)}


def shelves(system: Any, model: Optional[LiveModel] = None) -> Dict[str, Any]:
    brain = model or LiveModel.from_env()
    st = brain.status()
    provider = str(st.get("provider") or "mock")
    if st.get("live") and provider == "xai":
        mouth = "grok_http"
    elif st.get("live") and provider == "ollama":
        mouth = "local_llm"
    elif st.get("live"):
        mouth = f"{provider}_http"
    else:
        mouth = "none"
    units = (getattr(system.knowledge, "data", {}) or {}).get("text_units") or []
    return {
        "world_mouth": mouth,
        "house_notebook": "fcc_units",
        "text_units": len(units),
        "claimed_graphrag": False,
        "live": bool(st.get("live")),
        "provider": provider,
        "model": st.get("model"),
        "house_file": str(house_path()) if house_enabled() else "",
    }


def remember(system: Any, text: str, *, source_id: str = "") -> Dict[str, Any]:
    from .extras.charter_memory import ingest_text

    blob = (text or "").strip()
    if not blob:
        return {"ok": False, "reason": "empty"}
    n = len((system.knowledge.data or {}).get("text_units") or [])
    sid = source_id or f"remember-{n + 1}"
    rec = ingest_text(system.knowledge, blob, source_id=sid)
    if rec.get("merge") is None:
        system.knowledge.append_text_unit(rec["unit"])
    rec["ok"] = True
    rec["source_id"] = sid
    rec["claimed_graphrag"] = False
    _append({"kind": "note", "source_id": sid, "text": blob})
    return rec


def ask_world(prompt: str, *, model: Optional[LiveModel] = None) -> Dict[str, Any]:
    """World mouth only through ActionUnit (Halt + schema + cap)."""
    from .extras.action_units import ActionUnit_WorldMouth

    unit = ActionUnit_WorldMouth()
    unit.dry_run = False
    result = unit.execute({"prompt": (prompt or "")[:4000], "max_tokens": 256})
    err = result.error or ""
    if result.blocked:
        return {
            "ok": False,
            "live": False,
            "text": "",
            "reason": err or "blocked",
            "shelf": "none",
            "tokens": 0,
            "claimed_graphrag": False,
            "halted": "kill_switch" in err or "HALT" in err,
        }
    extra: Dict[str, Any] = {}
    summary = result.response_summary or ""
    if summary.startswith("{"):
        try:
            parsed = json.loads(summary)
            if isinstance(parsed, dict):
                extra = parsed
        except json.JSONDecodeError:
            extra = {}
    if extra.get("shelf"):
        shelf = extra["shelf"]
    elif result.dry_run or not extra.get("live"):
        shelf = "none"
    else:
        shelf = "unknown"
    return {
        "ok": bool(result.ok),
        "live": bool(extra.get("live")),
        "text": extra.get("text") or "",
        "reason": extra.get("reason") or err,
        "shelf": shelf,
        "tokens": int(extra.get("tokens") or result.tokens or 0),
        "claimed_graphrag": False,
        "halted": False,
    }


def first_day(system: Any) -> Dict[str, Any]:
    seed = seed_starter_house(system)
    if seed.get("seeded") and house_enabled():
        for doc in STARTER_DOCS:
            _append({"kind": "note", **doc})
    result = system.execute_charter(STARTER_CHARTER)
    receipt = system.issue_stranger_receipt()
    if house_enabled():
        _append({"kind": "receipt", **receipt})
    return {
        "ok": True,
        "charter": STARTER_CHARTER,
        "seed": seed,
        "quality": result.get("quality"),
        "trust": result.get("trust"),
        "simulated": bool(result.get("simulated")),
        "halted": bool(result.get("halted")),
        "shelves": shelves(system),
        "receipt": receipt,
        "claimed_graphrag": False,
    }


def verify_receipt_path(
    path: str,
    *,
    trusted_key: Optional[str] = None,
) -> Dict[str, Any]:
    # verify_sig / verify_receipt live in this module after the Wave 3 merge.

    p = Path(path)
    if not p.is_file():
        return {"ok": False, "hash_ok": False, "sig": "sig_absent", "reason": "missing"}
    raw = p.read_text(encoding="utf-8").strip()
    if not raw:
        return {"ok": False, "hash_ok": False, "sig": "sig_absent", "reason": "empty"}
    if raw.startswith("["):
        blob = json.loads(raw)
        recs = blob if isinstance(blob, list) else [blob]
    elif raw.startswith("{") and "\n{" not in raw:
        recs = [json.loads(raw)]
    else:
        recs = [json.loads(line) for line in raw.splitlines() if line.strip()]
    recs = [r for r in recs if isinstance(r, dict) and r.get("hash")]
    if not recs:
        return {
            "ok": False,
            "hash_ok": False,
            "sig": "sig_absent",
            "reason": "no_receipt",
            "n": 0,
        }
    hash_ok = verify_chain(recs) if len(recs) > 1 else verify_receipt(recs[0])
    sig = verify_sig(recs[-1], trusted_public_key=trusted_key) if recs else "sig_absent"
    sig_ok = sig == "sig_ok"
    sig_absent = sig == "sig_absent"
    # Signed receipts must verify against a pinned key. Unsigned hash-only
    # receipts remain checkable offline.
    ok = bool(hash_ok) and (sig_ok or sig_absent)
    return {
        "ok": ok,
        "hash_ok": bool(hash_ok),
        "sig": sig,
        "sig_ok": sig_ok,
        "sig_absent": sig_absent,
        "n": len(recs),
    }


def dispatch(cmd: str, arg: str = "") -> Dict[str, Any]:
    from .system import FlowChartCharterSystem

    cmd = (cmd or "").strip().lower()
    system = FlowChartCharterSystem(seed=15)
    if cmd in {"first-day", "first_day"}:
        return first_day(system)
    if cmd == "remember":
        return remember(system, arg)
    if cmd == "ask":
        return ask_world(arg)
    if cmd == "halt":
        system.harness.kill.halt("preview")
        return {"ok": True, "halted": True}
    if cmd == "arm":
        if hasattr(system.harness.kill, "arm"):
            system.harness.kill.arm()
        return {"ok": True, "halted": False}
    if cmd == "status":
        rec = getattr(system, "last_receipt", None) or {}
        return {
            "ok": True,
            "shelves": shelves(system),
            "receipt_hash": rec.get("hash") or "",
            "halted": str(getattr(system.harness.kill.state, "value", "")) == "HALTED",
        }
    return {"ok": False, "reason": "unknown_cmd"}


# --- merged from house_sign.py ---


def sign_enabled() -> bool:
    if os.environ.get("FCC_HARNESS_PERSIST") == "0":
        return False
    return os.environ.get("FCC_HOUSE_SIGN", "1") != "0"


def _key_dir() -> Path:
    raw = (os.environ.get("FCC_HOUSE_PATH") or "").strip()
    if raw:
        return Path(raw).expanduser().resolve().parent
    from .kill_law import persist_dir

    return persist_dir()


def public_key_path() -> Path:
    return _key_dir() / "house.pub"


def _write_public_key(pub: bytes) -> None:
    path = public_key_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(base64.b64encode(pub).decode("ascii") + "\n", encoding="utf-8")
    try:
        path.chmod(0o644)
    except OSError:
        pass


def load_or_create_keys() -> Optional[Tuple[Ed25519PrivateKey, bytes]]:
    if not sign_enabled():
        return None
    folder = _key_dir()
    folder.mkdir(parents=True, exist_ok=True)
    priv_path = folder / "house.ed25519"
    if priv_path.is_file():
        raw = priv_path.read_bytes()
        priv = Ed25519PrivateKey.from_private_bytes(raw)
    else:
        priv = Ed25519PrivateKey.generate()
        priv_path.write_bytes(
            priv.private_bytes(
                Encoding.Raw,
                PrivateFormat.Raw,
                NoEncryption(),
            )
        )
        try:
            priv_path.chmod(0o600)
        except OSError:
            pass
    pub = priv.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)
    _write_public_key(pub)
    return priv, pub


def sign_hash(digest: str) -> Dict[str, str]:
    pair = load_or_create_keys()
    if pair is None:
        return {}
    priv, pub = pair
    sig = priv.sign(digest.encode("utf-8"))
    return {
        "sig_alg": "ed25519",
        "sig": base64.b64encode(sig).decode("ascii"),
        "pub": base64.b64encode(pub).decode("ascii"),
    }


def parse_public_key(raw: KeyLike) -> bytes:
    """Accept raw 32-byte keys, base64, or hex."""
    if isinstance(raw, Path):
        data = raw.read_bytes()
    elif isinstance(raw, bytes):
        data = raw
    else:
        data = str(raw).strip().encode("utf-8")
    if len(data) == 32:
        return data
    text = data.decode("utf-8").strip()
    try:
        decoded = base64.b64decode(text, validate=True)
        if len(decoded) == 32:
            return decoded
    except Exception:  # noqa: BLE001
        pass
    try:
        decoded = bytes.fromhex(text)
        if len(decoded) == 32:
            return decoded
    except ValueError:
        pass
    raise ValueError("trusted public key must be 32 raw bytes, base64, or hex")


def load_trusted_public_key(
    trusted_key: Optional[KeyLike] = None,
) -> Optional[bytes]:
    """Load a pinned verification key from an explicit value, path, or env."""
    if trusted_key is not None:
        path = Path(str(trusted_key)).expanduser()
        if path.is_file():
            return parse_public_key(path)
        return parse_public_key(trusted_key)
    env_path = (os.environ.get("FCC_HOUSE_PUBKEY") or "").strip()
    if env_path:
        candidate = Path(env_path).expanduser()
        if candidate.is_file():
            return parse_public_key(candidate)
        return parse_public_key(env_path)
    local = public_key_path()
    if local.is_file():
        return parse_public_key(local)
    priv_path = _key_dir() / "house.ed25519"
    if priv_path.is_file() and sign_enabled():
        priv = Ed25519PrivateKey.from_private_bytes(priv_path.read_bytes())
        pub = priv.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)
        _write_public_key(pub)
        return pub
    return None


def verify_sig(
    receipt: Dict[str, Any],
    *,
    trusted_public_key: Optional[KeyLike] = None,
) -> str:
    """Return sig_ok | sig_bad | sig_absent | sig_untrusted.

    The receipt's embedded ``pub`` is never sufficient. Callers must pin a
    trusted public key (argument, ``FCC_HOUSE_PUBKEY``, or local house.pub).
    """
    sig_b = receipt.get("sig")
    digest = str(receipt.get("hash") or "")
    if not sig_b or not digest:
        return "sig_absent"
    try:
        trusted = load_trusted_public_key(trusted_public_key)
    except Exception:  # noqa: BLE001
        return "sig_bad"
    if trusted is None:
        return "sig_untrusted"
    embedded = receipt.get("pub")
    if embedded:
        try:
            embedded_raw = parse_public_key(str(embedded))
        except Exception:  # noqa: BLE001
            return "sig_bad"
        if embedded_raw != trusted:
            return "sig_bad"
    try:
        pub = Ed25519PublicKey.from_public_bytes(trusted)
        pub.verify(base64.b64decode(str(sig_b)), digest.encode("utf-8"))
        return "sig_ok"
    except Exception:  # noqa: BLE001
        return "sig_bad"


# --- merged from stranger_receipt.py ---

_META = {"hash", "previousReceiptHash", "sig", "pub", "sig_alg", "kind"}


def _digest(prev: str, payload: Dict[str, Any]) -> str:
    blob = json.dumps(payload, sort_keys=True, default=str)
    return hashlib.sha256(f"{prev}\n{blob}".encode("utf-8")).hexdigest()


def _maker_checker_ids(system: Any) -> tuple[str, str]:
    boss = getattr(system, "boss", None)
    maker = str(getattr(boss, "name", None) or getattr(system, "head_coach", None) or "maker")
    checker = ""
    for agent in getattr(system, "roster", None) or []:
        role = str(getattr(agent, "role", "") or "")
        name = str(getattr(agent, "name", "") or "")
        if "audit" in role.lower() or name.lower().startswith("auditor"):
            checker = name or role
            break
    if not checker:
        validator = getattr(getattr(system, "executives", None), "validator", None)
        checker = str(getattr(validator, "name", None) or "")
    return maker, checker


def _system_is_simulated(system: Any) -> bool:
    provider = None
    bridge = getattr(getattr(system, "llm_client", None), "bridge", None)
    config = getattr(bridge, "config", None)
    if config is not None:
        provider = getattr(config, "provider", None)
    if provider_is_simulated(provider):
        return True
    last = getattr(system, "last_live_wire", None) or {}
    return bool(isinstance(last, dict) and last.get("simulated"))


def issue_receipt(
    system: Any,
    *,
    prev_hash: str = "",
    extra: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    kg = getattr(system, "knowledge", None)
    units = list((getattr(kg, "data", {}) or {}).get("text_units") or [])
    harness = getattr(system, "harness", None)
    sandbox = getattr(harness, "sandbox", None) if harness else None
    maker_id, checker_id = _maker_checker_ids(system)
    simulated = _system_is_simulated(system)
    payload = {
        "schema": "fcc.stranger_receipt.v1",
        "ts": time.time(),
        "halt": (
            getattr(getattr(harness, "kill", None), "state", None).value if harness else "unknown"
        ),
        "text_units": len(units),
        "full_rebuild": bool((getattr(kg, "data", {}) or {}).get("full_rebuild")),
        "claimed_graphrag": False,
        "isolation_score": (sandbox.isolation_score() if sandbox is not None else 0.0),
        "policy_not_kernel": True,
        "reduce_mode": "extractive",
        "tenant_id": str(getattr(system, "tenant_id", None) or "default"),
        "simulated": bool(simulated),
        "maker_id": maker_id,
        "checker_id": checker_id,
        "checker_isolated": bool(maker_id and checker_id and maker_id != checker_id),
        "token_spend": int(getattr(system, "token_spend", 0) or 0),
        "token_budget": int(getattr(system, "token_budget", 0) or 0),
    }
    tstack = getattr(system, "last_tstack", None)
    if isinstance(tstack, dict) and tstack:
        payload["tstack"] = {
            "offloaded": bool(tstack.get("offloaded") or tstack.get("tstack")),
            "path": tstack.get("path") or "",
        }
    analytic = getattr(system, "last_analytic", None)
    if isinstance(analytic, dict) and analytic:
        payload["analytic_ai"] = {
            "status": analytic.get("status") or "",
            "simulated": bool(analytic.get("simulated")),
        }
    if extra:
        payload.update(extra)
    digest = _digest(prev_hash, payload)
    receipt = {
        **payload,
        "previousReceiptHash": prev_hash,
        "hash": digest,
    }
    receipt.update(sign_hash(digest))
    return receipt


def verify_receipt(
    receipt: Dict[str, Any],
    *,
    expected_tenant: Optional[str] = None,
) -> bool:
    if not isinstance(receipt, dict):
        return False
    if receipt.get("schema") != "fcc.stranger_receipt.v1":
        return False
    if receipt.get("claimed_graphrag") is True:
        return False
    if expected_tenant is not None:
        got = str(receipt.get("tenant_id") or "")
        if got != str(expected_tenant):
            return False
    prev = str(receipt.get("previousReceiptHash") or "")
    expected = str(receipt.get("hash") or "")
    body = {k: v for k, v in receipt.items() if k not in _META}
    return expected == _digest(prev, body) and bool(expected)


def verify_chain(receipts: List[Dict[str, Any]]) -> bool:
    prev = ""
    for rec in receipts:
        if not verify_receipt(rec):
            return False
        if str(rec.get("previousReceiptHash") or "") != prev:
            return False
        prev = str(rec.get("hash") or "")
    return True


def persist_receipt(receipt: Dict[str, Any], directory: Optional[Path] = None) -> str:
    from .kill_law import persist_dir, persist_enabled

    if not persist_enabled() and directory is None:
        return ""
    dest_dir = Path(directory) if directory is not None else persist_dir()
    dest_dir.mkdir(parents=True, exist_ok=True)
    path = dest_dir / "receipts.jsonl"
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(receipt, default=str) + "\n")
    return str(path)


# --- merged from first_day.py ---

STARTER_CHARTERFILE = """# FlowChartCharter first-day starter Charterfile
playbook_name: "First Day Local Demo"
version: "1.0.0"
global_cfo_ceiling: 2000

roster_requisition:
  - role: "Data_Sanitizer"
    capabilities: ["json_parsing", "regex"]

flow_units:
  - id: "U1_Read_Brief"
    description: "Read the starter brief and confirm the house is local."
    assigned_role: "Data_Sanitizer"
    expected_tokens: 200
    expected_latency_ms: 100.0
    schema:
      brief: "string"
      local_ok: "bool"
"""


def default_first_day_dir(explicit: Optional[str | Path] = None) -> Path:
    if explicit is not None and str(explicit).strip():
        return Path(explicit).expanduser().resolve()
    env = (os.environ.get("FCC_FIRST_DAY_DIR") or "").strip()
    if env:
        return Path(env).expanduser().resolve()
    return (Path.cwd() / "fcc-first-day").resolve()


def _provider_is_simulated() -> bool:
    provider = (os.environ.get("FCC_LLM_PROVIDER") or "mock").strip().lower()
    return provider in {"", "mock", "none", "offline"}


def run_first_day_onboarding(
    *,
    out_dir: Optional[str | Path] = None,
    seed: int = 15,
) -> Dict[str, Any]:
    """Create local keys + starter Charterfile, run demo, verify pinned receipt."""
    dest = default_first_day_dir(out_dir)
    dest.mkdir(parents=True, exist_ok=True)

    os.environ["FCC_HARNESS_PERSIST"] = "1"
    os.environ["FCC_HOUSE_SIGN"] = "1"
    os.environ["FCC_HARNESS_DIR"] = str(dest)
    os.environ["FCC_HOUSE_PATH"] = str(dest / "house.jsonl")
    os.environ["FCC_WORKSPACE"] = os.environ.get("FCC_WORKSPACE") or "first-day"
    os.environ.setdefault("FCC_LLM_PROVIDER", "mock")

    from .kill_law import reset_runtime_scopes, set_runtime_dir, set_workspace
    from .system import FlowChartCharterSystem

    reset_runtime_scopes()
    set_workspace(os.environ["FCC_WORKSPACE"])
    set_runtime_dir(dest)

    charter_path = dest / "starter.yaml"
    charter_path.write_text(STARTER_CHARTERFILE, encoding="utf-8")

    pair = load_or_create_keys()
    pub_path = public_key_path()
    priv_path = dest / "house.ed25519"
    if pair is None or not pub_path.is_file():
        raise RuntimeError("first-day requires a local Ed25519 keypair")

    system = FlowChartCharterSystem(seed=seed)
    demo = first_day(system)
    receipt = dict(demo.get("receipt") or {})
    receipt_path = dest / "receipt.json"
    receipt_path.write_text(json.dumps(receipt, indent=2, default=str) + "\n", encoding="utf-8")

    verified = verify_receipt_path(str(receipt_path), trusted_key=str(pub_path))
    ruling = evaluate_ruling(receipt, trusted_key=str(pub_path))
    ruling_path = dest / "ruling.json"
    ruling_path.write_text(json.dumps(ruling, indent=2, default=str) + "\n", encoding="utf-8")
    simulated = bool(demo.get("simulated") or _provider_is_simulated())
    private_leaked = False
    if priv_path.is_file():
        priv_hex = priv_path.read_bytes().hex()
        dumped = json.dumps(demo, default=str)
        private_leaked = priv_hex in dumped or priv_path.read_text(encoding="latin1") in dumped

    next_steps = [
        f"fcc --local run {charter_path}",
        f"fcc verify-receipt {receipt_path} --key {pub_path}",
        f"fcc ruling {receipt_path} --key {pub_path}",
        "fcc analytic scoreboard --contracts examples/analytic/sample_contracts.yaml "
        "--observations examples/analytic/sample_observations.json",
        "Keep house.ed25519 private. Share only house.pub.",
    ]
    return {
        "ok": bool(demo.get("ok")) and bool(verified.get("ok")) and not private_leaked,
        "out_dir": str(dest),
        "charterfile": str(charter_path),
        "public_key": str(pub_path),
        "private_key_path": str(priv_path),
        "private_key_mode": oct(priv_path.stat().st_mode & 0o777) if priv_path.is_file() else "",
        "receipt_path": str(receipt_path),
        "receipt_hash": receipt.get("hash") or "",
        "verified": verified,
        "ruling": ruling,
        "ruling_path": str(ruling_path),
        "ruling_card": format_ruling_card(ruling),
        "simulated": simulated,
        "quality": demo.get("quality"),
        "trust": demo.get("trust"),
        "charter": demo.get("charter"),
        "next_steps": next_steps,
        "private_key_leaked": private_leaked,
        "claimed_graphrag": False,
    }


def key_fingerprint(trusted_key: Optional[KeyLike] = None) -> str:
    """Short fingerprint of the pinned Ed25519 public key. Never uses receipt.pub."""
    try:
        raw = load_trusted_public_key(trusted_key)
    except Exception:  # noqa: BLE001
        return ""
    if not raw:
        return ""
    return hashlib.sha256(raw).hexdigest()[:16]


def _load_receipt_blob(path: str) -> Dict[str, Any]:
    p = Path(path)
    if not p.is_file():
        return {}
    raw = p.read_text(encoding="utf-8").strip()
    if not raw:
        return {}
    if raw.startswith("["):
        blob = json.loads(raw)
        recs = blob if isinstance(blob, list) else [blob]
    elif raw.startswith("{") and "\n{" not in raw:
        recs = [json.loads(raw)]
    else:
        recs = [json.loads(line) for line in raw.splitlines() if line.strip()]
    recs = [r for r in recs if isinstance(r, dict) and r.get("hash")]
    return recs[-1] if recs else {}


def evaluate_ruling(
    receipt_or_path: Any,
    *,
    trusted_key: Optional[KeyLike] = None,
    expected_tenant: Optional[str] = None,
) -> Dict[str, Any]:
    """One-glance Coach Trust Ruling for a receipt or receipt path."""
    if isinstance(receipt_or_path, dict):
        receipt = dict(receipt_or_path)
    else:
        receipt = _load_receipt_blob(str(receipt_or_path))
    hash_ok = verify_receipt(receipt, expected_tenant=expected_tenant) if receipt else False
    sig = verify_sig(receipt, trusted_public_key=trusted_key) if receipt else "sig_absent"
    maker = str(receipt.get("maker_id") or "")
    checker = str(receipt.get("checker_id") or "")
    isolated = bool(receipt.get("checker_isolated")) and bool(maker) and bool(checker)
    maker_ne_checker = bool(maker and checker and maker != checker and isolated)
    simulated = bool(receipt.get("simulated"))
    halt = str(receipt.get("halt") or "")
    halted = halt.upper() == "HALTED" or bool(receipt.get("halted"))
    fingerprint = key_fingerprint(trusted_key)
    reasons: List[str] = []
    if not receipt:
        reasons.append("missing_receipt")
    if not hash_ok:
        reasons.append("hash_or_tenant_mismatch")
    if sig != "sig_ok":
        reasons.append(sig)
    if not maker_ne_checker:
        reasons.append("maker_checker_not_isolated")
    if simulated:
        reasons.append("simulated")
    if halted:
        reasons.append("halted")

    if halted and hash_ok and sig == "sig_ok":
        verdict = "HALTED"
    elif (not hash_ok) or sig != "sig_ok" or (not maker_ne_checker):
        verdict = "UNVERIFIED"
    elif simulated:
        verdict = "SIMULATED"
    else:
        verdict = "TRUSTED"

    budget = None
    if "token_spend" in receipt or "token_budget" in receipt:
        budget = f"{receipt.get('token_spend', '—')}/{receipt.get('token_budget', '—')}"
    tstack = receipt.get("tstack") if isinstance(receipt.get("tstack"), dict) else None
    analytic = receipt.get("analytic_ai") if isinstance(receipt.get("analytic_ai"), dict) else None
    return {
        "schema": "fcc.coach_trust_ruling.v1",
        "verdict": verdict,
        "signature": sig,
        "fingerprint": fingerprint,
        "hash_ok": bool(hash_ok),
        "maker_id": maker,
        "checker_id": checker,
        "maker_ne_checker": maker_ne_checker,
        "simulated": simulated,
        "halted": halted,
        "tenant_id": receipt.get("tenant_id") or "",
        "budget": budget,
        "tstack": tstack,
        "analytic_ai": analytic,
        "reasons": reasons,
        "receipt_hash": receipt.get("hash") or "",
        "pinned_key": True,
        "embedded_pub_trusted": False,
    }


def format_ruling_card(ruling: Dict[str, Any]) -> str:
    tstack = ruling.get("tstack") or {}
    analytic = ruling.get("analytic_ai") or {}
    tstack_line = "none"
    if tstack:
        tstack_line = "offloaded" if tstack.get("offloaded") else "inline"
        if tstack.get("path"):
            tstack_line += f" {tstack.get('path')}"
    analytic_line = "none"
    if analytic:
        analytic_line = str(analytic.get("status") or "present")
        if analytic.get("simulated"):
            analytic_line += " simulated"
    maker_line = (
        f"yes ({ruling.get('maker_id')} ≠ {ruling.get('checker_id')})"
        if ruling.get("maker_ne_checker")
        else "NO — maker/checker not isolated"
    )
    mode = "SIMULATED mock/demo path" if ruling.get("simulated") else "live / non-simulated"
    return "\n".join(
        [
            "COACH TRUST RULING",
            f"Verdict:        {ruling.get('verdict')}",
            f"Signature:      {ruling.get('signature')}  fp={ruling.get('fingerprint') or '—'}",
            f"Maker ≠ Checker: {maker_line}",
            f"Mode:           {mode}",
            f"Budget:         {ruling.get('budget') or '—'}",
            f"/tstack:        {tstack_line}",
            f"/analytic-ai:   {analytic_line}",
            f"Tenant:         {ruling.get('tenant_id') or '—'}",
        ]
    )
