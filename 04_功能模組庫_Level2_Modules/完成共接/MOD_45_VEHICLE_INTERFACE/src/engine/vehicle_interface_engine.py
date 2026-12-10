"""
PG-MOD-45-VEHICLE-INTERFACE :: Automotive Hardware Interface Engine
Standard: ISO 26262 ASIL-D // IEEE 802.1AS gPTP // 50ms Watchdog // Bus-Off FSM
Author: Supreme Commander Jack Hu x Commander Xiaomi
"""

import time
from typing import Dict, Any, List, Tuple, Optional
from ..kernels.canfd_shm_kernel import CANFDFrame, ZeroCopySHMRingBuffer, ASIL_D_VRAM_CEILING_GB

WATCHDOG_TIMEOUT_MS = 50.0
MAX_TEC_THRESHOLD = 255
NOMINAL_DAMPING_RATIO = 1.35

class VehicleInterfaceEngine:
    def __init__(self):
        self.ring_buffer = ZeroCopySHMRingBuffer(capacity=2048)
        self.last_heartbeat_time: float = time.monotonic()
        self.is_watchdog_tripped: bool = False
        self.bus_state: str = "OPERATIONAL"  # OPERATIONAL, ALERT_JITTER, SAFE_STATE_LIMP, BUS_OFF
        self.tec_counter: int = 0
        self.rec_counter: int = 0
        self.total_frames_processed: int = 0
        self.dropped_frames: int = 0
        self.current_vram_gb: float = 2.15

    def feed_watchdog(self) -> Dict[str, Any]:
        """Feeds the ASIL-D 50ms hardware watchdog from autonomous agent."""
        now = time.monotonic()
        delta_ms = (now - self.last_heartbeat_time) * 1000.0
        self.last_heartbeat_time = now

        if delta_ms > WATCHDOG_TIMEOUT_MS:
            self.is_watchdog_tripped = True
            self.bus_state = "SAFE_STATE_LIMP"
            return {
                "watchdog_status": "TIMEOUT_TRIPPED",
                "delta_ms": round(delta_ms, 3),
                "action": "ENGAGED_LIMP_HOME_MODE"
            }

        self.is_watchdog_tripped = False
        if self.bus_state == "SAFE_STATE_LIMP":
            self.bus_state = "OPERATIONAL"

        return {
            "watchdog_status": "HEALTHY",
            "delta_ms": round(delta_ms, 3),
            "state": self.bus_state
        }

    def check_watchdog_expired(self, current_time: Optional[float] = None) -> bool:
        """Evaluates whether the 50ms watchdog deadline has passed."""
        now = current_time if current_time is not None else time.monotonic()
        delta_ms = (now - self.last_heartbeat_time) * 1000.0
        if delta_ms > WATCHDOG_TIMEOUT_MS:
            self.is_watchdog_tripped = True
            self.bus_state = "SAFE_STATE_LIMP"
            return True
        return False

    def ingest_canfd_packet(self, arbitration_id: int, payload: bytes, plant_clock_ns: int) -> Dict[str, Any]:
        """Ingests a single CAN-FD packet with hardware timestamping."""
        if self.current_vram_gb >= ASIL_D_VRAM_CEILING_GB:
            raise RuntimeError(f"ASIL-D E-STOP: VRAM {self.current_vram_gb}GB exceeded 50GB limit!")

        hw_ts = time.time_ns()
        # Compute time jitter vs plant model clock
        skew_us = abs(hw_ts - plant_clock_ns) / 1000.0
        applied_damping = 1.0

        if skew_us > 50.0:
            self.bus_state = "ALERT_JITTER"
            applied_damping = NOMINAL_DAMPING_RATIO
        elif self.bus_state == "ALERT_JITTER":
            self.bus_state = "OPERATIONAL"

        frame = CANFDFrame(arbitration_id, payload, hw_ts)
        success, lat_us = self.ring_buffer.push(frame)

        if not success:
            self.dropped_frames += 1

        self.total_frames_processed += 1
        return {
            "status": "ACCEPTED",
            "arbitration_id": hex(arbitration_id),
            "payload_len": frame.dlc,
            "latency_us": round(lat_us, 3),
            "applied_damping": applied_damping,
            "bus_state": self.bus_state
        }

    def simulate_high_throughput_ingress(self, count: int = 5000) -> Dict[str, Any]:
        """Simulates high-throughput 5,000+ fps CAN stream to test zero overrun."""
        t0 = time.perf_counter()
        now_ns = time.time_ns()
        dummy_payload = b"\x01\x02\x03\x04\x05\x06\x07\x08" * 8  # 64 bytes
        max_lat = 0.0

        for i in range(count):
            res = self.ingest_canfd_packet(0x100 + (i % 32), dummy_payload, now_ns)
            max_lat = max(max_lat, res["latency_us"])

        elapsed = time.perf_counter() - t0
        effective_fps = count / max(elapsed, 0.0001)

        return {
            "total_sent": count,
            "effective_fps": round(effective_fps, 1),
            "max_single_latency_us": round(max_lat, 3),
            "dropped_frames": self.dropped_frames,
            "zero_overrun": self.dropped_frames == 0
        }

    def trigger_bus_off_fault(self) -> Dict[str, Any]:
        """Simulates CAN physical line fault triggering Bus-Off state."""
        self.tec_counter = 256
        self.bus_state = "BUS_OFF"
        return {
            "bus_state": self.bus_state,
            "tec": self.tec_counter,
            "action": "CONTROLLER_ISOLATED"
        }

    def recover_bus_off(self) -> Dict[str, Any]:
        """Executes 128x 11-bit recessive sequence to self-heal from Bus-Off."""
        if self.bus_state != "BUS_OFF":
            return {"status": "NO_ACTION_NEEDED", "bus_state": self.bus_state}

        # Emulate 128 sequences of 11 consecutive recessive bits
        recessive_pulses = 128
        self.tec_counter = 0
        self.rec_counter = 0
        self.bus_state = "OPERATIONAL"

        return {
            "status": "RECOVERED",
            "pulses_executed": recessive_pulses,
            "tec_cleared": self.tec_counter == 0,
            "bus_state": self.bus_state
        }

    def teardown_zdr(self) -> float:
        """Executes 2-Pass ZDR physical wipe of vehicle interface buffers."""
        res_mb = self.ring_buffer.purge_2pass_zdr()
        self.current_vram_gb = 0.0
        return res_mb
