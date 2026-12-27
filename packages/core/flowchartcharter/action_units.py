"""Deprecated 1-release shim for flowchartcharter.action_units.

Import from flowchartcharter.extras.action_units instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.action_units is deprecated and will be removed after one release; "
    "import from flowchartcharter.extras.action_units instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.extras.action_units import (  # noqa: F401
    ENTANGLEMENT_SCHEMA_PENALTY,
    ENTANGLEMENT_HTTP_PENALTY,
    redact_secrets,
    secrets_leaked,
    ActionResult,
    SlackWebhookPayload,
    GitHubPRPayload,
    ActionUnit,
    ActionUnit_SlackWebhook,
    ActionUnit_GitHubPR,
    WorldMouthPayload,
    ActionUnit_WorldMouth,
    ACTION_REGISTRY,
    create_action_unit,
    security_audit_action_result,
)

__all__ = [
    "ENTANGLEMENT_SCHEMA_PENALTY",
    "ENTANGLEMENT_HTTP_PENALTY",
    "redact_secrets",
    "secrets_leaked",
    "ActionResult",
    "SlackWebhookPayload",
    "GitHubPRPayload",
    "ActionUnit",
    "ActionUnit_SlackWebhook",
    "ActionUnit_GitHubPR",
    "WorldMouthPayload",
    "ActionUnit_WorldMouth",
    "ACTION_REGISTRY",
    "create_action_unit",
    "security_audit_action_result",
]
