"""
Tests for the Provenance Engine module.

Covers AgentIdentity, PromptProvenance, CodeAttribution, ProvenanceRecord,
ProvenanceChain, and the full ProvenanceEngine (blame, stats, persistence).
"""

import os
import tempfile
import time

import pytest

from ai_governance.provenance.types import (
    AgentIdentity,
    CodeAttribution,
    PromptProvenance,
    ProvenanceRecord,
    ProvenanceChain,
)
from ai_governance.provenance.engine import ProvenanceEngine


# ── Test Helpers ──

def _make_agent(agent_id: str = "agent-001", model_id: str = "gpt-4") -> AgentIdentity:
    return AgentIdentity(
        agent_id=agent_id,
        agent_name=f"Agent-{agent_id}",
        model_id=model_id,
        model_version="2024-06",
        provider="openai",
        session_id="session-abc-123",
    )


def _make_prompt(prompt_hash: str = "abc123") -> PromptProvenance:
    return PromptProvenance(
        prompt_hash=prompt_hash,
        prompt_truncated="Process customer refund for...",
        intent_tags=["customer-update", "financial"],
        requirements_hash="req-456",
        architecture_decision="ADR-012",
    )


def _make_attribution(
    generated_by: str = "gpt-4",
    human_pct: float = 0.0,
    ai_pct: float = 1.0,
) -> CodeAttribution:
    return CodeAttribution(
        line_range="133-141",
        human_percentage=human_pct,
        ai_percentage=ai_pct,
        generated_by=generated_by,
        generation_time="2024-06-15T10:30:00Z",
    )


def _make_record(
    agent_id: str = "agent-001",
    model_id: str = "gpt-4",
    receipt_id: str = "",
) -> ProvenanceRecord:
    return ProvenanceRecord(
        record_id=f"rec-{agent_id}",
        agent=_make_agent(agent_id, model_id),
        prompt=_make_prompt(),
        attribution=_make_attribution(generated_by=model_id),
        timestamp_ns=time.time_ns(),
        receipt_id=receipt_id,
    )


# ═══════════════════════════════════════════════
#  Tests: Frozen Dataclasses (Immutability)
# ═══════════════════════════════════════════════


class TestAgentIdentity:
    def test_creation(self):
        a = AgentIdentity(
            agent_id="agent-001",
            agent_name="FinAssist-01",
            model_id="gpt-4",
            model_version="2024-06",
            provider="openai",
            session_id="session-123",
        )
        assert a.agent_id == "agent-001"
        assert a.model_id == "gpt-4"
        assert a.provider == "openai"

    def test_defaults(self):
        a = AgentIdentity(agent_id="agent-002")
        assert a.agent_name == ""
        assert a.model_id == ""
        assert a.session_id == ""

    def test_frozen(self):
        a = AgentIdentity(agent_id="agent-001")
        with pytest.raises(Exception):
            a.agent_id = "agent-002"

    def test_hashable(self):
        a1 = AgentIdentity(agent_id="a1", model_id="gpt-4")
        a2 = AgentIdentity(agent_id="a1", model_id="gpt-4")
        assert hash(a1) == hash(a2)
        assert a1 == a2


class TestPromptProvenance:
    def test_creation(self):
        p = PromptProvenance(
            prompt_hash="sha256-abc",
            prompt_truncated="Update customer...",
            intent_tags=["update", "financial"],
            requirements_hash="req-789",
            architecture_decision="ADR-003",
        )
        assert p.prompt_hash == "sha256-abc"
        assert len(p.intent_tags) == 2

    def test_defaults(self):
        p = PromptProvenance(prompt_hash="sha256-xyz")
        assert p.prompt_truncated == ""
        assert p.intent_tags == []
        assert p.requirements_hash == ""

    def test_frozen(self):
        p = PromptProvenance(prompt_hash="sha256-abc")
        with pytest.raises(Exception):
            p.prompt_hash = "changed"


class TestCodeAttribution:
    def test_creation(self):
        c = CodeAttribution(
            line_range="10-20",
            human_percentage=0.3,
            ai_percentage=0.7,
            generated_by="claude",
            generation_time="2024-06-15T12:00:00Z",
        )
        assert c.line_range == "10-20"
        assert c.human_percentage == 0.3
        assert c.ai_percentage == 0.7

    def test_defaults(self):
        c = CodeAttribution()
        assert c.line_range == ""
        assert c.human_percentage == 0.0
        assert c.ai_percentage == 0.0

    def test_frozen(self):
        c = CodeAttribution(line_range="1-5")
        with pytest.raises(Exception):
            c.line_range = "6-10"

    def test_percentage_bounds(self):
        c = CodeAttribution(human_percentage=1.5, ai_percentage=-0.5)
        # Engine does not enforce bounds; values are just stored
        assert c.human_percentage == 1.5
        assert c.ai_percentage == -0.5


class TestProvenanceRecord:
    def test_creation(self):
        agent = _make_agent()
        prompt = _make_prompt()
        attr = _make_attribution()
        r = ProvenanceRecord(
            record_id="rec-001",
            agent=agent,
            prompt=prompt,
            attribution=attr,
            timestamp_ns=1_000_000,
            receipt_id="rcpt-001",
        )
        assert r.record_id == "rec-001"
        assert r.receipt_id == "rcpt-001"
        assert r.agent.agent_id == "agent-001"

    def test_frozen(self):
        r = _make_record()
        with pytest.raises(Exception):
            r.record_id = "changed"

    def test_nested_frozen(self):
        r = _make_record()
        # The record is frozen, but nested dataclasses are also frozen
        with pytest.raises(Exception):
            r.agent.agent_id = "tampered"


class TestProvenanceChain:
    def test_empty_chain(self):
        chain = ProvenanceChain()
        assert chain.records == []

    def test_append_records(self):
        chain = ProvenanceChain()
        r = _make_record()
        chain.records.append(r)
        assert len(chain.records) == 1


# ═══════════════════════════════════════════════
#  Tests: ProvenanceEngine
# ═══════════════════════════════════════════════


class TestProvenanceEngineRecord:
    def test_record_returns_provenance_record(self):
        engine = ProvenanceEngine()
        result = engine.record(
            agent=_make_agent(),
            prompt=_make_prompt(),
            attribution=_make_attribution(),
        )
        assert isinstance(result, ProvenanceRecord)
        assert result.record_id != ""
        assert result.timestamp_ns > 0

    def test_record_links_receipt(self):
        engine = ProvenanceEngine()
        result = engine.record(
            agent=_make_agent(),
            prompt=_make_prompt(),
            attribution=_make_attribution(),
            receipt_id="rcpt-999",
        )
        assert result.receipt_id == "rcpt-999"

    def test_record_stores_in_memory(self):
        engine = ProvenanceEngine()
        r = engine.record(
            agent=_make_agent(),
            prompt=_make_prompt(),
            attribution=_make_attribution(),
        )
        all_records = engine.get_all_records()
        assert len(all_records) == 1
        assert all_records[0].record_id == r.record_id

    def test_multiple_records(self):
        engine = ProvenanceEngine()
        for i in range(5):
            engine.record(
                agent=_make_agent(agent_id=f"agent-{i}"),
                prompt=_make_prompt(),
                attribution=_make_attribution(),
            )
        assert len(engine.get_all_records()) == 5


class TestProvenanceEngineBlame:
    def test_blame_finds_by_receipt_id(self):
        engine = ProvenanceEngine()
        engine.record(
            agent=_make_agent(),
            prompt=_make_prompt(),
            attribution=_make_attribution(),
            receipt_id="rcpt-target",
        )
        found = engine.blame("rcpt-target")
        assert found is not None
        assert found.receipt_id == "rcpt-target"

    def test_blame_not_found(self):
        engine = ProvenanceEngine()
        assert engine.blame("nonexistent") is None

    def test_blame_returns_most_recent_match(self):
        engine = ProvenanceEngine()
        engine.record(
            agent=_make_agent(agent_id="agent-a"),
            prompt=_make_prompt(),
            attribution=_make_attribution(),
            receipt_id="rcpt-shared",
        )
        time.sleep(0.01)
        engine.record(
            agent=_make_agent(agent_id="agent-b"),
            prompt=_make_prompt(),
            attribution=_make_attribution(),
            receipt_id="rcpt-shared",
        )
        found = engine.blame("rcpt-shared")
        assert found is not None
        assert found.agent.agent_id == "agent-b"

    def test_blame_agent(self):
        engine = ProvenanceEngine()
        engine.record(
            agent=_make_agent(agent_id="alpha"),
            prompt=_make_prompt(),
            attribution=_make_attribution(),
        )
        engine.record(
            agent=_make_agent(agent_id="beta"),
            prompt=_make_prompt(),
            attribution=_make_attribution(),
        )
        engine.record(
            agent=_make_agent(agent_id="alpha"),
            prompt=_make_prompt(),
            attribution=_make_attribution(),
        )
        alpha_records = engine.blame_agent("alpha")
        assert len(alpha_records) == 2
        for rec in alpha_records:
            assert rec.agent.agent_id == "alpha"

    def test_blame_agent_empty(self):
        engine = ProvenanceEngine()
        assert engine.blame_agent("nobody") == []

    def test_blame_model(self):
        engine = ProvenanceEngine()
        engine.record(
            agent=_make_agent(agent_id="a1", model_id="gpt-4"),
            prompt=_make_prompt(),
            attribution=_make_attribution(generated_by="gpt-4"),
        )
        engine.record(
            agent=_make_agent(agent_id="a2", model_id="claude-3.5"),
            prompt=_make_prompt(),
            attribution=_make_attribution(generated_by="claude-3.5"),
        )
        engine.record(
            agent=_make_agent(agent_id="a3", model_id="gpt-4"),
            prompt=_make_prompt(),
            attribution=_make_attribution(generated_by="gpt-4"),
        )
        gpt_records = engine.blame_model("gpt-4")
        assert len(gpt_records) == 2
        for rec in gpt_records:
            assert rec.agent.model_id == "gpt-4"

    def test_blame_model_empty(self):
        engine = ProvenanceEngine()
        assert engine.blame_model("no-model") == []

    def test_blame_session(self):
        engine = ProvenanceEngine()
        engine.record(
            agent=_make_agent(agent_id="a1", model_id="gpt-4"),
            prompt=_make_prompt(),
            attribution=_make_attribution(),
        )
        engine.record(
            agent=AgentIdentity(
                agent_id="a2",
                agent_name="Agent-a2",
                model_id="gpt-4",
                session_id="other-session",
            ),
            prompt=_make_prompt(),
            attribution=_make_attribution(),
        )
        session_records = engine.blame_session("session-abc-123")
        assert len(session_records) == 1
        assert session_records[0].agent.agent_id == "a1"


class TestProvenanceEngineAttributionStats:
    def test_empty_stats(self):
        engine = ProvenanceEngine()
        stats = engine.attribution_stats()
        assert stats["total_records"] == 0
        assert stats["human_percentage"] == 0.0
        assert stats["ai_percentage"] == 0.0

    def test_single_ai_record(self):
        engine = ProvenanceEngine()
        engine.record(
            agent=_make_agent(),
            prompt=_make_prompt(),
            attribution=_make_attribution(human_pct=0.0, ai_pct=1.0),
        )
        stats = engine.attribution_stats()
        assert stats["total_records"] == 1
        assert stats["human_percentage"] == 0.0
        assert stats["ai_percentage"] == 1.0

    def test_mixed_attribution(self):
        engine = ProvenanceEngine()
        engine.record(
            agent=_make_agent(agent_id="a1"),
            prompt=_make_prompt(),
            attribution=_make_attribution(human_pct=0.2, ai_pct=0.8),
        )
        engine.record(
            agent=_make_agent(agent_id="a2"),
            prompt=_make_prompt(),
            attribution=_make_attribution(human_pct=0.5, ai_pct=0.5),
        )
        stats = engine.attribution_stats()
        assert stats["total_records"] == 2
        assert stats["human_percentage"] == 0.35
        assert stats["ai_percentage"] == 0.65

    def test_by_agent_breakdown(self):
        engine = ProvenanceEngine()
        engine.record(
            agent=_make_agent(agent_id="alpha"),
            prompt=_make_prompt(),
            attribution=_make_attribution(),
        )
        engine.record(
            agent=_make_agent(agent_id="beta"),
            prompt=_make_prompt(),
            attribution=_make_attribution(),
        )
        engine.record(
            agent=_make_agent(agent_id="alpha"),
            prompt=_make_prompt(),
            attribution=_make_attribution(),
        )
        stats = engine.attribution_stats()
        assert stats["by_agent"]["alpha"] == 2
        assert stats["by_agent"]["beta"] == 1

    def test_by_model_breakdown(self):
        engine = ProvenanceEngine()
        engine.record(
            agent=_make_agent(agent_id="a1", model_id="gpt-4"),
            prompt=_make_prompt(),
            attribution=_make_attribution(generated_by="gpt-4"),
        )
        engine.record(
            agent=_make_agent(agent_id="a2", model_id="claude-3.5"),
            prompt=_make_prompt(),
            attribution=_make_attribution(generated_by="claude-3.5"),
        )
        stats = engine.attribution_stats()
        assert stats["by_model"]["gpt-4"] == 1
        assert stats["by_model"]["claude-3.5"] == 1

    def test_by_generator_breakdown(self):
        engine = ProvenanceEngine()
        engine.record(
            agent=_make_agent(),
            prompt=_make_prompt(),
            attribution=_make_attribution(generated_by="gpt-4"),
        )
        engine.record(
            agent=_make_agent(),
            prompt=_make_prompt(),
            attribution=_make_attribution(generated_by="human"),
        )
        stats = engine.attribution_stats()
        assert stats["by_generator"]["gpt-4"] == 1
        assert stats["by_generator"]["human"] == 1


class TestProvenanceEngineExport:
    def test_export_empty(self):
        engine = ProvenanceEngine()
        log = engine.export_attribution_log()
        assert log == []

    def test_export_structure(self):
        engine = ProvenanceEngine()
        engine.record(
            agent=_make_agent(),
            prompt=_make_prompt(),
            attribution=_make_attribution(),
            receipt_id="rcpt-1",
        )
        log = engine.export_attribution_log()
        assert len(log) == 1
        entry = log[0]
        assert "record_id" in entry
        assert "timestamp_ns" in entry
        assert "receipt_id" in entry
        assert "agent" in entry
        assert "prompt" in entry
        assert "attribution" in entry
        assert entry["receipt_id"] == "rcpt-1"

    def test_export_agent_structure(self):
        engine = ProvenanceEngine()
        engine.record(
            agent=_make_agent(),
            prompt=_make_prompt(),
            attribution=_make_attribution(),
        )
        log = engine.export_attribution_log()
        agent = log[0]["agent"]
        assert agent["agent_id"] == "agent-001"
        assert agent["agent_name"] == "Agent-agent-001"
        assert agent["model_id"] == "gpt-4"
        assert agent["model_version"] == "2024-06"
        assert agent["provider"] == "openai"
        assert agent["session_id"] == "session-abc-123"

    def test_export_prompt_structure(self):
        engine = ProvenanceEngine()
        engine.record(
            agent=_make_agent(),
            prompt=_make_prompt(),
            attribution=_make_attribution(),
        )
        log = engine.export_attribution_log()
        prompt = log[0]["prompt"]
        assert prompt["prompt_hash"] == "abc123"
        assert prompt["intent_tags"] == ["customer-update", "financial"]
        assert prompt["requirements_hash"] == "req-456"

    def test_export_attribution_structure(self):
        engine = ProvenanceEngine()
        engine.record(
            agent=_make_agent(),
            prompt=_make_prompt(),
            attribution=_make_attribution(),
        )
        log = engine.export_attribution_log()
        attr = log[0]["attribution"]
        assert attr["line_range"] == "133-141"
        assert attr["human_percentage"] == 0.0
        assert attr["ai_percentage"] == 1.0
        assert attr["generated_by"] == "gpt-4"


class TestProvenanceEnginePersistence:
    def test_in_memory_no_persistence(self):
        engine = ProvenanceEngine()
        engine.record(
            agent=_make_agent(),
            prompt=_make_prompt(),
            attribution=_make_attribution(),
        )
        # No storage_path, so nothing written to disk
        assert len(engine.get_all_records()) == 1

    def test_persistence_round_trip(self):
        with tempfile.NamedTemporaryFile(delete=False, suffix=".json") as f:
            path = f.name
        try:
            engine1 = ProvenanceEngine(storage_path=path)
            engine1.record(
                agent=_make_agent(),
                prompt=_make_prompt(),
                attribution=_make_attribution(),
                receipt_id="rcpt-persist",
            )

            engine2 = ProvenanceEngine(storage_path=path)
            records = engine2.get_all_records()
            assert len(records) == 1
            assert records[0].receipt_id == "rcpt-persist"
            assert records[0].agent.agent_id == "agent-001"
            assert records[0].agent.model_id == "gpt-4"
        finally:
            os.unlink(path)

    def test_persistence_multiple_records(self):
        with tempfile.NamedTemporaryFile(delete=False, suffix=".json") as f:
            path = f.name
        try:
            engine1 = ProvenanceEngine(storage_path=path)
            for i in range(3):
                engine1.record(
                    agent=_make_agent(agent_id=f"agent-{i}"),
                    prompt=_make_prompt(),
                    attribution=_make_attribution(),
                )

            engine2 = ProvenanceEngine(storage_path=path)
            assert len(engine2.get_all_records()) == 3
        finally:
            os.unlink(path)

    def test_persistence_load_nonexistent_file(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, "nonexistent.json")
            engine = ProvenanceEngine(storage_path=path)
            assert engine.get_all_records() == []

    def test_persistence_with_blame(self):
        with tempfile.NamedTemporaryFile(delete=False, suffix=".json") as f:
            path = f.name
        try:
            engine1 = ProvenanceEngine(storage_path=path)
            engine1.record(
                agent=_make_agent(),
                prompt=_make_prompt(),
                attribution=_make_attribution(),
                receipt_id="rcpt-blame-test",
            )

            engine2 = ProvenanceEngine(storage_path=path)
            found = engine2.blame("rcpt-blame-test")
            assert found is not None
            assert found.agent.agent_id == "agent-001"
        finally:
            os.unlink(path)

    def test_persistence_with_stats(self):
        with tempfile.NamedTemporaryFile(delete=False, suffix=".json") as f:
            path = f.name
        try:
            engine1 = ProvenanceEngine(storage_path=path)
            engine1.record(
                agent=_make_agent(),
                prompt=_make_prompt(),
                attribution=_make_attribution(human_pct=0.2, ai_pct=0.8),
                receipt_id="rcpt-1",
            )
            engine1.record(
                agent=_make_agent(agent_id="agent-002"),
                prompt=_make_prompt(),
                attribution=_make_attribution(human_pct=0.6, ai_pct=0.4),
                receipt_id="rcpt-2",
            )

            engine2 = ProvenanceEngine(storage_path=path)
            stats = engine2.attribution_stats()
            assert stats["total_records"] == 2
            assert stats["human_percentage"] == 0.4
            assert stats["ai_percentage"] == 0.6
        finally:
            os.unlink(path)

    def test_clear(self):
        engine = ProvenanceEngine()
        engine.record(
            agent=_make_agent(),
            prompt=_make_prompt(),
            attribution=_make_attribution(),
        )
        assert len(engine.get_all_records()) == 1
        engine.clear()
        assert engine.get_all_records() == []

    def test_persistence_file_format(self):
        with tempfile.NamedTemporaryFile(delete=False, suffix=".json") as f:
            path = f.name
        try:
            engine = ProvenanceEngine(storage_path=path)
            engine.record(
                agent=_make_agent(),
                prompt=_make_prompt(),
                attribution=_make_attribution(),
            )

            with open(path, "r", encoding="utf-8") as f:
                payload = __import__("json").load(f)

            assert payload["version"] == "1.0"
            assert "records" in payload
            assert isinstance(payload["records"], list)
            assert len(payload["records"]) == 1
            assert "agent" in payload["records"][0]
            assert "prompt" in payload["records"][0]
            assert "attribution" in payload["records"][0]
        finally:
            os.unlink(path)


class TestProvenanceEngineMultipleAgents:
    def test_complex_scenario(self):
        """Real-world scenario: multiple agents, models, receipts."""
        engine = ProvenanceEngine()

        # Agent 1 (GPT-4) makes 2 decisions
        for i in range(2):
            engine.record(
                agent=_make_agent(agent_id="agent-001", model_id="gpt-4"),
                prompt=_make_prompt(),
                attribution=_make_attribution(generated_by="gpt-4", human_pct=0.1, ai_pct=0.9),
                receipt_id=f"rcpt-{i}",
            )

        # Agent 2 (Claude) makes 1 decision
        engine.record(
            agent=_make_agent(agent_id="agent-002", model_id="claude-3.5"),
            prompt=_make_prompt(),
            attribution=_make_attribution(generated_by="claude-3.5", human_pct=0.3, ai_pct=0.7),
            receipt_id="rcpt-2",
        )

        # Agent 3 (Human override) makes 1 decision
        engine.record(
            agent=AgentIdentity(
                agent_id="human-reviewer",
                agent_name="Senior Reviewer",
                model_id="",
                provider="human",
            ),
            prompt=_make_prompt(),
            attribution=_make_attribution(generated_by="human", human_pct=1.0, ai_pct=0.0),
            receipt_id="rcpt-3",
        )

        # Blame checks
        assert engine.blame("rcpt-0").agent.agent_id == "agent-001"
        assert engine.blame("rcpt-2").agent.model_id == "claude-3.5"
        assert engine.blame("rcpt-3").attribution.generated_by == "human"

        # Agent blame
        assert len(engine.blame_agent("agent-001")) == 2
        assert len(engine.blame_agent("agent-002")) == 1
        assert len(engine.blame_agent("human-reviewer")) == 1

        # Model blame
        assert len(engine.blame_model("gpt-4")) == 2
        assert len(engine.blame_model("claude-3.5")) == 1
        assert len(engine.blame_model("")) == 1  # Human reviewer

        # Stats
        stats = engine.attribution_stats()
        assert stats["total_records"] == 4
        assert stats["human_percentage"] == 0.375  # (0.1 + 0.1 + 0.3 + 1.0) / 4
        assert stats["ai_percentage"] == 0.625    # (0.9 + 0.9 + 0.7 + 0.0) / 4
        assert stats["by_agent"]["agent-001"] == 2
        assert stats["by_agent"]["agent-002"] == 1
        assert stats["by_agent"]["human-reviewer"] == 1
        assert stats["by_model"]["gpt-4"] == 2
        assert stats["by_model"]["claude-3.5"] == 1
        assert stats["by_generator"]["gpt-4"] == 2
        assert stats["by_generator"]["claude-3.5"] == 1
        assert stats["by_generator"]["human"] == 1

        # Export
        log = engine.export_attribution_log()
        assert len(log) == 4


class TestProvenanceEngineEdgeCases:
    def test_empty_strings_as_ids(self):
        engine = ProvenanceEngine()
        engine.record(
            agent=AgentIdentity(agent_id=""),
            prompt=PromptProvenance(prompt_hash=""),
            attribution=CodeAttribution(),
            receipt_id="",
        )
        assert len(engine.get_all_records()) == 1
        assert engine.get_all_records()[0].agent.agent_id == ""

    def test_unicode_in_fields(self):
        engine = ProvenanceEngine()
        engine.record(
            agent=AgentIdentity(
                agent_id="agent-日本語",
                agent_name="テストエージェント",
            ),
            prompt=PromptProvenance(
                prompt_hash="hash123",
                prompt_truncated="顧客の返金を処理...",
            ),
            attribution=_make_attribution(),
        )
        records = engine.get_all_records()
        assert len(records) == 1
        assert records[0].agent.agent_id == "agent-日本語"
        assert records[0].prompt.prompt_truncated == "顧客の返金を処理..."

    def test_special_characters_in_fields(self):
        engine = ProvenanceEngine()
        engine.record(
            agent=AgentIdentity(
                agent_id="agent@domain#123",
                agent_name="Agent <special>",
            ),
            prompt=PromptProvenance(
                prompt_hash="sha256:abc\ndef",
                prompt_truncated='{"json": "value"}',
            ),
            attribution=CodeAttribution(
                line_range="1-10\n11-20",
                generated_by="model\twith\ttabs",
            ),
        )
        records = engine.get_all_records()
        assert records[0].agent.agent_id == "agent@domain#123"
        assert records[0].attribution.generated_by == "model\twith\ttabs"

    def test_very_long_prompt_truncated(self):
        long_prompt = "x" * 10000
        engine = ProvenanceEngine()
        engine.record(
            agent=_make_agent(),
            prompt=PromptProvenance(
                prompt_hash="hash",
                prompt_truncated=long_prompt[:200],
            ),
            attribution=_make_attribution(),
        )
        assert len(engine.get_all_records()) == 1

    def test_many_tags(self):
        engine = ProvenanceEngine()
        tags = [f"tag-{i}" for i in range(100)]
        engine.record(
            agent=_make_agent(),
            prompt=PromptProvenance(prompt_hash="h", intent_tags=tags),
            attribution=_make_attribution(),
        )
        assert len(engine.get_all_records()[0].prompt.intent_tags) == 100
