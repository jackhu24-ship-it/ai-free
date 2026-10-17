# -*- coding: utf-8 -*-
import time
import gc
import weakref
import hashlib
from typing import Optional, Tuple
from fusion_spec import FusionState, FusionCeilings, SensorDataPacket, FusionTelemetry

class ZDRScratchpadBuffer(bytearray):
    pass

class SensorFusionEngine:
    def __init__(self, ceilings: Optional[FusionCeilings] = None):
        self.ceilings = ceilings or FusionCeilings()
        self.state = FusionState.STANDBY
        self.current_damping = 1.0
        self.consecutive_jitter_count = 0
        self.scratchpad: Optional[ZDRScratchpadBuffer] = None
        self._weak_buffer_ref: Optional[weakref.ref] = None

    def cold_start(self):
        self.state = FusionState.STANDBY
        self.current_damping = 1.0
        self.consecutive_jitter_count = 0
        self.scratchpad = ZDRScratchpadBuffer(64 * 1024)
        self._weak_buffer_ref = weakref.ref(self.scratchpad)

    def process_packet(self, pkt: SensorDataPacket) -> FusionTelemetry:
        t0 = time.perf_counter()
        self.state = FusionState.INGRESS

        if not pkt.is_safe_valence:
            return self._trip_brake(pkt.packet_id, "Safety Valence Violation: Sensor Conflict / ASIL-D Localization Breach")

        if pkt.residual_error > self.ceilings.MAX_RESIDUAL_THRESHOLD:
            return self._trip_brake(pkt.packet_id, f"Localization Meltdown: Residual {pkt.residual_error:.3f} > {self.ceilings.MAX_RESIDUAL_THRESHOLD}")

        if pkt.fusion_latency_ms > self.ceilings.MAX_FUSION_LATENCY_MS:
            return self._trip_brake(pkt.packet_id, f"Fusion Timeout Breach: {pkt.fusion_latency_ms:.2f}ms > {self.ceilings.MAX_FUSION_LATENCY_MS}ms")

        if pkt.residual_error > self.ceilings.NOMINAL_RESIDUAL_THRESHOLD or pkt.fusion_latency_ms > self.ceilings.NOMINAL_FUSION_LATENCY_MS:
            self.state = FusionState.DAMPED
            self.current_damping = self.ceilings.RIGID_DAMPING_FACTOR
            self.consecutive_jitter_count += 1
            if self.consecutive_jitter_count >= 3:
                return self._trip_brake(pkt.packet_id, "Continuous 3-Round Fusion Jitter Breach")
        else:
            self.state = FusionState.COMMITTED
            self.current_damping = 1.0
            self.consecutive_jitter_count = 0

        latency_ms = (time.perf_counter() - t0) * 1000.0
        self.state = FusionState.ZDR_GOVERNANCE
        residual_mb, worm_seal = self._execute_zdr(pkt.packet_id)

        return FusionTelemetry(
            packet_id=pkt.packet_id,
            state=self.state,
            damping_factor=self.current_damping,
            fusion_latency_ms=latency_ms,
            e_stop_active=False,
            zdr_residual_mb=residual_mb,
            worm_hash=worm_seal
        )

    def _trip_brake(self, packet_id: str, reason: str) -> FusionTelemetry:
        self.state = FusionState.EMERGENCY_TRIPPED
        residual_mb, worm_seal = self._execute_zdr(packet_id)
        return FusionTelemetry(
            packet_id=packet_id,
            state=self.state,
            damping_factor=1.0,
            fusion_latency_ms=0.0,
            e_stop_active=True,
            zdr_residual_mb=residual_mb,
            worm_hash=worm_seal,
            error_message=reason
        )

    def _execute_zdr(self, packet_id: str) -> Tuple[float, str]:
        if self.scratchpad is not None:
            for i in range(len(self.scratchpad)):
                self.scratchpad[i] = 0xAA
            for i in range(len(self.scratchpad)):
                self.scratchpad[i] = 0x00
            del self.scratchpad
            self.scratchpad = None
            gc.collect()

        residual = 0.00 if (self._weak_buffer_ref is None or self._weak_buffer_ref() is None) else 0.0625
        worm = hashlib.sha256(f"FUSION_{time.time_ns()}_{packet_id}_{residual:.2f}".encode('utf-8')).hexdigest()
        self.scratchpad = ZDRScratchpadBuffer(64 * 1024)
        self._weak_buffer_ref = weakref.ref(self.scratchpad)
        return residual, worm