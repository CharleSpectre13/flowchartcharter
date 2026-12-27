"""Deprecated 1-release shim for flowchartcharter.survival.

Import from flowchartcharter.extras.survival instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.survival is deprecated and will be removed after one release; "
    "import from flowchartcharter.extras.survival instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.extras.survival import (  # noqa: F401
    RISK_SCHEMA_SPIKE,
    RISK_TOKEN_SPIKE,
    RISK_LATENCY_SPIKE,
    RISK_DRIFT_SPIKE,
    RISK_DECAY_ON_CLEAN,
    RISK_FIRE_HARD,
    ERROR_LEDGER_FIRE,
    TOKEN_CEILING_RATIO,
    SurvivalStatus,
    GenerationParameters,
    LedgerEntry,
    TelemetryLedger,
    risk_from_ledger,
    status_from_risk,
    generation_params_for_risk,
    build_worker_system_prompt,
    LeanRehireDecision,
    lean_rehire_check,
    should_fire_from_ledger,
)

__all__ = [
    "RISK_SCHEMA_SPIKE",
    "RISK_TOKEN_SPIKE",
    "RISK_LATENCY_SPIKE",
    "RISK_DRIFT_SPIKE",
    "RISK_DECAY_ON_CLEAN",
    "RISK_FIRE_HARD",
    "ERROR_LEDGER_FIRE",
    "TOKEN_CEILING_RATIO",
    "SurvivalStatus",
    "GenerationParameters",
    "LedgerEntry",
    "TelemetryLedger",
    "risk_from_ledger",
    "status_from_risk",
    "generation_params_for_risk",
    "build_worker_system_prompt",
    "LeanRehireDecision",
    "lean_rehire_check",
    "should_fire_from_ledger",
]
