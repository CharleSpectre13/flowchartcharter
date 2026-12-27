"""Deprecated 1-release shim for flowchartcharter.llm_providers.

Import from flowchartcharter.extras.llm_providers instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.llm_providers is deprecated and will be removed after one release; "
    "import from flowchartcharter.extras.llm_providers instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.extras.llm_providers import (  # noqa: F401
    GoldenTask,
    GoldenEvalResult,
    DEFAULT_GOLDEN_TASKS,
    ProviderInfo,
    list_providers,
    active_provider_name,
    provider_is_simulated,
    run_golden_evals,
)

__all__ = [
    "GoldenTask",
    "GoldenEvalResult",
    "DEFAULT_GOLDEN_TASKS",
    "ProviderInfo",
    "list_providers",
    "active_provider_name",
    "provider_is_simulated",
    "run_golden_evals",
]
