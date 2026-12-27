"""Deprecated 1-release shim for flowchartcharter.skills.

Import from flowchartcharter.extras.skills instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.skills is deprecated and will be removed after one release; "
    "import from flowchartcharter.extras.skills instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.extras.skills import (  # noqa: F401
    RosterAction,
    MuscleMemoryRecord,
    MuscleMemoryStore,
    AgentSkillRuntime,
    init_boss_agent,
)

__all__ = [
    "RosterAction",
    "MuscleMemoryRecord",
    "MuscleMemoryStore",
    "AgentSkillRuntime",
    "init_boss_agent",
]
