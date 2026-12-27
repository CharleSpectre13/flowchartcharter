"""Deprecated 1-release shim for flowchartcharter.hybrid_router.

Import from flowchartcharter.extras.hybrid_router instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.hybrid_router is deprecated and will be removed after one release; "
    "import from flowchartcharter.extras.hybrid_router instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.extras.hybrid_router import (  # noqa: F401
    RouteLane,
    RouteDecision,
    HybridBossRouter,
)

__all__ = [
    "RouteLane",
    "RouteDecision",
    "HybridBossRouter",
]
