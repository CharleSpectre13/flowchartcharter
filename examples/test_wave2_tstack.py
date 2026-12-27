#!/usr/bin/env python3
"""Wave 2 /tstack — offload bulky FlowUnit outputs without dropping rails."""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "packages" / "core"))
os.environ["FCC_HARNESS_PERSIST"] = "0"

from flowchartcharter.tstack import (  # noqa: E402
    OFFLOAD_THRESHOLD_BYTES,
    is_pointer,
    offload_payload,
    resolve_pointer,
)


def test_small_payload_stays_inline() -> None:
    payload = {"ok": True, "note": "tiny"}
    with tempfile.TemporaryDirectory() as td:
        out = offload_payload(payload, dest_dir=Path(td), unit_id="U_small")
        assert out == payload
        assert not is_pointer(out)
    print("OK small payload inline")


def test_bulky_payload_offloads_and_resolves() -> None:
    bulky = {
        "ok": True,
        "halted": False,
        "kill_state": "ARMED",
        "simulated": True,
        "hash": "abc123",
        "sig": "sig-bytes",
        "token_spend": 12,
        "token_budget": 5000,
        "claimed_graphrag": False,
        "blob": "x" * (OFFLOAD_THRESHOLD_BYTES + 50),
    }
    with tempfile.TemporaryDirectory() as td:
        pointer = offload_payload(
            bulky, dest_dir=Path(td), unit_id="U_bulk", run_id="RUN1"
        )
        assert is_pointer(pointer)
        assert pointer["bytes"] > OFFLOAD_THRESHOLD_BYTES
        assert pointer["sha256"]
        assert len(pointer["envelope"]) == 5
        assert pointer["envelope"][0] == "FLOWUNIT HANDOFF"
        # Security / receipt rails stay on the envelope.
        assert pointer["ok"] is True
        assert pointer["halted"] is False
        assert pointer["kill_state"] == "ARMED"
        assert pointer["hash"] == "abc123"
        assert pointer["sig"] == "sig-bytes"
        assert pointer["token_spend"] == 12
        assert pointer["token_budget"] == 5000
        assert pointer["claimed_graphrag"] is False
        resolved = resolve_pointer(pointer)
        assert resolved["blob"] == bulky["blob"]
        assert resolved["hash"] == "abc123"
        print("OK bulky offload + resolve", pointer["bytes"])


def test_tampered_artifact_fails_resolve() -> None:
    bulky = {"ok": True, "blob": "y" * (OFFLOAD_THRESHOLD_BYTES + 10)}
    with tempfile.TemporaryDirectory() as td:
        pointer = offload_payload(bulky, dest_dir=Path(td), unit_id="U_tamper")
        Path(pointer["path"]).write_text('{"tampered": true}', encoding="utf-8")
        try:
            resolve_pointer(pointer)
            raise AssertionError("expected hash/byte mismatch")
        except ValueError:
            pass
        print("OK tampered artifact rejected")


def main() -> None:
    test_small_payload_stays_inline()
    test_bulky_payload_offloads_and_resolves()
    test_tampered_artifact_fails_resolve()
    print("ALL_WAVE2_TSTACK_TESTS_PASSED")


if __name__ == "__main__":
    main()
