"""Deprecated 1-release shim for flowchartcharter.live_model.

Import from flowchartcharter.extras.live_model instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.live_model is deprecated and will be removed after one release; "
    "import from flowchartcharter.extras.live_model instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.extras.live_model import (  # noqa: F401
    LiveModel,
)

__all__ = [
    "LiveModel",
]
