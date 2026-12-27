"""Deprecated 1-release shim for flowchartcharter.stranger_receipt.

Import from flowchartcharter.house instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.stranger_receipt is deprecated and will be removed after one release; "
    "import from flowchartcharter.house instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.house import (  # noqa: F401
    issue_receipt,
    verify_receipt,
    verify_chain,
    persist_receipt,
)

__all__ = [
    "issue_receipt",
    "verify_receipt",
    "verify_chain",
    "persist_receipt",
]
