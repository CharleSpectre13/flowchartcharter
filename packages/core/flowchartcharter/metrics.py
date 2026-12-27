"""Deprecated 1-release shim for flowchartcharter.metrics.

Import from flowchartcharter.fitness instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.metrics is deprecated and will be removed after one release; "
    "import from flowchartcharter.fitness instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.fitness import (  # noqa: F401
    ExecutionMetrics,
)

__all__ = [
    "ExecutionMetrics",
]
