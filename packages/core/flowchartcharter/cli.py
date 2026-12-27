"""Deprecated 1-release shim for flowchartcharter.cli.

Import from flowchartcharter.extras.cli instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.cli is deprecated and will be removed after one release; "
    "import from flowchartcharter.extras.cli instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.extras.cli import audit_main  # noqa: F401

__all__ = [
    "audit_main",
]
