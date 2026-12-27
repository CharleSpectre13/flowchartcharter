"""Deprecated 1-release shim for flowchartcharter.analytics.

Import from flowchartcharter.extras.analytics instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.analytics is deprecated and will be removed after one release; "
    "import from flowchartcharter.extras.analytics instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.extras.analytics import (  # noqa: F401
    WORKWEEK_DAYS,
    MIN_SAMPLES_FOR_TREND,
    PROMOTE_MA_MULTIPLIER,
    TERMINATE_MA_MULTIPLIER,
    CHEAT_CODE_TOKEN_BEAT,
    CHEAT_CODE_LATENCY_BEAT,
    CHEAT_CODE_QUALITY_FLOOR,
    DailyTelemetrySnapshot,
    AgentTrend,
    RosterActionRec,
    CheatCodeExtraction,
    RosterRecommendationDossier,
    AnalyticsChief,
)

__all__ = [
    "WORKWEEK_DAYS",
    "MIN_SAMPLES_FOR_TREND",
    "PROMOTE_MA_MULTIPLIER",
    "TERMINATE_MA_MULTIPLIER",
    "CHEAT_CODE_TOKEN_BEAT",
    "CHEAT_CODE_LATENCY_BEAT",
    "CHEAT_CODE_QUALITY_FLOOR",
    "DailyTelemetrySnapshot",
    "AgentTrend",
    "RosterActionRec",
    "CheatCodeExtraction",
    "RosterRecommendationDossier",
    "AnalyticsChief",
]
