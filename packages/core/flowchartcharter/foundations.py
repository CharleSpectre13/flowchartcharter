"""Deprecated 1-release shim for flowchartcharter.foundations.

Import from flowchartcharter.extras.foundations instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.foundations is deprecated and will be removed after one release; "
    "import from flowchartcharter.extras.foundations instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.extras.foundations import (  # noqa: F401
    FoundationalStructure,
    FOUNDATIONS,
    FLOW_UNIT_BLUEPRINT,
    CORPORATE_LADDER,
    foundations_table,
    blueprint_export,
)

__all__ = [
    "FoundationalStructure",
    "FOUNDATIONS",
    "FLOW_UNIT_BLUEPRINT",
    "CORPORATE_LADDER",
    "foundations_table",
    "blueprint_export",
]
