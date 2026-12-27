"""Deprecated 1-release shim for flowchartcharter.live_golden.

Import from flowchartcharter.extras.live_golden instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.live_golden is deprecated and will be removed after one release; "
    "import from flowchartcharter.extras.live_golden instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.extras.live_golden import (  # noqa: F401
    run_live_goldens,
)

__all__ = [
    "run_live_goldens",
]
