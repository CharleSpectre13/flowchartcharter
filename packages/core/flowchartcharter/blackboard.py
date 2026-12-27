"""Deprecated 1-release shim for flowchartcharter.blackboard.

Import from flowchartcharter.extras.blackboard instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.blackboard is deprecated and will be removed after one release; "
    "import from flowchartcharter.extras.blackboard instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.extras.blackboard import (  # noqa: F401
    TaskRequest,
    Blackboard,
)

__all__ = [
    "TaskRequest",
    "Blackboard",
]
