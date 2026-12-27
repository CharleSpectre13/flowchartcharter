"""Deprecated 1-release shim for flowchartcharter.llm_bridge.

Import from flowchartcharter.extras.llm_bridge instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.llm_bridge is deprecated and will be removed after one release; "
    "import from flowchartcharter.extras.llm_bridge instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.extras.llm_bridge import (  # noqa: F401
    PROVIDER_SPECIFIC_ENV,
    DEFAULT_MODELS,
    DEFAULT_BASE_URLS,
    ollama_reachable,
    detect_live_provider,
    resolve_provider_key,
    default_model_for,
    ProviderUsage,
    SamplingParams,
    ChatResult,
    LLMNodeOutput,
    LLMBridgeConfig,
    LLMBridge,
    format_worker_live_prompt,
)

__all__ = [
    "PROVIDER_SPECIFIC_ENV",
    "DEFAULT_MODELS",
    "DEFAULT_BASE_URLS",
    "ollama_reachable",
    "detect_live_provider",
    "resolve_provider_key",
    "default_model_for",
    "ProviderUsage",
    "SamplingParams",
    "ChatResult",
    "LLMNodeOutput",
    "LLMBridgeConfig",
    "LLMBridge",
    "format_worker_live_prompt",
]
