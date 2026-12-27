"""Deprecated 1-release shim for flowchartcharter.prompts.

Import from flowchartcharter.extras.prompts instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.prompts is deprecated and will be removed after one release; "
    "import from flowchartcharter.extras.prompts instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.extras.prompts import (  # noqa: F401
    BOSS_AGENT_SYSTEM_PROMPT,
    BOSS_ACKNOWLEDGEMENT,
    AGENT_SKILL_SCHEMAS,
)

__all__ = [
    "BOSS_AGENT_SYSTEM_PROMPT",
    "BOSS_ACKNOWLEDGEMENT",
    "AGENT_SKILL_SCHEMAS",
]
