"""Deprecated 1-release shim for flowchartcharter.charter_synthesizer.

Import from flowchartcharter.extras.charter_synthesizer instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.charter_synthesizer is deprecated and will be removed after one release; "
    "import from flowchartcharter.extras.charter_synthesizer instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.extras.charter_synthesizer import (  # noqa: F401
    CharterDraftStatus,
    FlowUnitDraft,
    RosterDraft,
    SynthesizedCharterSchema,
    CfoCeilingAudit,
    CharterDraft,
    validate_synthesized_unit,
    charter_to_yaml,
    audit_cfo_ceiling,
    CharterSynthesizer,
    seed_synthesis_memories,
)

__all__ = [
    "CharterDraftStatus",
    "FlowUnitDraft",
    "RosterDraft",
    "SynthesizedCharterSchema",
    "CfoCeilingAudit",
    "CharterDraft",
    "validate_synthesized_unit",
    "charter_to_yaml",
    "audit_cfo_ceiling",
    "CharterSynthesizer",
    "seed_synthesis_memories",
]
