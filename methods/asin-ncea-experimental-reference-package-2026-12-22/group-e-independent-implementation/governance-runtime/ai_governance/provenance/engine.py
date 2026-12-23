"""
Provenance Engine — Tracks AI agent provenance for every governance decision.

Inspired by git-ai: every line of AI-generated code is linked to
the agent, model, and prompts that generated it. We extend this
to governance: every decision is linked to its originating agent.
"""

import json
import os
import time
import uuid
from typing import Any, Dict, List, Optional

from .types import AgentIdentity, CodeAttribution, PromptProvenance, ProvenanceRecord


class ProvenanceEngine:
    """Tracks AI agent provenance for every governance decision.

    Inspired by git-ai: every line of AI-generated code is linked to
    the agent, model, and prompts that generated it. We extend this
    to governance: every decision is linked to its originating agent.

    Supports in-memory and disk-persistent storage (JSON).
    """

    def __init__(self, storage_path: Optional[str] = None) -> None:
        """Initialize the provenance engine.

        Args:
            storage_path: Optional file path for JSON persistence.
        """
        self._storage_path: Optional[str] = storage_path
        self._records: List[ProvenanceRecord] = []
        if storage_path is not None and os.path.exists(storage_path):
            self._load_from_disk()

    # ── Core: Record ──

    def record(
        self,
        agent: AgentIdentity,
        prompt: PromptProvenance,
        attribution: CodeAttribution,
        receipt_id: str = "",
    ) -> ProvenanceRecord:
        """Record a new provenance entry for a governance decision.

        Args:
            agent: Identity of the AI agent.
            prompt: Prompt/context that led to the decision.
            attribution: Code attribution metadata (human vs AI).
            receipt_id: Optional linked governance receipt ID.

        Returns:
            The created ProvenanceRecord.
        """
        record = ProvenanceRecord(
            record_id=str(uuid.uuid4()),
            agent=agent,
            prompt=prompt,
            attribution=attribution,
            timestamp_ns=time.time_ns(),
            receipt_id=receipt_id,
        )
        self._records.append(record)
        self._persist()
        return record

    # ── Query: Blame (git-ai style) ──

    def blame(self, receipt_id: str) -> Optional[ProvenanceRecord]:
        """Like git-ai blame: who/what generated this decision?

        Args:
            receipt_id: The governance receipt ID to look up.

        Returns:
            The ProvenanceRecord linked to the receipt, or None.
        """
        for rec in reversed(self._records):
            if rec.receipt_id == receipt_id:
                return rec
        return None

    def blame_agent(self, agent_id: str) -> List[ProvenanceRecord]:
        """All decisions by a specific agent.

        Args:
            agent_id: The agent ID to filter by.

        Returns:
            List of ProvenanceRecords for the agent.
        """
        return [rec for rec in self._records if rec.agent.agent_id == agent_id]

    def blame_model(self, model_id: str) -> List[ProvenanceRecord]:
        """All decisions from a specific model.

        Args:
            model_id: The model ID to filter by.

        Returns:
            List of ProvenanceRecords for the model.
        """
        return [rec for rec in self._records if rec.agent.model_id == model_id]

    def blame_session(self, session_id: str) -> List[ProvenanceRecord]:
        """All decisions within a specific session.

        Args:
            session_id: The session correlation ID.

        Returns:
            List of ProvenanceRecords for the session.
        """
        return [rec for rec in self._records if rec.agent.session_id == session_id]

    # ── Analytics: Attribution Stats ──

    def attribution_stats(self) -> Dict[str, Any]:
        """Human vs AI decision percentages (like git-ai's commit stats).

        Returns:
            Dict with total records, human percentage, AI percentage,
            breakdown by agent, and breakdown by model.
        """
        total = len(self._records)
        if total == 0:
            return {
                "total_records": 0,
                "human_percentage": 0.0,
                "ai_percentage": 0.0,
                "by_agent": {},
                "by_model": {},
                "by_generator": {},
            }

        human_pct = sum(r.attribution.human_percentage for r in self._records) / total
        ai_pct = sum(r.attribution.ai_percentage for r in self._records) / total

        by_agent: Dict[str, int] = {}
        by_model: Dict[str, int] = {}
        by_generator: Dict[str, int] = {}

        for rec in self._records:
            aid = rec.agent.agent_id
            mid = rec.agent.model_id if rec.agent.model_id else "unknown"
            gen = rec.attribution.generated_by if rec.attribution.generated_by else "unknown"

            by_agent[aid] = by_agent.get(aid, 0) + 1
            by_model[mid] = by_model.get(mid, 0) + 1
            by_generator[gen] = by_generator.get(gen, 0) + 1

        return {
            "total_records": total,
            "human_percentage": round(human_pct, 4),
            "ai_percentage": round(ai_pct, 4),
            "by_agent": by_agent,
            "by_model": by_model,
            "by_generator": by_generator,
        }

    # ── Export ──

    def export_attribution_log(self) -> List[Dict]:
        """Export full attribution log for external audit.

        Returns:
            List of dicts, each representing a ProvenanceRecord.
        """
        return [_record_to_dict(rec) for rec in self._records]

    def get_all_records(self) -> List[ProvenanceRecord]:
        """Return all recorded provenance entries.

        Returns:
            List of all ProvenanceRecords.
        """
        return list(self._records)

    # ── Persistence ──

    def _persist(self) -> None:
        """Write current records to disk if storage_path is configured."""
        if self._storage_path is None:
            return
        payload = {
            "version": "1.0",
            "records": [_record_to_dict(rec) for rec in self._records],
        }
        # Atomic write: write to temp file then rename
        tmp_path = self._storage_path + ".tmp"
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, sort_keys=True)
        os.replace(tmp_path, self._storage_path)

    def _load_from_disk(self) -> None:
        """Load records from disk storage."""
        if self._storage_path is None or not os.path.exists(self._storage_path):
            return
        try:
            with open(self._storage_path, "r", encoding="utf-8") as f:
                payload = json.load(f)
            raw_records = payload.get("records", [])
            self._records = [_dict_to_record(r) for r in raw_records]
        except (json.JSONDecodeError, KeyError, TypeError):
            self._records = []

    def clear(self) -> None:
        """Clear all in-memory records. Does not delete the storage file."""
        self._records = []


# ── Serialization helpers ──

def _record_to_dict(record: ProvenanceRecord) -> Dict[str, Any]:
    """Serialize a ProvenanceRecord to a plain dictionary."""
    return {
        "record_id": record.record_id,
        "timestamp_ns": record.timestamp_ns,
        "receipt_id": record.receipt_id,
        "agent": {
            "agent_id": record.agent.agent_id,
            "agent_name": record.agent.agent_name,
            "model_id": record.agent.model_id,
            "model_version": record.agent.model_version,
            "provider": record.agent.provider,
            "session_id": record.agent.session_id,
        },
        "prompt": {
            "prompt_hash": record.prompt.prompt_hash,
            "prompt_truncated": record.prompt.prompt_truncated,
            "intent_tags": list(record.prompt.intent_tags),
            "requirements_hash": record.prompt.requirements_hash,
            "architecture_decision": record.prompt.architecture_decision,
        },
        "attribution": {
            "line_range": record.attribution.line_range,
            "human_percentage": record.attribution.human_percentage,
            "ai_percentage": record.attribution.ai_percentage,
            "generated_by": record.attribution.generated_by,
            "generation_time": record.attribution.generation_time,
        },
    }


def _dict_to_record(data: Dict[str, Any]) -> ProvenanceRecord:
    """Deserialize a dictionary back to a ProvenanceRecord."""
    agent_data = data.get("agent", {})
    prompt_data = data.get("prompt", {})
    attr_data = data.get("attribution", {})

    agent = AgentIdentity(
        agent_id=agent_data.get("agent_id", ""),
        agent_name=agent_data.get("agent_name", ""),
        model_id=agent_data.get("model_id", ""),
        model_version=agent_data.get("model_version", ""),
        provider=agent_data.get("provider", ""),
        session_id=agent_data.get("session_id", ""),
    )

    prompt = PromptProvenance(
        prompt_hash=prompt_data.get("prompt_hash", ""),
        prompt_truncated=prompt_data.get("prompt_truncated", ""),
        intent_tags=list(prompt_data.get("intent_tags", [])),
        requirements_hash=prompt_data.get("requirements_hash", ""),
        architecture_decision=prompt_data.get("architecture_decision", ""),
    )

    attribution = CodeAttribution(
        line_range=attr_data.get("line_range", ""),
        human_percentage=attr_data.get("human_percentage", 0.0),
        ai_percentage=attr_data.get("ai_percentage", 0.0),
        generated_by=attr_data.get("generated_by", ""),
        generation_time=attr_data.get("generation_time", ""),
    )

    return ProvenanceRecord(
        record_id=data.get("record_id", ""),
        agent=agent,
        prompt=prompt,
        attribution=attribution,
        timestamp_ns=data.get("timestamp_ns", 0),
        receipt_id=data.get("receipt_id", ""),
    )
