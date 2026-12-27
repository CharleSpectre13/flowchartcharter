"""Deprecated 1-release shim for flowchartcharter.charter.

Import from flowchartcharter.extras.charter instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.charter is deprecated and will be removed after one release; "
    "import from flowchartcharter.extras.charter instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.extras.charter import (  # noqa: F401
    FlowUnit,
    CharterState,
    Charter,
)

__all__ = [
    "FlowUnit",
    "CharterState",
    "Charter",
]
