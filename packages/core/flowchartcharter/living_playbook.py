"""Deprecated 1-release shim for flowchartcharter.living_playbook.

Import from flowchartcharter.extras.living_playbook instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.living_playbook is deprecated and will be removed after one release; "
    "import from flowchartcharter.extras.living_playbook instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.extras.living_playbook import (  # noqa: F401
    OBJECTIVE_DIMS,
    DEFAULT_KPI_KEYS,
    AbstractedKPIs,
    AscendedMemoryRecord,
    objective_signature_from_payload,
    capability_map_from_path,
    kpis_from_run,
    LivingPlaybook,
    seed_living_playbook,
)

__all__ = [
    "OBJECTIVE_DIMS",
    "DEFAULT_KPI_KEYS",
    "AbstractedKPIs",
    "AscendedMemoryRecord",
    "objective_signature_from_payload",
    "capability_map_from_path",
    "kpis_from_run",
    "LivingPlaybook",
    "seed_living_playbook",
]
