"""Five-minute offline first-day onboarding.

Writes a starter Charterfile and a local Ed25519 keypair, runs a local demo,
verifies the signed receipt against the pinned public key, and never prints
the private key.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Dict, Optional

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
    from .house import first_day, verify_receipt_path
    from .house_sign import load_or_create_keys, public_key_path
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
    simulated = bool(demo.get("simulated") or _provider_is_simulated())
    private_leaked = False
    if priv_path.is_file():
        priv_hex = priv_path.read_bytes().hex()
        dumped = json.dumps(demo, default=str)
        private_leaked = priv_hex in dumped or priv_path.read_text(encoding="latin1") in dumped

    next_steps = [
        f"fcc --local run {charter_path}",
        f"fcc verify-receipt {receipt_path} --key {pub_path}",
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
        "simulated": simulated,
        "quality": demo.get("quality"),
        "trust": demo.get("trust"),
        "charter": demo.get("charter"),
        "next_steps": next_steps,
        "private_key_leaked": private_leaked,
        "claimed_graphrag": False,
    }
