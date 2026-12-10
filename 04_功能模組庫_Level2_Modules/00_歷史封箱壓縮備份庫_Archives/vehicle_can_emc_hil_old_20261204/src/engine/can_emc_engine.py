"""
can_emc_engine.py
Automotive CAN-FD & EMC Testing Engine.
Coordinates differential bus verification, transient surge injection, and ASIL-D watchdogs.
"""
import time
import math
from typing import Dict, Any, List

try:
    from ..kernels.can_emc_kernel import CanEmcKernel
except (ImportError, ValueError):
    import sys
    import os
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
    from src.kernels.can_emc_kernel import CanEmcKernel

class CanEmcEngine:
    def __init__(self, kernel: CanEmcKernel = None):
        self.kernel = kernel or CanEmcKernel()
        self.last_heartbeat_time = time.perf_counter()
        self.watchdog_timeout_sec = 0.050  # 50 ms
        self.tec = 0  # Transmit Error Counter
        self.rec = 0  # Receive Error Counter
        self.state = "ERROR_ACTIVE"
        self.estop_tripped = False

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
        # Equivalent induced differential ripple
        v_induced = (current_ma / 1000.0) * 5.0 * math.sin(omega * t_sec)
        return v_induced

    def process_can_frame(self, v_can_h: float, v_can_l: float, data: bytes, surge_v: float = 0.0) -> Dict[str, Any]:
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
            # Add surge noise to differential lines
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
                # Simulated recovery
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
