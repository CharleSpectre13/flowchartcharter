"""Deprecated 1-release shim for flowchartcharter.simulation_sandbox.

Import from flowchartcharter.extras.simulation_sandbox instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.simulation_sandbox is deprecated and will be removed after one release; "
    "import from flowchartcharter.extras.simulation_sandbox instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.extras.simulation_sandbox import (  # noqa: F401
    SandboxScenario,
    SandboxReport,
    DEFAULT_SCENARIOS,
    SimulationSandbox,
    run_phase2_sandbox,
    ScenarioSandbox,
)

__all__ = [
    "SandboxScenario",
    "SandboxReport",
    "DEFAULT_SCENARIOS",
    "SimulationSandbox",
    "run_phase2_sandbox",
    "ScenarioSandbox",
]
