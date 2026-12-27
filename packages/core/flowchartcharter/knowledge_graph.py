"""Deprecated 1-release shim for flowchartcharter.knowledge_graph.

Import from flowchartcharter.extras.knowledge_graph instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.knowledge_graph is deprecated and will be removed after one release; "
    "import from flowchartcharter.extras.knowledge_graph instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.extras.knowledge_graph import (  # noqa: F401
    Entity,
    Relation,
    COMMUNITIES,
    build_ontology,
    KnowledgeGraph,
)

__all__ = [
    "Entity",
    "Relation",
    "COMMUNITIES",
    "build_ontology",
    "KnowledgeGraph",
]
