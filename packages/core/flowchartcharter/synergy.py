"""Deprecated 1-release shim for flowchartcharter.synergy.

Import from flowchartcharter.extras.synergy instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.synergy is deprecated and will be removed after one release; "
    "import from flowchartcharter.extras.synergy instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.extras.synergy import (  # noqa: F401
    DEFAULT_K,
    schema_keys,
    structural_divergence,
    synergy_score,
    handoff_synergy,
    mean_pair_synergy,
)

__all__ = [
    "DEFAULT_K",
    "schema_keys",
    "structural_divergence",
    "synergy_score",
    "handoff_synergy",
    "mean_pair_synergy",
]
