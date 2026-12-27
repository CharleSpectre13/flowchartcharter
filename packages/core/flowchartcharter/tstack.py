"""/tstack token harness — offload bulky outputs to run-scoped artifacts.

Payloads larger than OFFLOAD_THRESHOLD_BYTES are written to disk and replaced
with a compact pointer envelope. Security, halt, receipt, and budget fields
are copied onto the envelope so they are never evicted from the handoff.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Dict, Iterable, Mapping, Optional

OFFLOAD_THRESHOLD_BYTES = 2048

PROTECTED_FIELDS = (
    "ok",
    "halted",
    "halt",
    "kill_state",
    "error",
    "simulated",
    "quality",
    "trust",
    "hash",
    "sig",
    "pub",
    "sig_alg",
    "receipt",
    "receipt_hash",
    "claimed_graphrag",
    "token_spend",
    "token_budget",
    "schema",
    "unit_id",
    "unit_kind",
    "workspace_id",
    "tenant_id",
)


def payload_bytes(payload: Any) -> bytes:
    blob = json.dumps(payload, sort_keys=True, default=str, separators=(",", ":"))
    return blob.encode("utf-8")


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def is_pointer(payload: Any) -> bool:
    return (
        isinstance(payload, Mapping) and bool(payload.get("tstack")) and bool(payload.get("path"))
    )


def _protected_copy(payload: Mapping[str, Any]) -> Dict[str, Any]:
    kept: Dict[str, Any] = {}
    for key in PROTECTED_FIELDS:
        if key in payload:
            kept[key] = payload[key]
    return kept


def handoff_envelope(
    *,
    unit_id: str,
    path: str,
    nbytes: int,
    digest: str,
    run_id: str = "",
) -> list[str]:
    return [
        "FLOWUNIT HANDOFF",
        f"unit: {unit_id}",
        f"run: {run_id or '-'}",
        f"path: {path}",
        f"bytes: {nbytes} sha256: {digest}",
    ]


def offload_payload(
    payload: Any,
    *,
    dest_dir: Path,
    unit_id: str,
    run_id: str = "",
    threshold: int = OFFLOAD_THRESHOLD_BYTES,
) -> Any:
    """Write bulky payloads to ``dest_dir`` and return a pointer envelope."""
    if is_pointer(payload):
        return payload
    raw = payload_bytes(payload)
    if len(raw) <= int(threshold):
        return payload
    dest_dir = Path(dest_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)
    safe_unit = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in unit_id) or "unit"
    path = dest_dir / f"{safe_unit}.json"
    path.write_bytes(raw)
    digest = sha256_hex(raw)
    envelope: Dict[str, Any] = {
        "tstack": True,
        "offloaded": True,
        "unit_id": unit_id,
        "run_id": run_id,
        "path": str(path),
        "bytes": len(raw),
        "sha256": digest,
        "envelope": handoff_envelope(
            unit_id=unit_id,
            path=str(path),
            nbytes=len(raw),
            digest=digest,
            run_id=run_id,
        ),
    }
    if isinstance(payload, Mapping):
        envelope.update(_protected_copy(payload))
        envelope["tstack"] = True
        envelope["offloaded"] = True
    return envelope


def resolve_pointer(payload: Any) -> Any:
    """Load an offloaded payload and verify byte count + SHA-256."""
    if not is_pointer(payload):
        return payload
    path = Path(str(payload.get("path") or ""))
    if not path.is_file():
        raise FileNotFoundError(f"tstack pointer missing: {path}")
    raw = path.read_bytes()
    expected_bytes = int(payload.get("bytes") or 0)
    expected_hash = str(payload.get("sha256") or "")
    if expected_bytes and len(raw) != expected_bytes:
        raise ValueError(f"tstack byte mismatch for {path}: {len(raw)} != {expected_bytes}")
    digest = sha256_hex(raw)
    if expected_hash and digest != expected_hash:
        raise ValueError(f"tstack sha256 mismatch for {path}")
    loaded = json.loads(raw.decode("utf-8"))
    return loaded


def resolve_prior_outputs(rows: Optional[Iterable[Any]]) -> list[Any]:
    resolved = []
    for row in rows or []:
        resolved.append(resolve_pointer(row) if is_pointer(row) else row)
    return resolved


def run_artifact_dir(
    *,
    run_id: str,
    persist_directory: Optional[Path] = None,
) -> Path:
    from .kill_law import persist_dir

    root = Path(persist_directory) if persist_directory is not None else persist_dir()
    dest = root / "runs" / (run_id or "run")
    dest.mkdir(parents=True, exist_ok=True)
    return dest
