#!/usr/bin/env python3
"""Wave 2 scoped runtime — isolated kill switches and artifact directories."""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "packages" / "core"))

from flowchartcharter.harness import HarnessKernel  # noqa: E402
from flowchartcharter.kill_law import (  # noqa: E402
    persist_dir,
    refuse_side_effect,
    reset_runtime_scopes,
    set_workspace,
)
from flowchartcharter.system import FlowChartCharterSystem  # noqa: E402


def test_default_persist_dir_is_not_shared_workspace_artifacts() -> None:
    old_harness = os.environ.pop("FCC_HARNESS_DIR", None)
    old_runtime = os.environ.pop("FCC_RUNTIME_DIR", None)
    reset_runtime_scopes()
    try:
        path = persist_dir()
        assert "/workspace/artifacts/fcc_harness" not in str(path)
        assert ".fcc-runtime" in str(path) or path.name
        print("OK default persist dir", path)
    finally:
        if old_harness is not None:
            os.environ["FCC_HARNESS_DIR"] = old_harness
        if old_runtime is not None:
            os.environ["FCC_RUNTIME_DIR"] = old_runtime
        reset_runtime_scopes()


def test_isolated_workspaces_have_independent_kill_switches() -> None:
    reset_runtime_scopes()
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        os.environ["FCC_RUNTIME_DIR"] = str(root)
        os.environ.pop("FCC_HARNESS_DIR", None)
        os.environ["FCC_HARNESS_PERSIST"] = "1"

        set_workspace("alpha")
        dir_a = persist_dir()
        kernel_a = HarnessKernel(persist=True, workspace_id="alpha")
        kernel_a.halt("alpha_stop")
        assert (dir_a / "halt.json").is_file()
        assert kernel_a.kill.armed is False

        set_workspace("beta")
        dir_b = persist_dir()
        kernel_b = HarnessKernel(persist=True, workspace_id="beta")
        assert dir_a != dir_b
        assert kernel_b.kill.armed is True
        assert not (dir_b / "halt.json").is_file()
        assert refuse_side_effect("ActionUnit_GitHubPR") is None

        set_workspace("alpha")
        assert refuse_side_effect("ActionUnit_GitHubPR") == "kill_switch_halted"
        kernel_a.arm()
        os.environ["FCC_HARNESS_PERSIST"] = "0"
        os.environ.pop("FCC_RUNTIME_DIR", None)
        reset_runtime_scopes()
        print("OK isolated kill switches", dir_a.name, dir_b.name)


def test_systems_in_different_tenants_do_not_share_halt() -> None:
    reset_runtime_scopes()
    with tempfile.TemporaryDirectory() as td:
        os.environ["FCC_RUNTIME_DIR"] = td
        os.environ.pop("FCC_HARNESS_DIR", None)
        os.environ["FCC_HARNESS_PERSIST"] = "0"
        os.environ["FCC_TENANT_ID"] = "tenant-a"
        os.environ["FCC_WORKSPACE"] = "tenant-a"
        sys_a = FlowChartCharterSystem(seed=1)
        sys_a.harness.halt("tenant_a")
        os.environ["FCC_TENANT_ID"] = "tenant-b"
        os.environ["FCC_WORKSPACE"] = "tenant-b"
        sys_b = FlowChartCharterSystem(seed=2)
        snap = sys_b.execute_charter("independent tenant job")
        assert snap.get("halted") is not True
        sys_a.harness.arm()
        os.environ.pop("FCC_RUNTIME_DIR", None)
        os.environ.pop("FCC_TENANT_ID", None)
        os.environ.pop("FCC_WORKSPACE", None)
        reset_runtime_scopes()
        print("OK tenant systems isolated")


def main() -> None:
    test_default_persist_dir_is_not_shared_workspace_artifacts()
    test_isolated_workspaces_have_independent_kill_switches()
    test_systems_in_different_tenants_do_not_share_halt()
    print("ALL_WAVE2_RUNTIME_SCOPE_TESTS_PASSED")


if __name__ == "__main__":
    main()
