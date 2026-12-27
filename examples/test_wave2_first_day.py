#!/usr/bin/env python3
"""Wave 2 first-day onboarding + --local flag ergonomics."""
from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "packages" / "core"))
os.environ["FCC_LLM_PROVIDER"] = "mock"
os.environ["FCC_LIVE_WIRE"] = "1"

from typer.testing import CliRunner  # noqa: E402

from flowchartcharter.fcc_cli import app  # noqa: E402
from flowchartcharter.first_day import run_first_day_onboarding  # noqa: E402

runner = CliRunner()
LIB = ROOT / "library" / "unstructured_data_etl.yaml"


def test_local_flag_before_and_after_run() -> None:
    before = runner.invoke(app, ["--local", "run", str(LIB)])
    after = runner.invoke(app, ["run", str(LIB), "--local"])
    assert before.exit_code == 0, before.stdout + before.stderr
    assert after.exit_code == 0, after.stdout + after.stderr
    print("OK --local before and after run")


def test_first_day_onboarding_offline() -> None:
    with tempfile.TemporaryDirectory() as td:
        dest = Path(td) / "first-day"
        result = run_first_day_onboarding(out_dir=dest)
        assert result["ok"] is True
        assert Path(result["charterfile"]).is_file()
        assert Path(result["public_key"]).is_file()
        priv = Path(result["private_key_path"])
        assert priv.is_file()
        assert (priv.stat().st_mode & 0o777) == 0o600
        receipt = json.loads(Path(result["receipt_path"]).read_text(encoding="utf-8"))
        assert receipt.get("hash")
        verified = result["verified"]
        assert verified.get("ok") is True
        assert verified.get("sig") == "sig_ok"
        dumped = json.dumps(result)
        assert priv.read_bytes().hex() not in dumped
        assert result["simulated"] is True
        print("OK first-day onboarding", result["receipt_hash"][:12])


def _assert_first_day_cli(args: list[str]) -> None:
    with tempfile.TemporaryDirectory() as td:
        dest = Path(td) / "cli-first-day"
        r = runner.invoke(app, args + ["--out", str(dest)])
        assert r.exit_code == 0, r.stdout + r.stderr
        text = (r.stdout or "") + (r.stderr or "")
        assert "SIMULATED" in text
        assert "Next steps" in text
        assert (dest / "starter.yaml").is_file()
        assert (dest / "house.pub").is_file()
        assert (dest / "receipt.json").is_file()
        priv = dest / "house.ed25519"
        assert priv.is_file()
        priv_hex = priv.read_bytes().hex()
        assert priv_hex not in text
        assert "house.ed25519" not in text or "never printed" in text
        print("OK cli", " ".join(args))


def test_cli_first_day_local_before() -> None:
    _assert_first_day_cli(["--local", "first-day"])


def test_cli_first_day_local_after() -> None:
    _assert_first_day_cli(["first-day", "--local"])


def main() -> None:
    test_local_flag_before_and_after_run()
    test_first_day_onboarding_offline()
    test_cli_first_day_local_before()
    test_cli_first_day_local_after()
    print("ALL_WAVE2_FIRST_DAY_TESTS_PASSED")


if __name__ == "__main__":
    main()
