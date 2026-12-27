"""Deprecated 1-release shim for flowchartcharter.starter_house.

Import from flowchartcharter.house instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.starter_house is deprecated and will be removed after one release; "
    "import from flowchartcharter.house instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.house import (  # noqa: F401
    STARTER_CHARTER,
    STARTER_DOCS,
    starter_seeded,
)

__all__ = [
    "STARTER_CHARTER",
    "STARTER_DOCS",
    "starter_seeded",
]
