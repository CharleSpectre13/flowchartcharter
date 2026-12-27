"""Deprecated 1-release shim for flowchartcharter.durable_notebook.

Import from flowchartcharter.extras.durable_notebook instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.durable_notebook is deprecated and will be removed after one release; "
    "import from flowchartcharter.extras.durable_notebook instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.extras.durable_notebook import (  # noqa: F401
    NotebookRecord,
    DurableNotebook,
)

__all__ = [
    "NotebookRecord",
    "DurableNotebook",
]
