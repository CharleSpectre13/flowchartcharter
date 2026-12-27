"""Deprecated 1-release shim for flowchartcharter.retrieval_port.

Import from flowchartcharter.extras.retrieval_port instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.retrieval_port is deprecated and will be removed after one release; "
    "import from flowchartcharter.extras.retrieval_port instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.extras.retrieval_port import (  # noqa: F401
    RetrievalHit,
    RetrievalResult,
    RetrievalPort,
)

__all__ = [
    "RetrievalHit",
    "RetrievalResult",
    "RetrievalPort",
]
