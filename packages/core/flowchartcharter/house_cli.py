"""Deprecated 1-release shim for flowchartcharter.house_cli.

Import from flowchartcharter.extras.house_cli instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.house_cli is deprecated and will be removed after one release; "
    "import from flowchartcharter.extras.house_cli instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.extras.house_cli import main  # noqa: F401

__all__ = [
    "main",
]


if __name__ == "__main__":
    raise SystemExit(main())
