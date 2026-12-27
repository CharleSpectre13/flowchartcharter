"""Deprecated 1-release shim for flowchartcharter.headhunter.

Import from flowchartcharter.extras.headhunter instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.headhunter is deprecated and will be removed after one release; "
    "import from flowchartcharter.extras.headhunter instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.extras.headhunter import (  # noqa: F401
    TalentProfile,
    SandboxTalentResult,
    HeadhunterDecision,
    HeadhunterProtocol,
    status_from_risk_safe,
    headhunter_after_fire,
)

__all__ = [
    "TalentProfile",
    "SandboxTalentResult",
    "HeadhunterDecision",
    "HeadhunterProtocol",
    "status_from_risk_safe",
    "headhunter_after_fire",
]
