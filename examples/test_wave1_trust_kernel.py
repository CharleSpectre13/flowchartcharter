#!/usr/bin/env python3
"""Wave 1 trust-kernel regressions: vault restore, pinned receipts, mock honesty."""
from __future__ import annotations

import base64
import json
import os
import sys
import tempfile
from io import StringIO
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "packages" / "core"))

from flowchartcharter.house_sign import (  # noqa: E402
    load_or_create_keys,
    sign_hash,
    verify_sig,
)
from flowchartcharter.secret_vault import SecretScrubber  # noqa: E402
from flowchartcharter.state_persister import StatePersister  # noqa: E402
from flowchartcharter.system import FlowChartCharterSystem  # noqa: E402


def test_accounting_keys_survive_scrub() -> None:
    raw = {
        "token_spend": 42,
        "token_budget": 5000,
        "token_cost": 12,
        "FCC_GITHUB_TOKEN": "ghp_ABC123XYZ789FakeTokenForTestXX",
        "api_key": "secret-value",
        "note": "safe",
    }
    clean = SecretScrubber.scrub(raw)
    assert clean["token_spend"] == 42
    assert clean["token_budget"] == 5000
    assert clean["token_cost"] == 12
    assert clean["FCC_GITHUB_TOKEN"] == "REDACTED_BY_FCC_VAULT"
    assert clean["api_key"] == "REDACTED_BY_FCC_VAULT"
    assert clean["note"] == "safe"
    print("OK accounting keys preserved, secrets scrubbed")


def test_save_and_restore_after_scrub() -> None:
    with tempfile.TemporaryDirectory() as td:
        path = str(Path(td) / "system_state.json")
        persister = StatePersister(path)
        s1 = FlowChartCharterSystem(seed=11)
        s1.persister = persister
        s1.execute_charter("Legacy Code Refactor")
        spend = s1.token_spend
        budget = s1.token_budget
        persister.save(s1)
        on_disk = json.loads(Path(path).read_text(encoding="utf-8"))
        assert on_disk["token_spend"] == spend
        assert on_disk["token_budget"] == budget
        assert on_disk["token_spend"] != "REDACTED_BY_FCC_VAULT"
        s2 = FlowChartCharterSystem(seed=99)
        s2.persister = persister
        report = s2.restore_state()
        assert report.get("restored") is True
        assert s2.token_spend == spend
        assert s2.token_budget == budget
        print("OK save-and-restore", spend, budget)


def _issue_signed(digest: str = "abc123") -> dict:
    signed = sign_hash(digest)
    return {"hash": digest, **signed}


def test_pinned_key_accepts_house_signature() -> None:
    with tempfile.TemporaryDirectory() as td:
        os.environ["FCC_HARNESS_PERSIST"] = "1"
        os.environ["FCC_HOUSE_SIGN"] = "1"
        os.environ["FCC_HOUSE_PATH"] = str(Path(td) / "house.jsonl")
        rec = _issue_signed("digest-ok")
        pub_path = Path(td) / "house.pub"
        assert pub_path.is_file()
        assert verify_sig(rec, trusted_public_key=pub_path) == "sig_ok"
        print("OK pinned house key")


def test_tampered_payload_fails() -> None:
    with tempfile.TemporaryDirectory() as td:
        os.environ["FCC_HARNESS_PERSIST"] = "1"
        os.environ["FCC_HOUSE_SIGN"] = "1"
        os.environ["FCC_HOUSE_PATH"] = str(Path(td) / "house.jsonl")
        rec = _issue_signed("digest-ok")
        rec["hash"] = "digest-tampered"
        assert verify_sig(rec, trusted_public_key=Path(td) / "house.pub") == "sig_bad"
        print("OK tampered payload rejected")


def test_untrusted_signer_fails() -> None:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

    with tempfile.TemporaryDirectory() as td:
        os.environ["FCC_HARNESS_PERSIST"] = "1"
        os.environ["FCC_HOUSE_SIGN"] = "1"
        os.environ["FCC_HOUSE_PATH"] = str(Path(td) / "house.jsonl")
        load_or_create_keys()
        attacker = Ed25519PrivateKey.generate()
        digest = "digest-forged"
        forged = {
            "hash": digest,
            "sig_alg": "ed25519",
            "sig": base64.b64encode(attacker.sign(digest.encode("utf-8"))).decode("ascii"),
            "pub": base64.b64encode(
                attacker.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)
            ).decode("ascii"),
        }
        # Embedded attacker pubkey must not self-verify.
        assert verify_sig(forged) != "sig_ok"
        assert (
            verify_sig(forged, trusted_public_key=Path(td) / "house.pub") == "sig_bad"
        )
        print("OK untrusted signer rejected")


def test_signed_receipt_without_pinned_key_is_untrusted() -> None:
    rec = {
        "hash": "x",
        "sig": base64.b64encode(b"0" * 64).decode("ascii"),
        "pub": base64.b64encode(b"1" * 32).decode("ascii"),
    }
    old_persist = os.environ.get("FCC_HARNESS_PERSIST")
    old_house = os.environ.get("FCC_HOUSE_PATH")
    old_pub = os.environ.get("FCC_HOUSE_PUBKEY")
    try:
        os.environ["FCC_HARNESS_PERSIST"] = "0"
        os.environ.pop("FCC_HOUSE_PATH", None)
        os.environ.pop("FCC_HOUSE_PUBKEY", None)
        assert verify_sig(rec) == "sig_untrusted"
    finally:
        if old_persist is None:
            os.environ.pop("FCC_HARNESS_PERSIST", None)
        else:
            os.environ["FCC_HARNESS_PERSIST"] = old_persist
        if old_house is None:
            os.environ.pop("FCC_HOUSE_PATH", None)
        else:
            os.environ["FCC_HOUSE_PATH"] = old_house
        if old_pub is None:
            os.environ.pop("FCC_HOUSE_PUBKEY", None)
        else:
            os.environ["FCC_HOUSE_PUBKEY"] = old_pub
    print("OK signed receipt without pin is untrusted")


def test_mock_runs_are_simulated_and_skip_muscle_memory() -> None:
    os.environ["FCC_LLM_PROVIDER"] = "mock"
    sys_ = FlowChartCharterSystem(seed=4)
    before = len(sys_.muscle_db.storage)
    result = sys_.execute_charter("Wave1 simulated charter job")
    assert result.get("simulated") is True
    assert float(result.get("quality") or 0.0) == 0.0
    assert result.get("trust") is False
    assert len(sys_.muscle_db.storage) == before
    print("OK mock simulated, quality 0, muscle unchanged", before)


def test_admin_key_not_printed_and_cors_defaults_local() -> None:
    from fastapi.testclient import TestClient

    from flowchartcharter.api_server import create_app

    with tempfile.TemporaryDirectory() as td:
        os.environ["FCC_STATE_PATH"] = str(Path(td) / "state.json")
        os.environ["FCC_DATA_DIR"] = td
        old_admin = os.environ.pop("FCC_ADMIN_KEY", None)
        os.environ["FCC_ADMIN_OPEN"] = "0"
        os.environ.pop("FCC_CORS_ORIGINS", None)
        buf = StringIO()
        old = sys.stdout
        sys.stdout = buf
        try:
            app = create_app()
            with TestClient(app) as client:
                health = client.get("/health")
                assert health.status_code == 200
                locked = client.post("/system/trigger-monday-sync")
                assert locked.status_code == 401
                key_file = Path(td) / "fcc_admin_key"
                assert key_file.is_file()
                mode = key_file.stat().st_mode & 0o777
                assert mode == 0o600
                secret = key_file.read_text(encoding="utf-8").strip()
                assert secret
                assert secret not in buf.getvalue()
                ok = client.post(
                    "/system/trigger-monday-sync",
                    headers={"X-API-Key": secret},
                )
                assert ok.status_code == 200, ok.text
        finally:
            sys.stdout = old
            if old_admin is None:
                os.environ.pop("FCC_ADMIN_KEY", None)
            else:
                os.environ["FCC_ADMIN_KEY"] = old_admin
        cors = None
        for mw in app.user_middleware:
            if mw.cls.__name__ == "CORSMiddleware":
                cors = mw.kwargs
        assert cors is not None
        origins = cors.get("allow_origins") or []
        assert "*" not in origins
        assert any("127.0.0.1" in o or "localhost" in o for o in origins)
        print("OK admin key file 0600, CORS local, auth intact")


def main() -> None:
    test_accounting_keys_survive_scrub()
    test_save_and_restore_after_scrub()
    test_pinned_key_accepts_house_signature()
    test_tampered_payload_fails()
    test_untrusted_signer_fails()
    test_signed_receipt_without_pinned_key_is_untrusted()
    test_mock_runs_are_simulated_and_skip_muscle_memory()
    test_admin_key_not_printed_and_cors_defaults_local()
    print("ALL_WAVE1_TRUST_KERNEL_TESTS_PASSED")


if __name__ == "__main__":
    main()
