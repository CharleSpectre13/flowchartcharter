"""Deprecated 1-release shim for flowchartcharter.charter_memory.

Import from flowchartcharter.extras.charter_memory instead. This shim remains for one release.
"""

from __future__ import annotations

import warnings as _warnings

_warnings.warn(
    "flowchartcharter.charter_memory is deprecated and will be removed after one release; "
    "import from flowchartcharter.extras.charter_memory instead.",
    DeprecationWarning,
    stacklevel=2,
)

from flowchartcharter.extras.charter_memory import (  # noqa: F401
    TITLE_RE,
    REL_PATTERNS,
    STOP_TITLES,
    QUOTE_RE,
    ACRONYM_RE,
    TextUnit,
    ProposedGraph,
    VerifyVerdict,
    MergeReceipt,
    make_text_unit,
    stable_id,
    extract_triples,
    verify_extraction,
    ingest_text,
    run_reindex_loop,
    bind_episode,
)

__all__ = [
    "TITLE_RE",
    "REL_PATTERNS",
    "STOP_TITLES",
    "QUOTE_RE",
    "ACRONYM_RE",
    "TextUnit",
    "ProposedGraph",
    "VerifyVerdict",
    "MergeReceipt",
    "make_text_unit",
    "stable_id",
    "extract_triples",
    "verify_extraction",
    "ingest_text",
    "run_reindex_loop",
    "bind_episode",
]
