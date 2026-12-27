"""Deprecated 1-release shim for flowchartcharter.rhythm_gate.

Import from flowchartcharter.extras.rhythm_gate instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.rhythm_gate is deprecated and will be removed after one release; "
    "import from flowchartcharter.extras.rhythm_gate instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.extras.rhythm_gate import (  # noqa: F401
    CANONICAL_MARKERS,
    W_SCHEMA,
    W_UNBLOCKED,
    W_SECRETS,
    W_BUDGET,
    W_CHECKER,
    DRY_RUN_CAP,
    DEFAULT_THRESHOLD,
    RhythmViolationError,
    ForceQualityForbidden,
    EvidenceBundle,
    marker_for_unit,
    collect_evidence,
    earned_quality,
    issues_from_evidence,
    independent_audit,
    quality_from_result,
    build_rhythm_audit,
    enforce_rhythm_or_raise,
    attach_rhythm,
)

__all__ = [
    "CANONICAL_MARKERS",
    "W_SCHEMA",
    "W_UNBLOCKED",
    "W_SECRETS",
    "W_BUDGET",
    "W_CHECKER",
    "DRY_RUN_CAP",
    "DEFAULT_THRESHOLD",
    "RhythmViolationError",
    "ForceQualityForbidden",
    "EvidenceBundle",
    "marker_for_unit",
    "collect_evidence",
    "earned_quality",
    "issues_from_evidence",
    "independent_audit",
    "quality_from_result",
    "build_rhythm_audit",
    "enforce_rhythm_or_raise",
    "attach_rhythm",
]
