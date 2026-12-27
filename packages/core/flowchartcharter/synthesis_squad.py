"""Deprecated 1-release shim for flowchartcharter.synthesis_squad.

Import from flowchartcharter.extras.synthesis_squad instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.synthesis_squad is deprecated and will be removed after one release; "
    "import from flowchartcharter.extras.synthesis_squad instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.extras.synthesis_squad import (  # noqa: F401
    CommunityMapResult,
    GlobalSynthesisReport,
    SynthesisSquadMember,
    LazyGlobalSynthesisSquad,
)

__all__ = [
    "CommunityMapResult",
    "GlobalSynthesisReport",
    "SynthesisSquadMember",
    "LazyGlobalSynthesisSquad",
]
