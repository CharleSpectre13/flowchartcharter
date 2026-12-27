"""Deprecated 1-release shim for flowchartcharter.house_sign.

Import from flowchartcharter.house instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.house_sign is deprecated and will be removed after one release; "
    "import from flowchartcharter.house instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.house import (  # noqa: F401
    KeyLike,
    sign_enabled,
    public_key_path,
    load_or_create_keys,
    sign_hash,
    parse_public_key,
    load_trusted_public_key,
    verify_sig,
)

__all__ = [
    "KeyLike",
    "sign_enabled",
    "public_key_path",
    "load_or_create_keys",
    "sign_hash",
    "parse_public_key",
    "load_trusted_public_key",
    "verify_sig",
]
