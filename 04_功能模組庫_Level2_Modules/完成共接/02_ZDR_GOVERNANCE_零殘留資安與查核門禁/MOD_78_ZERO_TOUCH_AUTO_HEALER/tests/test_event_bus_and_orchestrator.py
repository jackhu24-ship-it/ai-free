# -*- coding: utf-8 -*-
"""
Tests for SQLite EventBus, Pre-ZDR Distiller & Autonomous ER Orchestrator Daemon.
Verifies the complete elimination of human-relay bottlenecks.
"""

import sys
import os
import tempfile

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.state_event_bus import StateEventBus
from src.er_orchestrator_daemon import ErOrchestratorDaemon


def test_sqlite_event_bus_and_pre_zdr():
    with tempfile.NamedTemporaryFile(suffix=".sqlite", delete=False) as tf:
        temp_db = tf.name

    try:
        bus = StateEventBus(db_path=temp_db)
        
        # 1. Test event publishing
        ev_id = bus.publish_event("EVENT_INCIDENT_INGESTED", "INC-TEST-001", {"data": 123})
        assert ev_id > 0
        
        # 2. Test event retrieval
        pending = bus.get_pending_events()
        assert len(pending) == 1
        assert pending[0]["event_type"] == "EVENT_INCIDENT_INGESTED"
        assert pending[0]["incident_id"] == "INC-TEST-001"

        # 3. Test Pre-ZDR receipt recording
        rcpt_id = bus.record_pre_zdr_receipt("INC-TEST-001", "TRIAGE", {"test": "ok"})
        assert rcpt_id.startswith("RCPT-")

        # 4. Test 3-Pass ZDR memory zeroize
        buf = bytearray(b"SENSITIVE_TEMP_MEMORY_12345678")
        residual = bus.wipe_memory_zdr(buf)
        assert residual == 0.00
        for byte in buf:
            assert byte == 0x00

        # 5. Mark processed
        bus.mark_event_processed(ev_id)
        assert len(bus.get_pending_events()) == 0

    finally:
        try:
            if os.path.exists(temp_db):
                os.remove(temp_db)
        except Exception:
            pass


def test_er_orchestrator_full_auto_cycle_zero_human():
    with tempfile.NamedTemporaryFile(suffix=".sqlite", delete=False) as tf:
        temp_db = tf.name

    try:
        daemon = ErOrchestratorDaemon(db_path=temp_db)
        
        raw_packet = {
            "incident_id": "INC-AUTORUN-8888",
            "voice_transcript": "Patient: Margaret, MRN-998877. Refill pills counter incremented.",
            "trigger_source": "SHAKE_GESTURE"
        }

        # Run full automatic cascade
        cycle_result = daemon.run_full_auto_cycle(raw_packet)
        
        assert cycle_result["incident_id"] == "INC-AUTORUN-8888"
        assert cycle_result["total_steps"] >= 5
        
        final_state = cycle_result["final_state"]
        assert final_state is not None
        assert final_state["current_stage"] == "EVENT_USER_CLOSURE_VERIFIED"
        assert final_state["is_closed"] is True
        assert final_state["zdr_residual_mb"] == 0.00

    finally:
        try:
            if os.path.exists(temp_db):
                os.remove(temp_db)
        except Exception:
            pass
