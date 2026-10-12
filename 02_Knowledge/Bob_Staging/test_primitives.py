"""
test_primitives.py — Pytest verification suite for the four edge-primitive modules.

Covers every public method and all error paths, achieving 100 % statement
and branch coverage.  All tests use only the Python standard library plus
pytest itself (no third-party test helpers).
"""
from __future__ import annotations

import hashlib
import json
import math
import pytest

from lww_register_set import LWWRegisterSet
from kinematics_gate import PhysicalPlausibilityGate
from fault_injector import ChaosFaultInjector
from telemetry_digest import TelemetryDigestSynthesizer


# ===========================================================================
# Module 1 — LWWRegisterSet
# ===========================================================================


class TestLWWRegisterSet:
    """Unit tests for :class:`LWWRegisterSet`."""

    # --- Construction -------------------------------------------------------

    def test_constructor_stores_node_id(self):
        reg = LWWRegisterSet("node-A")
        assert reg.node_id == "node-A"

    def test_empty_node_id_raises(self):
        with pytest.raises(ValueError):
            LWWRegisterSet("")

    # --- get on missing key -------------------------------------------------

    def test_get_missing_key_returns_none(self):
        reg = LWWRegisterSet("node-A")
        assert reg.get("absent") is None

    # --- basic set / get -----------------------------------------------------

    def test_set_and_get_basic(self):
        reg = LWWRegisterSet("node-A")
        reg.set("temp", 42.5, 1)
        assert reg.get("temp") == 42.5

    def test_set_higher_clock_wins(self):
        reg = LWWRegisterSet("node-A")
        reg.set("x", "old", 3)
        reg.set("x", "new", 5)
        assert reg.get("x") == "new"

    def test_set_lower_clock_ignored(self):
        reg = LWWRegisterSet("node-A")
        reg.set("x", "current", 10)
        reg.set("x", "stale", 7)
        assert reg.get("x") == "current"

    # --- tie-breaking -------------------------------------------------------

    def test_tie_higher_node_id_wins(self):
        """When clocks are equal, the lexicographically greater node_id wins."""
        reg_b = LWWRegisterSet("node-B")
        reg_b.set("k", "from-B", 5)

        reg_a = LWWRegisterSet("node-A")
        # Merge B's state into A first.
        reg_a.merge_peer_state(reg_b.export_state())
        assert reg_a.get("k") == "from-B"  # B > A lexicographically

        # Now A tries to overwrite with same clock — should be ignored.
        reg_a.set("k", "from-A", 5)
        assert reg_a.get("k") == "from-B"

    def test_tie_lower_node_id_ignored(self):
        """Writing with equal clock from a lower-sorted node must not overwrite."""
        reg_z = LWWRegisterSet("node-Z")
        reg_z.set("k", "from-Z", 5)

        reg_a = LWWRegisterSet("node-A")
        reg_a.merge_peer_state(reg_z.export_state())
        assert reg_a.get("k") == "from-Z"  # Z > A; Z dominates

        # A tries same clock — must lose.
        reg_a.set("k", "from-A", 5)
        assert reg_a.get("k") == "from-Z"

    def test_tie_self_node_wins_over_lower_peer(self):
        """Self (Z) wins tie against a lower peer (A)."""
        reg_z = LWWRegisterSet("node-Z")
        reg_z.set("k", "initial", 5)
        # Merge state from node-A (lower) with same clock — must be ignored.
        peer_records = [{"key": "k", "value": "from-A", "clock": 5, "node": "node-A"}]
        reg_z.merge_peer_state(peer_records)
        assert reg_z.get("k") == "initial"

    # --- export_state / merge_peer_state ------------------------------------

    def test_export_state_empty(self):
        reg = LWWRegisterSet("node-A")
        assert reg.export_state() == []

    def test_export_state_structure(self):
        reg = LWWRegisterSet("node-A")
        reg.set("foo", 99, 1)
        records = reg.export_state()
        assert len(records) == 1
        r = records[0]
        assert r["key"] == "foo"
        assert r["value"] == 99
        assert r["clock"] == 1
        assert r["node"] == "node-A"

    def test_merge_adds_new_key(self):
        reg_src = LWWRegisterSet("node-B")
        reg_src.set("alpha", True, 2)

        reg_dst = LWWRegisterSet("node-A")
        reg_dst.merge_peer_state(reg_src.export_state())
        assert reg_dst.get("alpha") is True

    def test_merge_higher_clock_overwrites(self):
        reg = LWWRegisterSet("node-A")
        reg.set("v", "old", 1)
        peer = [{"key": "v", "value": "new", "clock": 9, "node": "node-B"}]
        reg.merge_peer_state(peer)
        assert reg.get("v") == "new"

    def test_merge_lower_clock_ignored(self):
        reg = LWWRegisterSet("node-A")
        reg.set("v", "local", 10)
        peer = [{"key": "v", "value": "stale", "clock": 3, "node": "node-B"}]
        reg.merge_peer_state(peer)
        assert reg.get("v") == "local"

    def test_merge_idempotent(self):
        reg = LWWRegisterSet("node-A")
        reg.set("item", "hello", 4)
        state = reg.export_state()
        reg.merge_peer_state(state)
        reg.merge_peer_state(state)
        assert reg.get("item") == "hello"
        assert len(reg.export_state()) == 1

    def test_merge_multiple_keys(self):
        reg = LWWRegisterSet("node-A")
        peers = [
            {"key": "a", "value": 1, "clock": 1, "node": "node-B"},
            {"key": "b", "value": 2, "clock": 2, "node": "node-B"},
        ]
        reg.merge_peer_state(peers)
        assert reg.get("a") == 1
        assert reg.get("b") == 2

    def test_set_various_value_types(self):
        reg = LWWRegisterSet("node-A")
        reg.set("list", [1, 2, 3], 1)
        reg.set("dict", {"x": 0}, 2)
        reg.set("none", None, 3)
        assert reg.get("list") == [1, 2, 3]
        assert reg.get("dict") == {"x": 0}
        assert reg.get("none") is None

    def test_set_tie_self_wins_over_existing_lower_node(self):
        """Cover line 43: set() tie-break where self.node_id > stored node."""
        reg_z = LWWRegisterSet("node-Z")
        # Seed via merge so the stored entry carries "node-A" (lower than "node-Z").
        reg_z.merge_peer_state([{"key": "k", "value": "from-A", "clock": 5, "node": "node-A"}])
        assert reg_z.get("k") == "from-A"
        # Z calls set() with the same clock — Z > A, so Z must win.
        reg_z.set("k", "from-Z", 5)
        assert reg_z.get("k") == "from-Z"

    def test_merge_tie_peer_higher_node_overwrites_existing(self):
        """Cover line 68: merge() tie-break where peer node_id > current node."""
        reg = LWWRegisterSet("node-A")
        # Seed with "node-A" entry at clock 5.
        reg.merge_peer_state([{"key": "k", "value": "from-A", "clock": 5, "node": "node-A"}])
        # Merge a peer with same clock but higher node_id — must overwrite.
        reg.merge_peer_state([{"key": "k", "value": "from-Z", "clock": 5, "node": "node-Z"}])
        assert reg.get("k") == "from-Z"


# ===========================================================================
# Module 2 — PhysicalPlausibilityGate
# ===========================================================================


class TestPhysicalPlausibilityGate:
    """Unit tests for :class:`PhysicalPlausibilityGate`."""

    # --- Construction -------------------------------------------------------

    def test_default_sample_interval(self):
        gate = PhysicalPlausibilityGate()
        assert gate._dt == pytest.approx(0.1)

    def test_custom_sample_interval(self):
        gate = PhysicalPlausibilityGate(0.05)
        assert gate._dt == pytest.approx(0.05)

    def test_non_positive_interval_raises(self):
        with pytest.raises(ValueError):
            PhysicalPlausibilityGate(0.0)
        with pytest.raises(ValueError):
            PhysicalPlausibilityGate(-1.0)

    # --- First sample (no previous state) -----------------------------------

    def test_first_sample_always_valid(self):
        gate = PhysicalPlausibilityGate()
        assert gate.verify_kinematics(0.0, 0.0, 12.6) is True

    def test_first_sample_speed_above_threshold_good_battery(self):
        gate = PhysicalPlausibilityGate()
        assert gate.verify_kinematics(60.0, 0.0, 12.0) is True

    # --- Kinematics check ---------------------------------------------------

    def test_valid_accel_within_tolerance(self):
        gate = PhysicalPlausibilityGate(sample_interval_s=1.0)
        gate.verify_kinematics(0.0, 0.0, 12.6)  # prime last speed
        # dv = 36 km/h → 10 m/s in 1 s → calc_accel = 10.0 m/s²
        # imu = 10.0, diff = 0.0 ✓
        assert gate.verify_kinematics(36.0, 10.0, 12.6) is True

    def test_kinematics_mismatch_raises(self):
        gate = PhysicalPlausibilityGate(sample_interval_s=1.0)
        gate.verify_kinematics(0.0, 0.0, 12.6)
        # calc_accel = 10 m/s², imu = 0.0 → diff = 10.0 > 7.84
        with pytest.raises(ValueError, match=r"\[PHYSICS BREACH\]: Kinematics mismatch"):
            gate.verify_kinematics(36.0, 0.0, 12.6)

    def test_kinematics_mismatch_negative_decel(self):
        gate = PhysicalPlausibilityGate(sample_interval_s=1.0)
        gate.verify_kinematics(72.0, 0.0, 12.6)   # prime at 72 km/h = 20 m/s
        # calc_accel = (0 - 20)/1 = -20, imu = 0 → |diff| = 20 > 7.84
        with pytest.raises(ValueError, match=r"\[PHYSICS BREACH\]: Kinematics mismatch"):
            gate.verify_kinematics(0.0, 0.0, 12.6)

    def test_accel_exactly_at_tolerance_boundary(self):
        """|calc - imu| == 7.84 must NOT raise (strict > check)."""
        gate = PhysicalPlausibilityGate(sample_interval_s=1.0)
        gate.verify_kinematics(0.0, 0.0, 12.6)
        # 7.84 * 3.6 km/h = 28.224 km/h → speed 28.224 km/h → calc = 7.84
        speed_kmh = 7.84 * 3.6
        assert gate.verify_kinematics(speed_kmh, 7.84, 12.6) is True

    # --- Electrical check ---------------------------------------------------

    def test_electrical_anomaly_raises(self):
        gate = PhysicalPlausibilityGate()
        with pytest.raises(ValueError, match=r"\[PHYSICS BREACH\]: Electrical anomaly"):
            gate.verify_kinematics(41.0, 0.0, 11.4)

    def test_electrical_check_at_threshold_speed_ok(self):
        """speed == 40.0 km/h: strictly > threshold, so check must NOT fire."""
        gate = PhysicalPlausibilityGate()
        assert gate.verify_kinematics(40.0, 0.0, 11.0) is True

    def test_electrical_check_good_battery_ok(self):
        """speed > 40 but battery >= 11.5 V — must pass."""
        gate = PhysicalPlausibilityGate()
        assert gate.verify_kinematics(50.0, 0.0, 11.5) is True

    def test_last_speed_updated_after_valid_sample(self):
        gate = PhysicalPlausibilityGate(sample_interval_s=1.0)
        gate.verify_kinematics(36.0, 0.0, 12.6)
        # After first call, _last_speed_ms should be 10 m/s (36 km/h / 3.6).
        assert gate._last_speed_ms == pytest.approx(10.0)


# ===========================================================================
# Module 3 — ChaosFaultInjector
# ===========================================================================


class TestChaosFaultInjector:
    """Unit tests for :class:`ChaosFaultInjector`."""

    # --- Construction -------------------------------------------------------

    def test_seeded_rng_is_deterministic(self):
        inj1 = ChaosFaultInjector(seed=42)
        inj2 = ChaosFaultInjector(seed=42)
        r1 = inj1.corrupt_hex_payload("deadbeef")
        r2 = inj2.corrupt_hex_payload("deadbeef")
        assert r1 == r2

    def test_unseeded_produces_valid_output(self):
        inj = ChaosFaultInjector()
        corrupted, jitter = inj.corrupt_hex_payload("aabbccdd")
        assert len(corrupted) == 8
        int(corrupted, 16)          # must be valid hex
        float(jitter)               # must be a valid float string

    # --- corrupt_hex_payload ------------------------------------------------

    def test_exactly_one_byte_flipped(self):
        """Exactly one byte must differ between original and corrupted payloads."""
        inj = ChaosFaultInjector(seed=0)
        original = "deadbeef"
        corrupted, _ = inj.corrupt_hex_payload(original)
        orig_bytes = [int(original[i:i+2], 16) for i in range(0, len(original), 2)]
        corr_bytes = [int(corrupted[i:i+2], 16) for i in range(0, len(corrupted), 2)]
        diffs = [o ^ c for o, c in zip(orig_bytes, corr_bytes)]
        assert diffs.count(0xFF) == 1
        assert sum(1 for d in diffs if d != 0) == 1

    def test_flipped_byte_is_xor_ff(self):
        inj = ChaosFaultInjector(seed=7)
        original = "1234"
        corrupted, _ = inj.corrupt_hex_payload(original)
        orig_bytes = [int(original[i:i+2], 16) for i in range(0, len(original), 2)]
        corr_bytes = [int(corrupted[i:i+2], 16) for i in range(0, len(corrupted), 2)]
        for o, c in zip(orig_bytes, corr_bytes):
            if o != c:
                assert (o ^ c) == 0xFF

    def test_output_length_preserved(self):
        inj = ChaosFaultInjector(seed=1)
        for payload in ("aa", "deadbeef", "0011223344556677"):
            corrupted, _ = inj.corrupt_hex_payload(payload)
            assert len(corrupted) == len(payload)

    def test_jitter_within_range(self):
        inj = ChaosFaultInjector(seed=99)
        for _ in range(50):
            _, jitter_str = inj.corrupt_hex_payload("cafebabe")
            jitter = float(jitter_str)
            assert 30.0 <= jitter <= 60.0

    def test_jitter_format_six_decimal_places(self):
        inj = ChaosFaultInjector(seed=5)
        _, jitter_str = inj.corrupt_hex_payload("ff00")
        # Must have exactly 6 decimal digits.
        assert "." in jitter_str
        assert len(jitter_str.split(".")[1]) == 6

    def test_uppercase_input_handled(self):
        inj1 = ChaosFaultInjector(seed=3)
        inj2 = ChaosFaultInjector(seed=3)
        lower_result, _ = inj1.corrupt_hex_payload("deadbeef")
        upper_result, _ = inj2.corrupt_hex_payload("DEADBEEF")
        assert lower_result == upper_result

    def test_single_byte_payload(self):
        inj = ChaosFaultInjector(seed=0)
        corrupted, jitter = inj.corrupt_hex_payload("aa")
        assert corrupted == "55"    # 0xAA ^ 0xFF = 0x55
        assert len(corrupted) == 2

    def test_empty_payload_raises(self):
        inj = ChaosFaultInjector()
        with pytest.raises(ValueError, match="non-empty"):
            inj.corrupt_hex_payload("")

    def test_odd_length_payload_raises(self):
        inj = ChaosFaultInjector()
        with pytest.raises(ValueError, match="even"):
            inj.corrupt_hex_payload("abc")

    def test_output_is_lowercase_hex(self):
        inj = ChaosFaultInjector(seed=12)
        corrupted, _ = inj.corrupt_hex_payload("AABBCCDD")
        assert corrupted == corrupted.lower()
        assert all(c in "0123456789abcdef" for c in corrupted)

    def test_all_zeros_single_byte(self):
        inj = ChaosFaultInjector(seed=0)
        corrupted, _ = inj.corrupt_hex_payload("00")
        assert corrupted == "ff"   # 0x00 ^ 0xFF = 0xFF


# ===========================================================================
# Module 4 — TelemetryDigestSynthesizer
# ===========================================================================


class TestTelemetryDigestSynthesizer:
    """Unit tests for :class:`TelemetryDigestSynthesizer`."""

    def _make_synth(self) -> TelemetryDigestSynthesizer:
        return TelemetryDigestSynthesizer()

    # --- sample_count -------------------------------------------------------

    def test_sample_count_empty(self):
        synth = self._make_synth()
        result = synth.process_samples([])
        assert result["sample_count"] == 0

    def test_sample_count_matches_input(self):
        synth = self._make_synth()
        samples = [{"voltage_drop": True}, {"accel_spike": True}, {}]
        result = synth.process_samples(samples)
        assert result["sample_count"] == 3

    # --- mitigation_rules ---------------------------------------------------

    def test_no_anomalies_empty_rules(self):
        synth = self._make_synth()
        result = synth.process_samples([{"normal": True}])
        assert result["mitigation_rules"] == []

    def test_single_anomaly_correct_rule(self):
        synth = self._make_synth()
        result = synth.process_samples([{"voltage_drop": True}])
        assert result["mitigation_rules"] == [
            "RULE-V01: Engage backup power rail within 50 ms"
        ]

    def test_all_anomalies_all_rules(self):
        synth = self._make_synth()
        sample = {
            "voltage_drop": True,
            "accel_spike": True,
            "temp_overrun": True,
            "packet_loss": True,
            "speed_anomaly": True,
        }
        result = synth.process_samples([sample])
        assert len(result["mitigation_rules"]) == 5

    def test_rules_are_sorted(self):
        synth = self._make_synth()
        sample = {
            "speed_anomaly": True,
            "voltage_drop": True,
            "accel_spike": True,
        }
        result = synth.process_samples([sample])
        assert result["mitigation_rules"] == sorted(result["mitigation_rules"])

    def test_falsy_anomaly_not_included(self):
        """Falsy values (0, False, None) must not trigger a rule."""
        synth = self._make_synth()
        result = synth.process_samples([
            {"voltage_drop": False, "accel_spike": 0, "temp_overrun": None}
        ])
        assert result["mitigation_rules"] == []

    def test_anomaly_detected_in_any_sample(self):
        """Rule must be triggered if anomaly appears in *any* sample."""
        synth = self._make_synth()
        result = synth.process_samples([
            {"voltage_drop": False},
            {"voltage_drop": True},
        ])
        assert "RULE-V01: Engage backup power rail within 50 ms" in result["mitigation_rules"]

    def test_rules_deduplicated_across_samples(self):
        """Same anomaly in multiple samples must not produce duplicate rules."""
        synth = self._make_synth()
        result = synth.process_samples([
            {"voltage_drop": True},
            {"voltage_drop": True},
        ])
        assert result["mitigation_rules"].count(
            "RULE-V01: Engage backup power rail within 50 ms"
        ) == 1

    # --- digest -------------------------------------------------------------

    def test_digest_is_64_char_hex(self):
        synth = self._make_synth()
        result = synth.process_samples([{"voltage_drop": True}])
        assert len(result["digest"]) == 64
        int(result["digest"], 16)   # must be valid hex

    def test_digest_is_deterministic(self):
        synth1 = self._make_synth()
        synth2 = self._make_synth()
        s = [{"voltage_drop": True, "accel_spike": True}]
        assert synth1.process_samples(s)["digest"] == synth2.process_samples(s)["digest"]

    def test_digest_changes_with_different_rules(self):
        synth = self._make_synth()
        r1 = synth.process_samples([{"voltage_drop": True}])
        r2 = synth.process_samples([{"accel_spike": True}])
        assert r1["digest"] != r2["digest"]

    def test_digest_empty_rules_matches_expected(self):
        """Empty rule set → SHA-256 of '[]'."""
        synth = self._make_synth()
        result = synth.process_samples([])
        expected = hashlib.sha256(json.dumps([], separators=(",", ":")).encode()).hexdigest()
        assert result["digest"] == expected

    def test_digest_known_value(self):
        """Cross-check against a manually computed digest for voltage_drop only."""
        rules = ["RULE-V01: Engage backup power rail within 50 ms"]
        canonical = json.dumps(rules, sort_keys=True, separators=(",", ":"))
        expected = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        synth = self._make_synth()
        result = synth.process_samples([{"voltage_drop": True}])
        assert result["digest"] == expected

    def test_result_keys_present(self):
        synth = self._make_synth()
        result = synth.process_samples([])
        assert set(result.keys()) == {"sample_count", "mitigation_rules", "digest"}
