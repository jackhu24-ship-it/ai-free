# -*- coding: utf-8 -*-
"""
PHANToM GRID :: SPEC_13_Nexus_Master_Orchestrator
軌道 A: 泰坦中央總裝編排大腦執行微內核 (nexus_runner.py - 修復弱引用相容版)
"""

import time
import gc
import weakref
import hashlib
from typing import List, Tuple, Optional
from nexus_spec import (
    NexusState,
    BusChannel,
    NexusCeilings,
    NexusPacket,
    NexusTelemetry
)

class ZDRScratchpadBuffer(bytearray):
    """具備弱引用能力的 ZDR 片上記憶體緩衝區"""
    pass

class NexusMasterOrchestrator:
    def __init__(self, ceilings: Optional[NexusCeilings] = None):
        self.ceilings = ceilings or NexusCeilings()
        self.state = NexusState.STANDBY
        self.current_damping = 1.0
        self.consecutive_drift_count = 0
        self.scratchpad_buffer: Optional[ZDRScratchpadBuffer] = None
        self._weak_buffer_ref: Optional[weakref.ref] = None
        self.telemetry_history: List[NexusTelemetry] = []

    def cold_start(self) -> None:
        self.state = NexusState.STANDBY
        self.current_damping = 1.0
        self.consecutive_drift_count = 0
        self.scratchpad_buffer = ZDRScratchpadBuffer(32 * 1024)
        self._weak_buffer_ref = weakref.ref(self.scratchpad_buffer)

    def execute_cycle(self, packet: NexusPacket) -> NexusTelemetry:
        start_time = time.perf_counter()
        self.state = NexusState.INGRESS_SYNC

        if packet.ptp_skew_ms > self.ceilings.MAX_PTP_SKEW_MS:
            return self._trigger_emergency_trip(
                packet.frame_id,
                f"PTP Skew violation: {packet.ptp_skew_ms:.3f}ms > {self.ceilings.MAX_PTP_SKEW_MS}ms"
            )

        if packet.allocated_vram_gb >= self.ceilings.MAX_VRAM_PEAK_GB:
            return self._trigger_emergency_trip(
                packet.frame_id,
                f"VRAM Meltdown: {packet.allocated_vram_gb:.2f}GB >= {self.ceilings.MAX_VRAM_PEAK_GB}GB"
            )

        time.sleep(0.00002)
        routing_latency_ms = (time.perf_counter() - start_time) * 1000.0

        if routing_latency_ms > self.ceilings.MAX_FTTI_LATENCY_MS:
            return self._trigger_emergency_trip(
                packet.frame_id,
                f"FTTI Timeout: {routing_latency_ms:.3f}ms > {self.ceilings.MAX_FTTI_LATENCY_MS}ms"
            )

        e = packet.geodesic_residual
        if e <= self.ceilings.NOMINAL_DRIFT_THRESHOLD:
            self.state = NexusState.ROUTING_NOMINAL
            self.current_damping = 1.0
            self.consecutive_drift_count = 0
        elif self.ceilings.NOMINAL_DRIFT_THRESHOLD < e <= self.ceilings.CRITICAL_DRIFT_THRESHOLD:
            self.state = NexusState.DAMPED_DEGRADED
            self.current_damping = self.ceilings.RIGID_DAMPING_FACTOR
            self.consecutive_drift_count += 1
            if self.consecutive_drift_count >= 3:
                return self._trigger_emergency_trip(
                    packet.frame_id,
                    f"Continuous divergence e={e:.3f}"
                )
        else:
            return self._trigger_emergency_trip(
                packet.frame_id,
                f"Geodesic Drift Meltdown: {e:.3f} > {self.ceilings.CRITICAL_DRIFT_THRESHOLD}"
            )

        self.state = NexusState.ZDR_GOVERNANCE
        residual_mb, worm_seal = self._execute_zdr_and_worm(packet)

        telemetry = NexusTelemetry(
            cycle_index=packet.frame_id,
            state=self.state,
            cross_bus_latency_ms=routing_latency_ms,
            current_damping=self.current_damping,
            vram_peak_gb=packet.allocated_vram_gb,
            ptp_skew_ms=packet.ptp_skew_ms,
            e_stop_active=False,
            zdr_residual_mb=residual_mb,
            worm_hash=worm_seal
        )
        self.telemetry_history.append(telemetry)
        return telemetry

    def _trigger_emergency_trip(self, frame_id: int, reason: str) -> NexusTelemetry:
        self.state = NexusState.EMERGENCY_TRIPPED
        self.current_damping = 1.0
        residual_mb, worm_seal = self._execute_zdr_and_worm(None)

        telemetry = NexusTelemetry(
            cycle_index=frame_id,
            state=self.state,
            cross_bus_latency_ms=0.0,
            current_damping=self.current_damping,
            vram_peak_gb=0.0,
            ptp_skew_ms=0.0,
            e_stop_active=True,
            zdr_residual_mb=residual_mb,
            worm_hash=worm_seal,
            error_message=reason
        )
        self.telemetry_history.append(telemetry)
        return telemetry

    def _execute_zdr_and_worm(self, packet: Optional[NexusPacket]) -> Tuple[float, str]:
        if self.scratchpad_buffer is not None:
            for i in range(len(self.scratchpad_buffer)):
                self.scratchpad_buffer[i] = 0xAA
            for i in range(len(self.scratchpad_buffer)):
                self.scratchpad_buffer[i] = 0x00

            del self.scratchpad_buffer
            self.scratchpad_buffer = None
            gc.collect()

        residual_mb = 0.00 if (self._weak_buffer_ref is None or self._weak_buffer_ref() is None) else 0.03125
        sig_base = f"NEXUS_GOV_{time.time_ns()}_{residual_mb:.2f}"
        if packet:
            sig_base += f"_{packet.frame_id}_{packet.data_hash}"
        worm_seal = hashlib.sha256(sig_base.encode('utf-8')).hexdigest()

        self.scratchpad_buffer = ZDRScratchpadBuffer(32 * 1024)
        self._weak_buffer_ref = weakref.ref(self.scratchpad_buffer)
        return residual_mb, worm_seal