"""Deprecated 1-release shim for flowchartcharter.observability.

Import from flowchartcharter.extras.observability instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.observability is deprecated and will be removed after one release; "
    "import from flowchartcharter.extras.observability instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.extras.observability import (  # noqa: F401
    MetricsHub,
    HUB,
    get_metrics_hub,
)

__all__ = [
    "MetricsHub",
    "HUB",
    "get_metrics_hub",
]
