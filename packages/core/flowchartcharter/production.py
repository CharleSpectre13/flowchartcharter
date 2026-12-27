"""Deprecated 1-release shim for flowchartcharter.production.

Import from flowchartcharter.extras.production instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.production is deprecated and will be removed after one release; "
    "import from flowchartcharter.extras.production instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.extras.production import (  # noqa: F401
    FlowUnitResultSchema,
    SchemaValidationReport,
    validate_llm_output,
    LLMExecutionRequest,
    LLMExecutionResponse,
    LLMExecutionClient,
    EmbeddingProvider,
    VectorBackend,
    InMemoryVectorBackend,
    QdrantVectorBackend,
    PineconeVectorBackend,
    build_vector_backend,
    ProductionMuscleMemory,
    WorkerTask,
    WorkerTaskResult,
    run_workers_parallel,
    apply_execution_to_agent,
    build_superstep_plan,
)

__all__ = [
    "FlowUnitResultSchema",
    "SchemaValidationReport",
    "validate_llm_output",
    "LLMExecutionRequest",
    "LLMExecutionResponse",
    "LLMExecutionClient",
    "EmbeddingProvider",
    "VectorBackend",
    "InMemoryVectorBackend",
    "QdrantVectorBackend",
    "PineconeVectorBackend",
    "build_vector_backend",
    "ProductionMuscleMemory",
    "WorkerTask",
    "WorkerTaskResult",
    "run_workers_parallel",
    "apply_execution_to_agent",
    "build_superstep_plan",
]
