"""Deprecated 1-release shim for flowchartcharter.multi_hop_reasoner.

Import from flowchartcharter.extras.multi_hop_reasoner instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.multi_hop_reasoner is deprecated and will be removed after one release; "
    "import from flowchartcharter.extras.multi_hop_reasoner instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.extras.multi_hop_reasoner import (  # noqa: F401
    HopSchema,
    MultiHopResultSchema,
    HopExecution,
    MultiHopReasoner,
)

__all__ = [
    "HopSchema",
    "MultiHopResultSchema",
    "HopExecution",
    "MultiHopReasoner",
]
