"""
Provenance Types — Agent/model attribution data models for AI governance.

Inspired by git-ai: every governance decision is linked to the agent,
model, and prompts that generated it, creating an auditable lineage.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Any


@dataclass(frozen=True)
class AgentIdentity:
    """Identity of an AI agent making a request."""

    agent_id: str                    # e.g., "agent-001"
    agent_name: str = ""             # e.g., "FinAssist-01"
    model_id: str = ""               # e.g., "gpt-4", "claude-3.5"
    model_version: str = ""          # e.g., "2024-06"
    provider: str = ""               # e.g., "openai", "anthropic"
    session_id: str = ""             # Session correlation ID


@dataclass(frozen=True)
class PromptProvenance:
    """The prompt/context that led to this action request."""

    prompt_hash: str                 # SHA-256 of the prompt
    prompt_truncated: str = ""       # First 200 chars for display
    intent_tags: List[str] = field(default_factory=list)  # e.g., ["customer-update", "financial"]
    requirements_hash: str = ""      # Hash of requirements doc if any
    architecture_decision: str = ""  # ADR reference if applicable


@dataclass(frozen=True)
class CodeAttribution:
    """Attribution record inspired by git-ai blame."""

    line_range: str = ""             # "133-141" or "full"
    human_percentage: float = 0.0    # 0.0-1.0
    ai_percentage: float = 0.0       # 0.0-1.0
    generated_by: str = ""           # "human", "claude", "gpt-4"
    generation_time: str = ""        # ISO timestamp


@dataclass(frozen=True)
class ProvenanceRecord:
    """Complete provenance for a governance decision."""

    record_id: str
    agent: AgentIdentity
    prompt: PromptProvenance
    attribution: CodeAttribution
    timestamp_ns: int
    receipt_id: str = ""             # Links to governance receipt


@dataclass
class ProvenanceChain:
    """Chain of provenance records for audit."""

    records: List[ProvenanceRecord] = field(default_factory=list)
