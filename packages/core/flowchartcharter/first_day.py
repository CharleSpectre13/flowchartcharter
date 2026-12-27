"""Deprecated 1-release shim for flowchartcharter.first_day.

Import from flowchartcharter.house instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.first_day is deprecated and will be removed after one release; "
    "import from flowchartcharter.house instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.house import (  # noqa: F401
    STARTER_CHARTERFILE,
    default_first_day_dir,
    run_first_day_onboarding,
)

__all__ = [
    "STARTER_CHARTERFILE",
    "default_first_day_dir",
    "run_first_day_onboarding",
]
