# -*- coding: utf-8 -*-
"""
🔱 PHANToM Grid :: Unit & End-to-End Verification Closure Test
============================================================
Validates MOD_AGENTIC_SYNTHESIZER:
  1. Pillar 1: Knowledge Ingestion & Podcast Synthesis
  2. 100% English Mandate (0% CJK Leak Defense)
  3. Pillar 2: Visual Architecture & Safe Framing (80%/90%)
  4. Pillar 3: Dual-Track UI & Backend Generation
  5. Track A Runner State Machine Lifecycle
  6. 2-Pass ZDR Memory Sanitization (0.000000 MB Residue)
"""
import sys
from pathlib import Path

# Add modules to sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR / "02_double_track_code"))

import pytest
from module_agentic_synthesizer import (
    AgenticSynthesizerEngine,
    IngestionDeliverables,
    VisualSynthesisDeliverables,
    DualTrackDeliverables,
)
from runner import SovereignSynthesizerRunner, PipelineState


@pytest.fixture
def engine():
    return AgenticSynthesizerEngine()


@pytest.fixture
def runner():
    return SovereignSynthesizerRunner()


def test_pillar_1_ingestion_and_podcast(engine):
    """Verifies Pillar 1 produces whitepaper, mermaid topology, and podcast script."""
    spec = "Automated sensor mesh architecture for autonomous electric vehicles."
    deliverables = engine.execute_pillar_1_ingestion(spec)

    assert deliverables.confidence_score >= 0.95
    assert len(deliverables.whitepaper_markdown) > 100
    assert "graph TD" in deliverables.mermaid_topology
    assert "dialogues" in deliverables.podcast_script
    assert len(deliverables.podcast_script["dialogues"]) >= 2
    assert deliverables.podcast_script["hosts"] == ["Alex (Lead Researcher)", "Morgan (Systems Architect)"]


def test_cjk_leak_prevention_gate(engine):
    """Verifies strict 100% English mandate catches and rejects any CJK characters."""
    cjk_polluted_text = "Autonomous mesh network with 中文污染 injection."
    with pytest.raises(ValueError) as excinfo:
        engine.execute_pillar_1_ingestion(cjk_polluted_text)
    assert "CJK Infiltration detected" in str(excinfo.value)


def test_pillar_2_visual_synthesis(engine):
    """Verifies Pillar 2 visual synthesis adheres to Title/Action safe framing & Cyberpunk palette."""
    ingest = engine.execute_pillar_1_ingestion()
    visual = engine.execute_pillar_2_visual_synthesis(ingest)

    assert visual.title_safe_ratio >= 0.80
    assert visual.action_safe_ratio >= 0.90
    assert visual.cyberpunk_palette["cyan_accent"] == "#00F0FF"
    assert "<svg" in visual.svg_diagram_mock
    assert "IBM Bob 2.0 7-Drawer State Machine" in visual.topology_map_spec["framework"]


def test_pillar_3_dual_track_synthesis(engine):
    """Verifies Pillar 3 generates Lovable frontend UI and Cursor backend modules."""
    ingest = engine.execute_pillar_1_ingestion()
    visual = engine.execute_pillar_2_visual_synthesis(ingest)
    dual = engine.execute_pillar_3_dual_track(visual)

    assert len(dual.frontend_components) >= 2
    assert any("DashboardTelemetry.tsx" in c["filename"] for c in dual.frontend_components)
    assert len(dual.backend_modules) >= 2
    assert any("kernel_pipeline.py" in m["filename"] for m in dual.backend_modules)
    assert dual.sandbox_validation_passed is True
    assert dual.ast_security_scan_clean is True


def test_track_a_runner_state_machine(runner):
    """Verifies Track A runner transitions through all deterministic states cleanly."""
    result = runner.run_full_pipeline("Distributed zero-trust avionics firmware protocol.")
    assert result["status"] == "SUCCESS"
    assert "total_elapsed_sec" in result
    assert result["zdr_metrics"]["residual_mb"] == "0.000000"

    transitions = [t["to"] for t in result["transitions"]]
    assert PipelineState.INGESTION.value in transitions
    assert PipelineState.SYNTHESIS.value in transitions
    assert PipelineState.DUAL_TRACK.value in transitions
    assert PipelineState.VERIFIED.value in transitions
    assert PipelineState.ZDR_PURGED.value in transitions


def test_zdr_2_pass_sanitization(engine):
    """Verifies 2-Pass bitwise wipe ensures 0.000000 MB memory residue."""
    zdr_res = engine.execute_zdr_sanitization()
    assert zdr_res["passes_executed"] == 2
    assert zdr_res["pass_1_pattern"] == "0xAA"
    assert zdr_res["pass_2_pattern"] == "0x00"
    assert zdr_res["residual_bytes"] == 0
    assert zdr_res["residual_mb"] == "0.000000"
    assert zdr_res["status"] == "SANITIZED"


if __name__ == "__main__":
    pytest.main(["-v", __file__])
