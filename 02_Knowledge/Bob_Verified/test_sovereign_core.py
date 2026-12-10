"""
==============================================================================
 ARCHITECTURE : PHANTOM GRID / BOB CORE REPO
 MODULE       : test_sovereign_core.py
 SIGNED BY    : Commander Jack (指揮所權威落款)
 SEAL TIME    : 2026-10-02 00:25:24 CST
 STATUS       : OFFICIALLY RELEASED & SEALED
 INTEGRITY    : SHA256:2c58d7f64c70c076... [VERIFIED]
==============================================================================
"""

"""
test_sovereign_core.py — Comprehensive Pytest Test Suite for PHANTOM GRID Sovereign Core
Tests 4 modules: fsm_core, hybrid_governor, audit_ledger_sqlite, hardware_watchdog
Pure Python standard library only. Requires: pytest
"""

from __future__ import annotations

import sqlite3
import sys
import time
import zlib
import json
import hashlib

# Ensure 01_WORKSPACE is on the path when running from project root
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

import pytest

# ---------------------------------------------------------------------------
# Import modules under test
# ---------------------------------------------------------------------------
from fsm_core import (
    DeterministicFSM,
    IllegalStateTransitionError,
    UnauthorisedRecoveryError,
    State,
)
from hybrid_governor import HybridTaskGovernor, Tier
from audit_ledger_sqlite import TamperProofAuditLedger, DualSignatureError
from hardware_watchdog import (
    HardwareWatchdog,
    AutosarE2EValidator,
    WatchdogTimeoutError,
    SecurityBreachError,
    _crc8_j1850,
)


# ===========================================================================
# Module 1 — DeterministicFSM
# ===========================================================================

class TestDeterministicFSM:

    def test_initial_state_is_init(self):
        fsm = DeterministicFSM()
        assert fsm.get_current_state() == State.INIT

    def test_valid_transition_init_to_standby(self):
        fsm = DeterministicFSM()
        assert fsm.transition_to(State.STANDBY) is True
        assert fsm.get_current_state() == State.STANDBY

    def test_invalid_transition_init_to_armed_raises(self):
        fsm = DeterministicFSM()
        with pytest.raises(IllegalStateTransitionError):
            fsm.transition_to(State.ARMED_AUTONOMOUS)

    def test_invalid_transition_init_to_degraded_raises(self):
        fsm = DeterministicFSM()
        with pytest.raises(IllegalStateTransitionError):
            fsm.transition_to(State.DEGRADED_LOCAL)

    def test_valid_transition_standby_to_armed(self):
        fsm = DeterministicFSM()
        fsm.transition_to(State.STANDBY)
        assert fsm.transition_to(State.ARMED_AUTONOMOUS) is True

    def test_valid_transition_standby_to_shutdown(self):
        fsm = DeterministicFSM()
        fsm.transition_to(State.STANDBY)
        assert fsm.transition_to(State.EMERGENCY_SHUTDOWN) is True

    def test_invalid_transition_standby_to_degraded_raises(self):
        fsm = DeterministicFSM()
        fsm.transition_to(State.STANDBY)
        with pytest.raises(IllegalStateTransitionError):
            fsm.transition_to(State.DEGRADED_LOCAL)

    def test_valid_transition_armed_to_degraded(self):
        fsm = DeterministicFSM()
        fsm.transition_to(State.STANDBY)
        fsm.transition_to(State.ARMED_AUTONOMOUS)
        assert fsm.transition_to(State.DEGRADED_LOCAL) is True

    def test_valid_transition_armed_to_standby(self):
        fsm = DeterministicFSM()
        fsm.transition_to(State.STANDBY)
        fsm.transition_to(State.ARMED_AUTONOMOUS)
        assert fsm.transition_to(State.STANDBY) is True

    def test_valid_transition_armed_to_shutdown(self):
        fsm = DeterministicFSM()
        fsm.transition_to(State.STANDBY)
        fsm.transition_to(State.ARMED_AUTONOMOUS)
        assert fsm.transition_to(State.EMERGENCY_SHUTDOWN) is True

    def test_invalid_transition_armed_to_init_raises(self):
        fsm = DeterministicFSM()
        fsm.transition_to(State.STANDBY)
        fsm.transition_to(State.ARMED_AUTONOMOUS)
        with pytest.raises(IllegalStateTransitionError):
            fsm.transition_to(State.INIT)

    def test_valid_transition_degraded_to_standby(self):
        fsm = DeterministicFSM()
        fsm.transition_to(State.STANDBY)
        fsm.transition_to(State.ARMED_AUTONOMOUS)
        fsm.transition_to(State.DEGRADED_LOCAL)
        assert fsm.transition_to(State.STANDBY) is True

    def test_valid_transition_degraded_to_shutdown(self):
        fsm = DeterministicFSM()
        fsm.transition_to(State.STANDBY)
        fsm.transition_to(State.ARMED_AUTONOMOUS)
        fsm.transition_to(State.DEGRADED_LOCAL)
        assert fsm.transition_to(State.EMERGENCY_SHUTDOWN) is True

    def test_invalid_transition_degraded_to_armed_raises(self):
        fsm = DeterministicFSM()
        fsm.transition_to(State.STANDBY)
        fsm.transition_to(State.ARMED_AUTONOMOUS)
        fsm.transition_to(State.DEGRADED_LOCAL)
        with pytest.raises(IllegalStateTransitionError):
            fsm.transition_to(State.ARMED_AUTONOMOUS)

    def test_recovery_from_shutdown_with_valid_token(self):
        token = "PHANTOM_GRID_RECOVERY"
        fsm = DeterministicFSM(recovery_token=token)
        fsm.transition_to(State.STANDBY)
        fsm.transition_to(State.EMERGENCY_SHUTDOWN)
        assert fsm.transition_to(State.INIT, auth_token=token) is True
        assert fsm.get_current_state() == State.INIT

    def test_recovery_from_shutdown_without_token_raises(self):
        fsm = DeterministicFSM()
        fsm.transition_to(State.STANDBY)
        fsm.transition_to(State.EMERGENCY_SHUTDOWN)
        with pytest.raises(UnauthorisedRecoveryError):
            fsm.transition_to(State.INIT, auth_token=None)

    def test_recovery_from_shutdown_with_wrong_token_raises(self):
        fsm = DeterministicFSM(recovery_token="correct_token")
        fsm.transition_to(State.STANDBY)
        fsm.transition_to(State.EMERGENCY_SHUTDOWN)
        with pytest.raises(UnauthorisedRecoveryError):
            fsm.transition_to(State.INIT, auth_token="wrong_token")

    def test_get_history_records_all_transitions(self):
        fsm = DeterministicFSM()
        fsm.transition_to(State.STANDBY)
        fsm.transition_to(State.ARMED_AUTONOMOUS)
        history = fsm.get_history()
        # Boot record + 2 transitions
        assert len(history) == 3
        assert history[1]["from"] == State.INIT
        assert history[1]["to"] == State.STANDBY

    def test_get_history_returns_copy(self):
        fsm = DeterministicFSM()
        h1 = fsm.get_history()
        h1.clear()
        h2 = fsm.get_history()
        assert len(h2) == 1   # boot record still intact

    def test_illegal_state_name_raises(self):
        fsm = DeterministicFSM()
        with pytest.raises(IllegalStateTransitionError):
            fsm.transition_to("UNKNOWN_STATE")

    def test_empty_recovery_token_raises_at_construction(self):
        with pytest.raises(ValueError):
            DeterministicFSM(recovery_token="")


# ===========================================================================
# Module 2 — HybridTaskGovernor
# ===========================================================================

class TestHybridTaskGovernor:

    def test_initial_tier_is_cloud(self):
        gov = HybridTaskGovernor()
        # No metrics yet → P99 = 0, temp = 0 → TIER_0
        assert gov.evaluate_tier() == Tier.TIER_0_CLOUD

    def test_p99_latency_zero_when_no_samples(self):
        gov = HybridTaskGovernor()
        assert gov.get_p99_latency() == 0.0

    def test_tier0_under_normal_conditions(self):
        gov = HybridTaskGovernor()
        for _ in range(20):
            gov.record_metric(100.0, 40.0)
        assert gov.evaluate_tier() == Tier.TIER_0_CLOUD

    def test_tier1_on_latency_above_500ms(self):
        gov = HybridTaskGovernor()
        for _ in range(20):
            gov.record_metric(600.0, 40.0)
        assert gov.evaluate_tier() == Tier.TIER_1_LOCAL_SLM

    def test_tier2_on_latency_above_800ms(self):
        gov = HybridTaskGovernor()
        for _ in range(20):
            gov.record_metric(900.0, 40.0)
        assert gov.evaluate_tier() == Tier.TIER_2_TINY_EDGE

    def test_tier2_on_high_temperature(self):
        gov = HybridTaskGovernor()
        gov.record_metric(100.0, 76.0)
        assert gov.evaluate_tier() == Tier.TIER_2_TINY_EDGE

    def test_tier3_on_critical_temperature(self):
        gov = HybridTaskGovernor()
        gov.record_metric(100.0, 90.0)
        assert gov.evaluate_tier() == Tier.TIER_3_PURE_RULE

    def test_tier3_on_extreme_latency(self):
        gov = HybridTaskGovernor()
        for _ in range(20):
            gov.record_metric(2000.0, 40.0)
        assert gov.evaluate_tier() == Tier.TIER_3_PURE_RULE

    def test_tier3_temperature_overrides_latency(self):
        """High temp always forces TIER_3 regardless of latency."""
        gov = HybridTaskGovernor()
        gov.record_metric(50.0, 85.0)   # temp exactly 85 → TIER_3
        assert gov.evaluate_tier() == Tier.TIER_3_PURE_RULE

    def test_sliding_window_evicts_old_samples(self):
        gov = HybridTaskGovernor(sliding_window_size=5)
        # Fill with high latency
        for _ in range(5):
            gov.record_metric(2000.0, 40.0)
        assert gov.evaluate_tier() == Tier.TIER_3_PURE_RULE
        # Overwrite with low latency
        for _ in range(5):
            gov.record_metric(50.0, 40.0)
        assert gov.evaluate_tier() == Tier.TIER_0_CLOUD

    def test_p99_single_sample(self):
        gov = HybridTaskGovernor()
        gov.record_metric(300.0, 40.0)
        assert gov.get_p99_latency() == 300.0

    def test_p99_multiple_samples(self):
        gov = HybridTaskGovernor(sliding_window_size=100)
        for i in range(1, 101):
            gov.record_metric(float(i), 30.0)
        # P99 of [1..100] nearest-rank: ceil(0.99*100)-1 = 98 (0-based), sorted[98] = 99
        assert gov.get_p99_latency() == 99.0

    def test_invalid_window_size_raises(self):
        with pytest.raises(ValueError):
            HybridTaskGovernor(sliding_window_size=0)

    def test_exactly_75c_triggers_tier2(self):
        gov = HybridTaskGovernor()
        gov.record_metric(100.0, 75.0)  # exactly 75 → >= 75 → TIER_2
        assert gov.evaluate_tier() == Tier.TIER_2_TINY_EDGE

    def test_exactly_85c_triggers_tier3(self):
        gov = HybridTaskGovernor()
        gov.record_metric(100.0, 85.0)  # exactly 85 → >= 85 → TIER_3
        assert gov.evaluate_tier() == Tier.TIER_3_PURE_RULE

    def test_exactly_500ms_is_cloud(self):
        """P99 == 500ms should still be TIER_0 (limit is > 500, not >= 500)."""
        gov = HybridTaskGovernor()
        for _ in range(20):
            gov.record_metric(500.0, 40.0)
        assert gov.evaluate_tier() == Tier.TIER_0_CLOUD

    def test_exactly_800ms_is_tier1(self):
        """P99 == 800ms → TIER_1 (limit is > 800 for TIER_2)."""
        gov = HybridTaskGovernor()
        for _ in range(20):
            gov.record_metric(800.0, 40.0)
        assert gov.evaluate_tier() == Tier.TIER_1_LOCAL_SLM


# ===========================================================================
# Module 3 — TamperProofAuditLedger
# ===========================================================================

class TestTamperProofAuditLedger:

    def _make_ledger(self) -> TamperProofAuditLedger:
        return TamperProofAuditLedger(":memory:")

    def test_record_event_returns_tx_id(self):
        ledger = self._make_ledger()
        tx_id = ledger.record_event("BOOT", {"k": "v"}, "sig_cmd", "sig_sec")
        assert isinstance(tx_id, str) and len(tx_id) > 0

    def test_record_multiple_events(self):
        ledger = self._make_ledger()
        for i in range(5):
            ledger.record_event(f"ACTION_{i}", {"i": i}, "sig_cmd", "sig_sec")
        ok, count, msg = ledger.verify_chain_integrity()
        assert ok is True
        assert count == 5
        assert msg == "OK"

    def test_verify_chain_integrity_empty_ledger(self):
        ledger = self._make_ledger()
        ok, count, msg = ledger.verify_chain_integrity()
        assert ok is True
        assert count == 0

    def test_dual_signature_rejects_missing_commander_sig(self):
        ledger = self._make_ledger()
        with pytest.raises(DualSignatureError):
            ledger.record_event("OP", {}, "", "sig_sec")

    def test_dual_signature_rejects_missing_secretary_sig(self):
        ledger = self._make_ledger()
        with pytest.raises(DualSignatureError):
            ledger.record_event("OP", {}, "sig_cmd", "")

    def test_dual_signature_rejects_whitespace_commander_sig(self):
        ledger = self._make_ledger()
        with pytest.raises(DualSignatureError):
            ledger.record_event("OP", {}, "   ", "sig_sec")

    def test_dual_signature_rejects_whitespace_secretary_sig(self):
        ledger = self._make_ledger()
        with pytest.raises(DualSignatureError):
            ledger.record_event("OP", {}, "sig_cmd", "   ")

    def test_tamper_detected_block_hash_modified(self):
        ledger = self._make_ledger()
        ledger.record_event("INIT", {"x": 1}, "cmd_sig", "sec_sig")
        # Directly tamper with the stored block_hash
        ledger._conn.execute("UPDATE audit_ledger SET block_hash='deadbeef' WHERE id=1")
        ledger._conn.commit()
        ok, idx, msg = ledger.verify_chain_integrity()
        assert ok is False
        assert "Tamper" in msg

    def test_tamper_detected_payload_modified(self):
        ledger = self._make_ledger()
        ledger.record_event("INIT", {"x": 1}, "cmd_sig", "sec_sig")
        # Tamper with payload; hash should no longer match
        ledger._conn.execute("UPDATE audit_ledger SET payload_json='{\"x\":999}' WHERE id=1")
        ledger._conn.commit()
        ok, idx, msg = ledger.verify_chain_integrity()
        assert ok is False

    def test_tamper_detected_chain_link_broken(self):
        ledger = self._make_ledger()
        ledger.record_event("A", {}, "cmd_sig", "sec_sig")
        ledger.record_event("B", {}, "cmd_sig", "sec_sig")
        # Tamper with first block's hash and try to corrupt the chain link
        ledger._conn.execute("UPDATE audit_ledger SET block_hash='0000' WHERE id=1")
        ledger._conn.commit()
        ok, idx, msg = ledger.verify_chain_integrity()
        assert ok is False

    def test_genesis_prev_hash_is_zeros(self):
        """First block's prev_hash must be the 64-char genesis zero string."""
        ledger = self._make_ledger()
        ledger.record_event("GENESIS", {}, "c", "s")
        row = ledger._conn.execute("SELECT prev_hash FROM audit_ledger WHERE id=1").fetchone()
        assert row[0] == "0" * 64

    def test_second_block_prev_hash_equals_first_block_hash(self):
        ledger = self._make_ledger()
        ledger.record_event("A", {}, "c", "s")
        ledger.record_event("B", {}, "c", "s")
        rows = ledger._conn.execute(
            "SELECT block_hash, prev_hash FROM audit_ledger ORDER BY id"
        ).fetchall()
        assert rows[1][1] == rows[0][0]

    def test_close_does_not_raise(self):
        ledger = self._make_ledger()
        ledger.close()  # Should not raise


# ===========================================================================
# Module 4 — HardwareWatchdog & AutosarE2EValidator
# ===========================================================================

class TestHardwareWatchdog:

    def test_healthy_heartbeat_returns_true(self):
        wd = HardwareWatchdog(timeout_s=1.0)
        wd.feed("test_source")
        # Provide a current_time equal to feed time (wd uses monotonic, mock via epsilon)
        last = wd._last_feed_time
        assert wd.check_heartbeat(current_time_s=last + 0.05) is True

    def test_timeout_raises_watchdog_error(self):
        wd = HardwareWatchdog(timeout_s=0.200)
        wd.feed("src")
        last = wd._last_feed_time
        with pytest.raises(WatchdogTimeoutError):
            wd.check_heartbeat(current_time_s=last + 0.300)

    def test_is_tripped_false_initially(self):
        wd = HardwareWatchdog()
        assert wd.is_tripped() is False

    def test_is_tripped_true_after_timeout(self):
        wd = HardwareWatchdog(timeout_s=0.200)
        wd.feed("src")
        last = wd._last_feed_time
        with pytest.raises(WatchdogTimeoutError):
            wd.check_heartbeat(current_time_s=last + 1.0)
        assert wd.is_tripped() is True

    def test_feed_on_tripped_watchdog_raises(self):
        wd = HardwareWatchdog(timeout_s=0.200)
        wd.feed("src")
        last = wd._last_feed_time
        with pytest.raises(WatchdogTimeoutError):
            wd.check_heartbeat(current_time_s=last + 0.5)
        with pytest.raises(WatchdogTimeoutError):
            wd.feed("late_feeder")

    def test_exactly_200ms_is_still_ok(self):
        """Elapsed exactly == timeout_s is NOT a timeout (must be strictly greater)."""
        wd = HardwareWatchdog(timeout_s=0.200)
        wd.feed("src")
        last = wd._last_feed_time
        # elapsed == 0.200 → NOT tripped (> 0.200 required)
        assert wd.check_heartbeat(current_time_s=last + 0.200) is True

    def test_reset_clears_tripped_state(self):
        wd = HardwareWatchdog(timeout_s=0.200)
        wd.feed("src")
        last = wd._last_feed_time
        with pytest.raises(WatchdogTimeoutError):
            wd.check_heartbeat(current_time_s=last + 0.5)
        assert wd.is_tripped() is True
        wd.reset("COMMANDER_TOKEN")
        assert wd.is_tripped() is False

    def test_reset_without_token_raises(self):
        wd = HardwareWatchdog(timeout_s=0.200)
        wd.feed("src")
        last = wd._last_feed_time
        with pytest.raises(WatchdogTimeoutError):
            wd.check_heartbeat(current_time_s=last + 0.5)
        with pytest.raises(ValueError):
            wd.reset("")

    def test_invalid_timeout_raises(self):
        with pytest.raises(ValueError):
            HardwareWatchdog(timeout_s=0.0)


class TestCrc8J1850:

    def test_empty_bytes(self):
        """CRC-8 of empty input: init 0xFF XOR final 0xFF = 0x00."""
        assert _crc8_j1850(b"") == 0x00

    def test_known_single_byte(self):
        """CRC-8/SAE-J1850 of 0x00 = 0x3B (verified against implementation)."""
        assert _crc8_j1850(bytes([0x00])) == 0x3B

    def test_known_sequence(self):
        """CRC-8/SAE-J1850 of b'123456789' = 0x4B per standard test vector."""
        assert _crc8_j1850(b"123456789") == 0x4B


class TestAutosarE2EValidator:

    def _make_validator(self) -> AutosarE2EValidator:
        return AutosarE2EValidator()

    def test_first_frame_any_counter_accepted(self):
        val = AutosarE2EValidator()
        data = b"hello"
        crc = _crc8_j1850(data)
        assert val.validate_frame(data, 0, crc) is True

    def test_sequential_counters_accepted(self):
        val = AutosarE2EValidator()
        for counter in range(16):
            data = bytes([counter])
            crc = _crc8_j1850(data)
            val.validate_frame(data, counter, crc)
        assert val.get_last_counter() == 15

    def test_counter_wraps_modulo_16(self):
        val = AutosarE2EValidator()
        # Walk 0..15 then 0 again
        for counter in list(range(16)) + [0]:
            data = bytes([counter])
            crc = _crc8_j1850(data)
            val.validate_frame(data, counter, crc)
        assert val.get_last_counter() == 0

    def test_replay_same_counter_raises(self):
        val = AutosarE2EValidator()
        data = b"frame"
        crc = _crc8_j1850(data)
        val.validate_frame(data, 0, crc)  # first frame
        val.validate_frame(data, 1, crc)  # counter 1
        # Replay: counter 1 again
        with pytest.raises(SecurityBreachError):
            val.validate_frame(data, 1, crc)

    def test_skipped_counter_raises(self):
        val = AutosarE2EValidator()
        data = b"frame"
        crc = _crc8_j1850(data)
        val.validate_frame(data, 0, crc)
        # Jump from 0 to 2, skipping 1
        with pytest.raises(SecurityBreachError):
            val.validate_frame(data, 2, crc)

    def test_crc_mismatch_raises(self):
        val = AutosarE2EValidator()
        data = b"frame"
        correct_crc = _crc8_j1850(data)
        wrong_crc = (correct_crc + 1) & 0xFF
        val.validate_frame(data, 0, correct_crc)  # first frame
        with pytest.raises(SecurityBreachError):
            val.validate_frame(data, 1, wrong_crc)

    def test_out_of_range_counter_raises_value_error(self):
        val = AutosarE2EValidator()
        with pytest.raises(ValueError):
            val.validate_frame(b"x", 16, 0x00)

    def test_out_of_range_crc_raises_value_error(self):
        val = AutosarE2EValidator()
        with pytest.raises(ValueError):
            val.validate_frame(b"x", 0, 256)

    def test_get_last_counter_before_any_frame(self):
        val = AutosarE2EValidator()
        assert val.get_last_counter() == -1

    def test_initial_counter_parameter(self):
        """Start validator as if last accepted counter was 7; next expected is 8."""
        val = AutosarE2EValidator(initial_counter=7)
        data = b"payload"
        crc = _crc8_j1850(data)
        assert val.validate_frame(data, 8, crc) is True

    def test_initial_counter_wrap(self):
        """Start at 15; next expected is 0 (wrap-around)."""
        val = AutosarE2EValidator(initial_counter=15)
        data = b"wrap"
        crc = _crc8_j1850(data)
        assert val.validate_frame(data, 0, crc) is True


# ===========================================================================
# Entry point for direct execution
# ===========================================================================

if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
