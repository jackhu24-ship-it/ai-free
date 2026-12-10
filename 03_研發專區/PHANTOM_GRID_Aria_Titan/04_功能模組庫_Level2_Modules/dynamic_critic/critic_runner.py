# -*- coding: utf-8 -*-
import time
import gc
import weakref
import hashlib
from typing import Optional, Tuple
from critic_spec import CriticState, CriticCeilings, CriticFrame, CriticTelemetry

class ZDRScratchpadBuffer(bytearray):
    pass

class DynamicPhysicsCritic:
    def __init__(self, ceilings: Optional[CriticCeilings] = None):
        self.ceilings = ceilings or CriticCeilings()
        self.state = CriticState.STANDBY
        self.current_damping = 1.0
        self.consecutive_drift_count = 0
        self.scratchpad: Optional[ZDRScratchpadBuffer] = None
        self._weak_buffer_ref: Optional[weakref.ref] = None

    def cold_start(self):
        self.state = CriticState.STANDBY
        self.current_damping = 1.0
        self.consecutive_drift_count = 0
        self.scratchpad = ZDRScratchpadBuffer(32 * 1024)
        self._weak_buffer_ref = weakref.ref(self.scratchpad)

    def evaluate_frame(self, frame: CriticFrame) -> CriticTelemetry:
        t0 = time.perf_counter()
        self.state = CriticState.EVALUATING

        if frame.torque_nm > self.ceilings.MAX_TORQUE_NM:
            return self._trip_brake(frame.frame_id, f"Torque limit breach: {frame.torque_nm:.1f}Nm > {self.ceilings.MAX_TORQUE_NM}Nm")

        if frame.acc_mps2 > self.ceilings.MAX_ACC_MPS2:
            return self._trip_brake(frame.frame_id, f"Acceleration breach: {frame.acc_mps2:.1f}m/s² > {self.ceilings.MAX_ACC_MPS2}m/s²")

        e = frame.geodesic_residual
        if e <= self.ceilings.NOMINAL_DRIFT_THRESHOLD:
            self.state = CriticState.NOMINAL
            self.current_damping = 1.0
            self.consecutive_drift_count = 0
        elif self.ceilings.NOMINAL_DRIFT_THRESHOLD < e <= self.ceilings.CRITICAL_DRIFT_THRESHOLD:
            self.state = CriticState.DAMPED_DEGRADED
            self.current_damping = self.ceilings.RIGID_DAMPING_FACTOR
            self.consecutive_drift_count += 1
            if self.consecutive_drift_count >= self.ceilings.MAX_CONSECUTIVE_DRIFT:
                return self._trip_brake(frame.frame_id, f"Damping divergence >= 3 frames (e={e:.3f})")
        else:
            return self._trip_brake(frame.frame_id, f"Geodesic meltdown (e={e:.3f} > {self.ceilings.CRITICAL_DRIFT_THRESHOLD})")

        latency_ms = (time.perf_counter() - t0) * 1000.0
        self.state = CriticState.ZDR_GOVERNANCE
        residual_mb, worm_seal = self._execute_zdr(frame.frame_id)

        return CriticTelemetry(
            frame_id=frame.frame_id,
            state=self.state,
            damping_factor=self.current_damping,
            compute_latency_ms=latency_ms,
            e_stop_active=False,
            zdr_residual_mb=residual_mb,
            worm_hash=worm_seal
        )

    def _trip_brake(self, frame_id: int, reason: str) -> CriticTelemetry:
        self.state = CriticState.EMERGENCY_TRIPPED
        self.current_damping = 1.0
        residual_mb, worm_seal = self._execute_zdr(frame_id)
        return CriticTelemetry(
            frame_id=frame_id,
            state=self.state,
            damping_factor=self.current_damping,
            compute_latency_ms=0.0,
            e_stop_active=True,
            zdr_residual_mb=residual_mb,
            worm_hash=worm_seal,
            error_message=reason
        )

    def _execute_zdr(self, frame_id: int) -> Tuple[float, str]:
        if self.scratchpad is not None:
            for i in range(len(self.scratchpad)):
                self.scratchpad[i] = 0xAA
            for i in range(len(self.scratchpad)):
                self.scratchpad[i] = 0x00
            del self.scratchpad
            self.scratchpad = None
            gc.collect()

        residual = 0.00 if (self._weak_buffer_ref is None or self._weak_buffer_ref() is None) else 0.03125
        worm = hashlib.sha256(f"CRITIC_{time.time_ns()}_{frame_id}_{residual:.2f}".encode('utf-8')).hexdigest()
        self.scratchpad = ZDRScratchpadBuffer(32 * 1024)
        self._weak_buffer_ref = weakref.ref(self.scratchpad)
        return residual, worm