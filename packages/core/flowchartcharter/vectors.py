"""Deprecated 1-release shim for flowchartcharter.vectors.

Import from flowchartcharter.extras.vectors instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.vectors is deprecated and will be removed after one release; "
    "import from flowchartcharter.extras.vectors instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.extras.vectors import (  # noqa: F401
    StrategyVector,
    BudgetVector,
    GovernanceVector,
    OpsVector,
    RhythmAudit,
    ExecutiveVector,
    ALLOWED_EXEC_TYPES,
    validate_executive_payload,
    vector_json,
)

__all__ = [
    "StrategyVector",
    "BudgetVector",
    "GovernanceVector",
    "OpsVector",
    "RhythmAudit",
    "ExecutiveVector",
    "ALLOWED_EXEC_TYPES",
    "validate_executive_payload",
    "vector_json",
]
