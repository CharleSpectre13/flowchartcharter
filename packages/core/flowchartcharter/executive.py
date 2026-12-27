"""Deprecated 1-release shim for flowchartcharter.executive.

Import from flowchartcharter.extras.executive instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.executive is deprecated and will be removed after one release; "
    "import from flowchartcharter.extras.executive instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.extras.executive import (  # noqa: F401
    CEOAgent,
    CFOAgent,
    BoardAgent,
    RhythmValidatorAgent,
    ExecutiveBoard,
)

__all__ = [
    "CEOAgent",
    "CFOAgent",
    "BoardAgent",
    "RhythmValidatorAgent",
    "ExecutiveBoard",
]
