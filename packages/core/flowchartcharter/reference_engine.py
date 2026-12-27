"""Deprecated 1-release shim for flowchartcharter.reference_engine.

Import from flowchartcharter.extras.reference_engine instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.reference_engine is deprecated and will be removed after one release; "
    "import from flowchartcharter.extras.reference_engine instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.extras.reference_engine import (  # noqa: F401
    TypedFlowUnit,
    AgentFitness,
    CFOHaltError,
    ReferenceQuantumRouter,
    QuantumRouter,
    WorkerAgent,
    BossAgent,
    default_playbook,
    apply_reference_telemetry,
    run_reference_simulation,
)

__all__ = [
    "TypedFlowUnit",
    "AgentFitness",
    "CFOHaltError",
    "ReferenceQuantumRouter",
    "QuantumRouter",
    "WorkerAgent",
    "BossAgent",
    "default_playbook",
    "apply_reference_telemetry",
    "run_reference_simulation",
]
