"""Deprecated 1-release shim for flowchartcharter.swarm_manager.

Import from flowchartcharter.extras.swarm_manager instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.swarm_manager is deprecated and will be removed after one release; "
    "import from flowchartcharter.extras.swarm_manager instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.extras.swarm_manager import (  # noqa: F401
    SwarmItemSchema,
    SwarmItemResultSchema,
    SwarmReportSchema,
    WorkerFn,
    AsyncWorkerFn,
    TokenLedger,
    default_item_processor,
    default_async_processor,
    SwarmManager,
)

__all__ = [
    "SwarmItemSchema",
    "SwarmItemResultSchema",
    "SwarmReportSchema",
    "WorkerFn",
    "AsyncWorkerFn",
    "TokenLedger",
    "default_item_processor",
    "default_async_processor",
    "SwarmManager",
]
