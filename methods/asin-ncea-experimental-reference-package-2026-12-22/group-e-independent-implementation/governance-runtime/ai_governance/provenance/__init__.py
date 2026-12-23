"""
AI Governance Provenance — Agent attribution and lineage tracking.

Inspired by git-ai: every governance decision is linked to its
originating agent, model, and prompt context for full auditability.
"""

from .types import (
    AgentIdentity,
    CodeAttribution,
    PromptProvenance,
    ProvenanceRecord,
    ProvenanceChain,
)
from .engine import ProvenanceEngine

__all__ = [
    "AgentIdentity",
    "CodeAttribution",
    "PromptProvenance",
    "ProvenanceRecord",
    "ProvenanceChain",
    "ProvenanceEngine",
]
