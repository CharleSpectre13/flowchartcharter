"""Deprecated 1-release shim for flowchartcharter.system_audit.

Import from flowchartcharter.extras.system_audit instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.system_audit is deprecated and will be removed after one release; "
    "import from flowchartcharter.extras.system_audit instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.extras.system_audit import (  # noqa: F401
    run_system_audit,
    format_audit_report,
)

__all__ = [
    "run_system_audit",
    "format_audit_report",
]
