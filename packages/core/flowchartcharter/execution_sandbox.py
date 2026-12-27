"""Deprecated 1-release shim for flowchartcharter.execution_sandbox.

Import from flowchartcharter.extras.execution_sandbox instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.execution_sandbox is deprecated and will be removed after one release; "
    "import from flowchartcharter.extras.execution_sandbox instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.extras.execution_sandbox import (  # noqa: F401
    ALLOWED_ACTIONS,
    DENIED_ACTIONS,
    SandboxPolicyError,
    SandboxPolicy,
    ExecutionSandbox,
)

__all__ = [
    "ALLOWED_ACTIONS",
    "DENIED_ACTIONS",
    "SandboxPolicyError",
    "SandboxPolicy",
    "ExecutionSandbox",
]
