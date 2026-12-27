"""Deprecated 1-release shim for flowchartcharter.security.

Import from flowchartcharter.extras.security instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.security is deprecated and will be removed after one release; "
    "import from flowchartcharter.extras.security instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.extras.security import (  # noqa: F401
    API_KEY_HEADER,
    admin_key_configured,
    admin_open_mode,
    admin_key_file_path,
    ensure_admin_key_on_boot,
    require_admin_key,
)

__all__ = [
    "API_KEY_HEADER",
    "admin_key_configured",
    "admin_open_mode",
    "admin_key_file_path",
    "ensure_admin_key_on_boot",
    "require_admin_key",
]
