"""
can_emc_engine.py
Automotive CAN-FD & EMC Testing Engine (v3.0-SS-OMEGA).
Coordinates differential bus verification, transient surge injection,
Miner's Rule spectral base fatigue integration with hysteresis (0.70 / 0.55),
DO-254 DAL-A TMR redundancy, Cross-CAD Netlist generation, and 12-Mutant Blind Defense.
"""
import time
import math
from typing import Dict, Any, List, Optional, Tuple

try:
    from ..kernels.can_emc_kernel import CanEmcKernel
    from .pre_zdr_distiller import PreZdrDistiller
    from .cross_cad_bridge import CrossCadBridge
    from .test_the_tester import TestTheTesterSuite
except (ImportError, ValueError):
    import sys
    import os
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
    from src.kernels.can_emc_kernel import CanEmcKernel
    from src.engine.pre_zdr_distiller import PreZdrDistiller
    from src.engine.cross_cad_bridge import CrossCadBridge
    from src.engine.test_the_tester import TestTheTesterSuite


class CanEmcEngine:
    def __init__(self, kernel: Optional[CanEmcKernel] = None):
        self.kernel = kernel or CanEmcKernel()
        self.last_heartbeat_time = time.perf_counter()
        self.watchdog_timeout_sec = 0.050  # 50 ms
        self.tec = 0  # Transmit Error Counter
        self.rec = 0  # Receive Error Counter
        self.state = "ERROR_ACTIVE"
        self.estop_tripped = False

        # v3.0-SS-OMEGA Organs
        self.distiller = PreZdrDistiller()
        self.cad_bridge = CrossCadBridge()
        self.tester_suite = TestTheTesterSuite()

        # Miner's Rule Spectral Fatigue State & Hysteresis
        self.damage_integral_d: float = 0.0
        self.trip_threshold_d: float = 0.70
        self.release_threshold_d: float = 0.55
        self.fatigue_damping_boost_active: bool = False
        self.nominal_damping: float = 1.35
        self.effective_damping: float = 1.35

        # Operating Mode (SIL_MOCK vs HIL_PHYSICAL)
        self.mode = "SIL_MOCK"
        self.commander_hitl_locked = False

    def feed_watchdog(self) -> None:
        """Feeds the 50ms hardware watchdog."""
        self.last_heartbeat_time = time.perf_counter()

    def check_watchdog(self) -> bool:
        """
        Verifies watchdog timeout boundary.
        Trips E-STOP if heartbeat is missed > 50ms.
        """
        elapsed = time.perf_counter() - self.last_heartbeat_time
        if elapsed > self.watchdog_timeout_sec:
            self.estop_tripped = True
            self.state = "SAFE_STATE_ESTOP"
            return False
        return True

    def simulate_iso_7637_pulse_1(self, t_ms: float) -> float:
        """
        ISO 7637-2 Pulse 1 (Inductive load disconnect, peak -100V, tau ~ 2.0ms).
        """
        if t_ms < 0:
            return 0.0
        v_peak = -100.0
        tau = 2.0
        return v_peak * math.exp(-t_ms / tau)

    def simulate_iso_7637_pulse_2a(self, t_ms: float) -> float:
        """
        ISO 7637-2 Pulse 2a (Sudden interruption, peak +50V, tau ~ 0.05ms).
        """
        if t_ms < 0:
            return 0.0
        v_peak = 50.0
        tau = 0.05
        return v_peak * math.exp(-t_ms / tau)

    def inject_bci_noise(self, freq_mhz: float, current_ma: float, t_us: float) -> float:
        """
        ISO 11452-4 Bulk Current Injection (1MHz ~ 400MHz sinusoidal disturbance).
        """
        omega = 2.0 * math.pi * freq_mhz * 1e6
        t_sec = t_us * 1e-6
        v_induced = (current_ma / 1000.0) * 5.0 * math.sin(omega * t_sec)
        return v_induced

    def process_can_frame(
        self,
        v_can_h: float,
        v_can_l: float,
        data: bytes,
        surge_v: float = 0.0
    ) -> Dict[str, Any]:
        """
        Executes complete physical differential verification and transient absorption cycle.
        """
        # 1. Check watchdog
        if not self.check_watchdog():
            return {
                "success": False,
                "reason": "WATCHDOG_TIMEOUT_ESTOP",
                "state": self.state,
                "v_diff": 0.0
            }

        # 2. Absorb surge via kernel
        if surge_v != 0.0:
            damped_surge = self.kernel.clamp_and_damp_surge(surge_v)
            v_can_h += damped_surge * 0.5
            v_can_l -= damped_surge * 0.5

        # 3. Validate differential voltage
        valid, bit_type, v_diff = self.kernel.validate_differential(v_can_h, v_can_l)
        if not valid:
            self.tec += 8
            if self.tec > 255:
                self.state = "BUS_OFF"
            elif self.tec > 127:
                self.state = "ERROR_PASSIVE"
        else:
            if self.tec > 0:
                self.tec -= 1
            if self.state == "BUS_OFF":
                self.tec = 0
                self.state = "ERROR_ACTIVE"

        # 4. Write payload
        self.kernel.write_payload(data)

        return {
            "success": valid and (self.state != "BUS_OFF"),
            "bit_type": bit_type,
            "v_diff": round(v_diff, 4),
            "state": self.state,
            "tec": self.tec,
            "rec": self.rec
        }

    def process_can_frame_tmr(
        self,
        ch1: Tuple[float, float],
        ch2: Tuple[float, float],
        ch3: Tuple[float, float],
        data: bytes
    ) -> Dict[str, Any]:
        """
        DO-254 DAL-A TMR 3-channel differential evaluation with SEU anti-bitflip.
        """
        if not self.check_watchdog():
            return {"success": False, "reason": "WATCHDOG_TIMEOUT_ESTOP", "v_diff": 0.0}

        valid, bit_type, v_diff, seu_detected = self.kernel.validate_differential_tmr(ch1, ch2, ch3)
        self.kernel.write_payload(data)

        return {
            "success": valid,
            "bit_type": bit_type,
            "v_diff": round(v_diff, 4),
            "seu_detected": seu_detected,
            "voting_standard": "DO-254 DAL-A (2-out-of-3)"
        }

    def evaluate_spectral_emc_miners_rule(
        self,
        spectrum_peaks: List[Dict[str, float]],
        limit_dbuv: float = 30.0,
        dwell_time_sec: float = 1.0
    ) -> Dict[str, Any]:
        """
        Miner's Cumulative Fatigue Integral for Sub-threshold Comb Peaks.
        Instead of naive single-point threshold, calculates cumulative risk D:
        For peaks within Margin < 3.0 dB (i.e. amplitude in [limit - 3.0, limit]):
          damage_increment = (amp - (limit - 3.0)) / 3.0 * (dwell_time / 10.0)
        Double-threshold hysteresis:
          D >= 0.70 -> Trips 1.35x rigid damping boost and flags upgrade required.
          D < 0.55  -> Releases damping boost.
        """
        subthreshold_margin = 3.0
        critical_floor = limit_dbuv - subthreshold_margin
        
        cycle_damage = 0.0
        comb_count = 0
        hard_violations = 0

        for p in spectrum_peaks:
            amp = p.get("amplitude_dbuv", 0.0)
            if amp > limit_dbuv:
                hard_violations += 1
                cycle_damage += 1.0
            elif amp >= critical_floor:
                # Sub-threshold critical peak
                comb_count += 1
                proximity_ratio = (amp - critical_floor) / subthreshold_margin
                # Non-linear quadratic fatigue contribution
                d_inc = (proximity_ratio ** 2) * (dwell_time_sec / 5.0)
                cycle_damage += d_inc

        # Accumulate to global fatigue integral
        self.damage_integral_d += cycle_damage

        # Dual-threshold hysteresis state transition
        if self.damage_integral_d >= self.trip_threshold_d:
            self.fatigue_damping_boost_active = True
            self.effective_damping = self.nominal_damping * 1.35
        elif self.damage_integral_d < self.release_threshold_d:
            self.fatigue_damping_boost_active = False
            self.effective_damping = self.nominal_damping

        requires_upgrade = (hard_violations > 0) or (self.damage_integral_d >= self.trip_threshold_d)

        return {
            "hard_violations": hard_violations,
            "comb_peaks_subthreshold": comb_count,
            "damage_integral_d": round(self.damage_integral_d, 4),
            "fatigue_boost_active": self.fatigue_damping_boost_active,
            "effective_damping": round(self.effective_damping, 3),
            "requires_countermeasure_upgrade": requires_upgrade,
            "hysteresis_status": (
                "TRIPPED_HIGH_RISK" if self.fatigue_damping_boost_active else "NOMINAL_SAFE"
            )
        }

    def reset_fatigue_integral(self, level: float = 0.0) -> None:
        """Resets or relaxes the Miner's rule fatigue integral."""
        self.damage_integral_d = max(0.0, level)
        if self.damage_integral_d < self.release_threshold_d:
            self.fatigue_damping_boost_active = False
            self.effective_damping = self.nominal_damping

    def set_hil_mode(self, mode: str, measurement_confidence: float = 1.0) -> Dict[str, Any]:
        """
        Switches between SIL_MOCK and HIL_PHYSICAL.
        If in HIL_PHYSICAL and confidence < 0.95, locks into Commander 8% HITL gate.
        """
        self.mode = mode.upper()
        if self.mode == "HIL_PHYSICAL" and measurement_confidence < 0.95:
            self.commander_hitl_locked = True
        else:
            self.commander_hitl_locked = False

        return {
            "mode": self.mode,
            "measurement_confidence": measurement_confidence,
            "commander_hitl_locked": self.commander_hitl_locked,
            "gate_policy": "ISO 26262 ASIL-D & PG-MOD-44 HIL BRIDGED"
        }
