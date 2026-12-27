"""Deprecated 1-release shim for flowchartcharter.muscle_memory.

Import from flowchartcharter.extras.muscle_memory instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.muscle_memory is deprecated and will be removed after one release; "
    "import from flowchartcharter.extras.muscle_memory instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.extras.muscle_memory import (  # noqa: F401
    ExecutionMemoryRecord,
    cosine_similarity,
    encode_state,
    MuscleMemoryVectorDB,
    seed_legacy_refactor,
    run_muscle_memory_simulation,
)

__all__ = [
    "ExecutionMemoryRecord",
    "cosine_similarity",
    "encode_state",
    "MuscleMemoryVectorDB",
    "seed_legacy_refactor",
    "run_muscle_memory_simulation",
]
