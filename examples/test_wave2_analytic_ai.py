#!/usr/bin/env python3
"""Wave 2 /analytic-ai — metric contracts, scoreboard, root cause."""
from __future__ import annotations

import json
import os
import sys
import tempfile
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "packages" / "core"))
os.environ["FCC_LLM_PROVIDER"] = "mock"
os.environ["FCC_HARNESS_PERSIST"] = "0"

from flowchartcharter.analytic_ai import (  # noqa: E402
    MetricContractError,
    run_root_cause,
    run_scoreboard,
    validate_metric_contract,
)
from flowchartcharter.playbook_compiler import compile_playbook  # noqa: E402
from flowchartcharter.system import FlowChartCharterSystem  # noqa: E402
from typer.testing import CliRunner  # noqa: E402
from flowchartcharter.fcc_cli import app  # noqa: E402

CONTRACTS = ROOT / "examples" / "analytic" / "sample_contracts.yaml"
OBS = ROOT / "examples" / "analytic" / "sample_observations.json"
CHARTER = ROOT / "library" / "analytic_scoreboard.yaml"
runner = CliRunner()


def test_contract_requires_all_fields() -> None:
    try:
        validate_metric_contract({"id": "x", "baseline": "1"})
        raise AssertionError("expected missing-field error")
    except MetricContractError as exc:
        assert "missing" in str(exc)
    print("OK contract missing fields rejected")


def test_contract_decimal_exact() -> None:
    contract = validate_metric_contract(
        {
            "id": "signup_rate",
            "baseline": "0.120",
            "target": "0.180",
            "unit": "ratio",
            "direction": "higher_is_better",
            "source": "warehouse.signups",
            "freshness": "7d",
        }
    )
    assert contract.baseline == Decimal("0.120")
    assert contract.target - contract.baseline == Decimal("0.060")
    print("OK decimal exact math")


def test_scoreboard_no_fabricated_numbers() -> None:
    board = run_scoreboard(CONTRACTS, OBS, simulated=False)
    by_id = {row["id"]: row for row in board["metrics"]}
    assert by_id["signup_rate"]["observed"] == "0.110"
    assert by_id["signup_rate"]["delta_vs_baseline"] == "-0.010"
    assert by_id["signup_rate"]["status"] == "miss"
    assert by_id["p95_latency_ms"]["observed"] == "280"
    assert by_id["p95_latency_ms"]["status"] == "hit_target"
    assert by_id["refund_rate"]["observed"] is None
    assert by_id["refund_rate"]["status"] == "unknown"
    assert by_id["refund_rate"]["claim"] == "unknown"
    assert board["fabricated"] is False
    assert board["status"] == "verified"
    assert board["provenance"]["sha256"]
    print("OK scoreboard exact + unknown missing metric")


def test_root_cause_uses_evidence_only() -> None:
    board = run_scoreboard(CONTRACTS, OBS, simulated=False)
    report = run_root_cause(board, OBS, simulated=False)
    assert report["misses"] == 1
    cause = report["causes"][0]
    assert cause["metric_id"] == "signup_rate"
    assert cause["claim"] == "verified"
    assert cause["evidence"][0]["evidence_id"] == "ev-checkout-drop"
    assert cause["confidence"] == "0.70"
    assert report["fabricated"] is False
    print("OK root cause ranked from evidence")


def test_simulated_status_is_explicit() -> None:
    board = run_scoreboard(CONTRACTS, OBS, simulated=True)
    assert board["simulated"] is True
    assert board["status"] == "simulated"
    assert board["metrics"][0]["claim"] in {"simulated", "unknown"}
    print("OK simulated labeling")


def test_charterfile_analytic_unit_compiles_and_runs() -> None:
    pb = compile_playbook(CHARTER)
    assert pb.flow_units[0].unit_kind == "analytic"
    sys_ = FlowChartCharterSystem(seed=21)
    sys_.load_playbook(CHARTER)
    result = sys_.execute_compiled("analytic scoreboard")
    assert result["units_total"] == 1
    unit = result["unit_results"][0]
    from flowchartcharter.tstack import resolve_pointer

    resolved = resolve_pointer(unit)
    assert resolved.get("ok") is True
    data = resolved.get("data") or {}
    assert data.get("schema") == "fcc.scoreboard.v1"
    print("OK analytic Charterfile run")


def test_cli_scoreboard_and_root_cause() -> None:
    with tempfile.TemporaryDirectory() as td:
        board_path = Path(td) / "scoreboard.json"
        cause_path = Path(td) / "root_cause.json"
        r1 = runner.invoke(
            app,
            [
                "analytic",
                "scoreboard",
                "--contracts",
                str(CONTRACTS),
                "--observations",
                str(OBS),
                "--out",
                str(board_path),
                "--local",
            ],
        )
        assert r1.exit_code == 0, r1.stdout + r1.stderr
        board = json.loads(board_path.read_text(encoding="utf-8"))
        assert board["schema"] == "fcc.scoreboard.v1"
        r2 = runner.invoke(
            app,
            [
                "analytic",
                "root-cause",
                "--scoreboard",
                str(board_path),
                "--observations",
                str(OBS),
                "--out",
                str(cause_path),
                "--local",
            ],
        )
        assert r2.exit_code == 0, r2.stdout + r2.stderr
        report = json.loads(cause_path.read_text(encoding="utf-8"))
        assert report["schema"] == "fcc.root_cause.v1"
        print("OK cli analytic scoreboard + root-cause")


def main() -> None:
    test_contract_requires_all_fields()
    test_contract_decimal_exact()
    test_scoreboard_no_fabricated_numbers()
    test_root_cause_uses_evidence_only()
    test_simulated_status_is_explicit()
    test_charterfile_analytic_unit_compiles_and_runs()
    test_cli_scoreboard_and_root_cause()
    print("ALL_WAVE2_ANALYTIC_AI_TESTS_PASSED")


if __name__ == "__main__":
    main()
