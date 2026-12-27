#!/usr/bin/env python3
"""Wave 3: 14-module core, shims, Coach Trust Ruling, tenant binding."""
from __future__ import annotations

import importlib
import json
import os
import sys
import tempfile
import warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "packages" / "core"))
os.environ.setdefault("FCC_LLM_PROVIDER", "mock")

from flowchartcharter import CORE_MODULES  # noqa: E402
from flowchartcharter.house import (  # noqa: E402
    _META,
    _digest,
    evaluate_ruling,
    format_ruling_card,
    issue_receipt,
    sign_hash,
    verify_receipt,
)
from flowchartcharter.system import FlowChartCharterSystem  # noqa: E402
from flowchartcharter.tenant import bind_tenant  # noqa: E402

PKG = ROOT / "packages" / "core" / "flowchartcharter"
MERGED_SHIMS = {
    "house_sign": "house",
    "stranger_receipt": "house",
    "first_day": "house",
    "starter_house": "house",
    "metrics": "fitness",
}
_ENV_KEYS = (
    "FCC_HARNESS_PERSIST",
    "FCC_HOUSE_SIGN",
    "FCC_HARNESS_DIR",
    "FCC_HOUSE_PATH",
    "FCC_HOUSE_PUBKEY",
    "FCC_LLM_PROVIDER",
    "FCC_RUNTIME_DIR",
    "FCC_TENANT_ID",
    "FCC_WORKSPACE",
    "FCC_ADMIN_KEY",
    "FCC_ADMIN_OPEN",
)


def _snapshot_env() -> dict[str, str | None]:
    return {key: os.environ.get(key) for key in _ENV_KEYS}


def _restore_env(saved: dict[str, str | None]) -> None:
    for key, value in saved.items():
        if value is None:
            os.environ.pop(key, None)
        else:
            os.environ[key] = value


def _kernel_files() -> list[str]:
    names = []
    for path in sorted(PKG.glob("*.py")):
        if path.stem in {"__init__", "__main__"}:
            continue
        text = path.read_text(encoding="utf-8")
        if "Deprecated 1-release shim" in text:
            continue
        names.append(path.stem)
    return names


def test_core_modules_manifest_is_exactly_fourteen() -> None:
    assert len(CORE_MODULES) == 14
    assert len(set(CORE_MODULES)) == 14
    kernel = _kernel_files()
    assert kernel == sorted(CORE_MODULES) or set(kernel) == set(CORE_MODULES)
    assert set(kernel) == set(CORE_MODULES)
    for name in CORE_MODULES:
        path = PKG / f"{name}.py"
        assert path.is_file(), name
        assert "Deprecated 1-release shim" not in path.read_text(encoding="utf-8")
    print("OK CORE_MODULES", ",".join(CORE_MODULES))


def test_shims_reexport_and_warn() -> None:
    shims = []
    for path in sorted(PKG.glob("*.py")):
        text = path.read_text(encoding="utf-8")
        if "Deprecated 1-release shim" in text:
            shims.append(path.stem)
    assert len(shims) == 44
    for name in shims:
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always", DeprecationWarning)
            mod = importlib.import_module(f"flowchartcharter.{name}")
            importlib.reload(mod)
        messages = [
            str(item.message) for item in caught if item.category is DeprecationWarning
        ]
        assert messages, name
        joined = " ".join(messages)
        assert "deprecated" in joined.lower()
        if name in MERGED_SHIMS:
            assert f"flowchartcharter.{MERGED_SHIMS[name]}" in joined
        else:
            assert f"flowchartcharter.extras.{name}" in joined
            extras = importlib.import_module(f"flowchartcharter.extras.{name}")
            assert extras is not None
    print("OK shims", len(shims))


def _resign(receipt: dict) -> dict:
    body = {k: v for k, v in receipt.items() if k not in _META}
    prev = str(receipt.get("previousReceiptHash") or "")
    digest = _digest(prev, body)
    receipt["hash"] = digest
    receipt.update(sign_hash(digest))
    return receipt


def _fresh_receipt(**overrides: object) -> tuple[dict, Path]:
    tmp = Path(tempfile.mkdtemp())
    os.environ["FCC_HARNESS_PERSIST"] = "1"
    os.environ["FCC_HOUSE_SIGN"] = "1"
    os.environ["FCC_HARNESS_DIR"] = str(tmp)
    os.environ["FCC_HOUSE_PATH"] = str(tmp / "house.jsonl")
    os.environ["FCC_LLM_PROVIDER"] = "mock"
    system = FlowChartCharterSystem(seed=21)
    rec = issue_receipt(system)
    rec.update(overrides)
    return _resign(rec), tmp / "house.pub"


def _isolated(fn):  # type: ignore[no-untyped-def]
    def wrapper() -> None:
        saved = _snapshot_env()
        try:
            fn()
        finally:
            _restore_env(saved)

    wrapper.__name__ = fn.__name__
    return wrapper


@_isolated
def test_ruling_simulated_first_day_receipt() -> None:
    rec, pub = _fresh_receipt()
    ruling = evaluate_ruling(rec, trusted_key=str(pub))
    assert rec.get("simulated") is True
    assert ruling["verdict"] == "SIMULATED"
    assert ruling["signature"] == "sig_ok"
    assert ruling["fingerprint"]
    assert ruling["maker_ne_checker"] is True
    card = format_ruling_card(ruling)
    assert "SIMULATED" in card
    assert "Maker" in card
    print("OK ruling SIMULATED", ruling["fingerprint"])


@_isolated
def test_ruling_trusted_non_simulated() -> None:
    rec, pub = _fresh_receipt(simulated=False)
    ruling = evaluate_ruling(rec, trusted_key=str(pub))
    assert ruling["verdict"] == "TRUSTED", ruling
    assert ruling["signature"] == "sig_ok"
    print("OK ruling TRUSTED")


@_isolated
def test_ruling_unverified_wrong_key_tamper_and_maker() -> None:
    rec, pub = _fresh_receipt(simulated=False)
    other = Path(tempfile.mkdtemp()) / "other.pub"
    other.write_bytes(b"\x11" * 32)
    wrong = evaluate_ruling(rec, trusted_key=str(other))
    assert wrong["verdict"] == "UNVERIFIED"
    assert wrong["signature"] != "sig_ok"

    tampered = dict(rec)
    tampered["token_spend"] = int(tampered.get("token_spend") or 0) + 99
    bad_hash = evaluate_ruling(tampered, trusted_key=str(pub))
    assert bad_hash["verdict"] == "UNVERIFIED"
    assert bad_hash["hash_ok"] is False

    same = dict(rec)
    same["maker_id"] = "Boss"
    same["checker_id"] = "Boss"
    same["checker_isolated"] = False
    same = _resign(same)
    maker = evaluate_ruling(same, trusted_key=str(pub))
    assert maker["verdict"] == "UNVERIFIED"
    assert maker["maker_ne_checker"] is False
    print("OK ruling UNVERIFIED cases")


@_isolated
def test_ruling_halted() -> None:
    rec, pub = _fresh_receipt(simulated=False, halt="HALTED")
    ruling = evaluate_ruling(rec, trusted_key=str(pub))
    assert ruling["verdict"] == "HALTED", ruling
    print("OK ruling HALTED")


@_isolated
def test_cli_ruling_and_first_day_card() -> None:
    from typer.testing import CliRunner

    from flowchartcharter.fcc_cli import app
    from flowchartcharter.house import run_first_day_onboarding

    runner = CliRunner()
    with tempfile.TemporaryDirectory() as td:
        dest = Path(td) / "first-day"
        result = run_first_day_onboarding(out_dir=dest)
        ruling_path = dest / "ruling.json"
        assert ruling_path.is_file()
        blob = json.loads(ruling_path.read_text(encoding="utf-8"))
        assert blob["verdict"] == "SIMULATED"
        assert result["ruling"]["verdict"] == "SIMULATED"
        invoked = runner.invoke(
            app,
            [
                "ruling",
                str(dest / "receipt.json"),
                "--key",
                str(dest / "house.pub"),
            ],
        )
        assert invoked.exit_code == 0, invoked.stdout + invoked.stderr
        text = (invoked.stdout or "") + (invoked.stderr or "")
        assert "SIMULATED" in text
        first = runner.invoke(app, ["first-day", "--local", "--out", str(dest / "cli")])
        assert first.exit_code == 0, first.stdout + first.stderr
        shown = (first.stdout or "") + (first.stderr or "")
        assert "One-Glance Coach Trust Ruling" in shown
        assert "SIMULATED" in shown
    print("OK cli ruling + first-day card")


@_isolated
def test_tenant_receipt_and_halt_isolation() -> None:
    from flowchartcharter.harness import HarnessKernel
    from flowchartcharter.kill_law import reset_runtime_scopes, set_workspace

    rec, pub = _fresh_receipt()
    rec["tenant_id"] = "tenant-a"
    rec = _resign(rec)
    assert verify_receipt(rec, expected_tenant="tenant-a") is True
    assert verify_receipt(rec, expected_tenant="tenant-b") is False
    ruling_b = evaluate_ruling(rec, trusted_key=str(pub), expected_tenant="tenant-b")
    assert ruling_b["verdict"] == "UNVERIFIED"

    reset_runtime_scopes()
    with tempfile.TemporaryDirectory() as td:
        os.environ["FCC_RUNTIME_DIR"] = td
        os.environ.pop("FCC_HARNESS_DIR", None)
        os.environ["FCC_HARNESS_PERSIST"] = "0"
        bind_tenant("tenant-a")
        kernel_a = HarnessKernel(persist=False, workspace_id="tenant-a")
        bind_tenant("tenant-b")
        kernel_b = HarnessKernel(persist=False, workspace_id="tenant-b")
        set_workspace("tenant-a")
        kernel_a.halt("tenant_a_stop")
        assert kernel_a.kill.armed is False
        set_workspace("tenant-b")
        assert kernel_b.kill.armed is True
        os.environ.pop("FCC_RUNTIME_DIR", None)
        reset_runtime_scopes()
    print("OK tenant receipt + halt isolation")


@_isolated
def test_api_tenant_halt_isolation() -> None:
    from fastapi.testclient import TestClient

    from flowchartcharter.api_server import create_app
    from flowchartcharter.kill_law import reset_runtime_scopes

    os.environ["FCC_ADMIN_KEY"] = "test-admin-key"
    os.environ["FCC_ADMIN_OPEN"] = "0"
    os.environ["FCC_HARNESS_PERSIST"] = "0"
    reset_runtime_scopes()
    headers_a = {"X-API-Key": "test-admin-key", "X-FCC-Tenant": "tenant-a"}
    headers_b = {"X-API-Key": "test-admin-key", "X-FCC-Tenant": "tenant-b"}
    app = create_app()
    with TestClient(app) as client:
        halted = client.post("/system/harness/halt", headers=headers_a)
        assert halted.status_code == 200, halted.text
        assert halted.json().get("tenant_id") == "tenant-a"
        assert halted.json().get("armed") is False
        status_b = client.get("/system/harness", headers=headers_b)
        assert status_b.status_code == 200, status_b.text
        assert status_b.json().get("tenant_id") == "tenant-b"
        assert status_b.json().get("armed") is True
        status_a = client.get("/system/harness", headers=headers_a)
        assert status_a.json().get("armed") is False
        client.post("/system/harness/arm", headers=headers_a)
    reset_runtime_scopes()
    print("OK API tenant halt isolation")


def main() -> None:
    test_core_modules_manifest_is_exactly_fourteen()
    test_shims_reexport_and_warn()
    test_ruling_simulated_first_day_receipt()
    test_ruling_trusted_non_simulated()
    test_ruling_unverified_wrong_key_tamper_and_maker()
    test_ruling_halted()
    test_cli_ruling_and_first_day_card()
    test_tenant_receipt_and_halt_isolation()
    test_api_tenant_halt_isolation()
    print("ALL_WAVE3_TESTS_PASSED")


if __name__ == "__main__":
    main()
