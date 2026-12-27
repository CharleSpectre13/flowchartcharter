"""Deprecated 1-release shim for flowchartcharter.elastic.

Import from flowchartcharter.extras.elastic instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.elastic is deprecated and will be removed after one release; "
    "import from flowchartcharter.extras.elastic instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.extras.elastic import (  # noqa: F401
    CAPABILITY_KEYWORDS,
    PhantomRecord,
    ElasticRequisitionBoard,
)

__all__ = [
    "CAPABILITY_KEYWORDS",
    "PhantomRecord",
    "ElasticRequisitionBoard",
]
