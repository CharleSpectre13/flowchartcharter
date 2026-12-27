"""Deprecated 1-release shim for flowchartcharter.quantum.

Import from flowchartcharter.extras.quantum instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.quantum is deprecated and will be removed after one release; "
    "import from flowchartcharter.extras.quantum instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.extras.quantum import (  # noqa: F401
    PATH_STANDARD,
    PATH_CLEANSING,
    PATH_LITE,
    DEFAULT_PATHS,
    PATH_ENTROPY_AFFINITY,
    DEFAULT_PATH_COSTS,
    PathAmplitude,
    SuperpositionState,
    MeasurementRecord,
    shannon_entropy,
    contextual_entropy,
    entropy_affinity_weight,
    apply_cfo_budget_matrix,
    build_superposition,
    measure,
    reinforce,
    entanglement_score,
    QuantumRouter,
    quantum_path_select,
)

__all__ = [
    "PATH_STANDARD",
    "PATH_CLEANSING",
    "PATH_LITE",
    "DEFAULT_PATHS",
    "PATH_ENTROPY_AFFINITY",
    "DEFAULT_PATH_COSTS",
    "PathAmplitude",
    "SuperpositionState",
    "MeasurementRecord",
    "shannon_entropy",
    "contextual_entropy",
    "entropy_affinity_weight",
    "apply_cfo_budget_matrix",
    "build_superposition",
    "measure",
    "reinforce",
    "entanglement_score",
    "QuantumRouter",
    "quantum_path_select",
]
