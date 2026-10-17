# -*- coding: utf-8 -*-
import time
import gc
import weakref
import hashlib
from typing import Optional, Tuple
from vault_spec import VaultState, VaultCeilings, StateTransaction, VaultTelemetry

class ZDRScratchpadBuffer(bytearray):
    pass

class PPMRedundancyVault:
    def __init__(self, ceilings: Optional[VaultCeilings] = None):
        self.ceilings = ceilings or VaultCeilings()
        self.state = VaultState.STANDBY
        self.current_damping = 1.0
        self.consecutive_jitter_count = 0
        self.scratchpad: Optional[ZDRScratchpadBuffer] = None
        self._weak_buffer_ref: Optional[weakref.ref] = None

    def cold_start(self):
        self.state = VaultState.STANDBY
        self.current_damping = 1.0
        self.consecutive_jitter_count = 0
        self.scratchpad = ZDRScratchpadBuffer(64 * 1024)
        self._weak_buffer_ref = weakref.ref(self.scratchpad)

    def commit_transaction(self, tx: StateTransaction) -> VaultTelemetry:
        t0 = time.perf_counter()
        self.state = VaultState.STATE_INGRESS

        if not tx.is_valid_digest:
            return self._trip_brake(tx.tx_id, "Security Exception: Invalid Transaction Digest / Tampering Blocked")

        # 計算 TMR 同態一致性 (3通道哈希交叉對齊)
        unique_hashes = set(tx.channel_hashes)
        majority_ratio = 1.0 if len(unique_hashes) == 1 else (2.0 / 3.0 if len(unique_hashes) == 2 else 1.0 / 3.0)

        if majority_ratio < 0.66:
            return self._trip_brake(tx.tx_id, f"TMR Agreement Breakdown: {majority_ratio:.2%} < 66%")

        if tx.drift_delta > self.ceilings.MAX_DRIFT_DELTA:
            return self._trip_brake(tx.tx_id, f"Channel Drift Anomaly: delta={tx.drift_delta:.3f}")

        time.sleep(0.00005) # 模擬 50us 極速 WAL 環形快照落盤
        latency_ms = (time.perf_counter() - t0) * 1000.0

        if latency_ms > self.ceilings.CRITICAL_TIMEOUT_MS:
            return self._trip_brake(tx.tx_id, f"WAL Commit Timeout: {latency_ms:.2f}ms")

        if len(unique_hashes) > 1 or latency_ms > self.ceilings.MAX_WAL_LATENCY_MS:
            self.state = VaultState.DAMPED_DEGRADED
            self.current_damping = self.ceilings.RIGID_DAMPING_FACTOR
            self.consecutive_jitter_count += 1
            if self.consecutive_jitter_count >= 3:
                return self._trip_brake(tx.tx_id, "Continuous 3-Round TMR Jitter Breach")
        else:
            self.state = VaultState.VAULT_COMMITTED
            self.current_damping = 1.0
            self.consecutive_jitter_count = 0

        self.state = VaultState.ZDR_GOVERNANCE
        residual_mb, worm_seal = self._execute_zdr(tx.tx_id)

        return VaultTelemetry(
            tx_id=tx.tx_id,
            state=self.state,
            tmr_passed=True,
            damping_factor=self.current_damping,
            latency_ms=latency_ms,
            e_stop_active=False,
            zdr_residual_mb=residual_mb,
            worm_hash=worm_seal
        )

    def _trip_brake(self, tx_id: str, reason: str) -> VaultTelemetry:
        self.state = VaultState.EMERGENCY_TRIPPED
        residual_mb, worm_seal = self._execute_zdr(tx_id)
        return VaultTelemetry(
            tx_id=tx_id,
            state=self.state,
            tmr_passed=False,
            damping_factor=1.0,
            latency_ms=0.0,
            e_stop_active=True,
            zdr_residual_mb=residual_mb,
            worm_hash=worm_seal,
            error_message=reason
        )

    def _execute_zdr(self, tx_id: str) -> Tuple[float, str]:
        if self.scratchpad is not None:
            for i in range(len(self.scratchpad)):
                self.scratchpad[i] = 0xAA
            for i in range(len(self.scratchpad)):
                self.scratchpad[i] = 0x00
            del self.scratchpad
            self.scratchpad = None
            gc.collect()

        residual = 0.00 if (self._weak_buffer_ref is None or self._weak_buffer_ref() is None) else 0.0625
        worm = hashlib.sha256(f"VAULT_{time.time_ns()}_{tx_id}_{residual:.2f}".encode('utf-8')).hexdigest()
        self.scratchpad = ZDRScratchpadBuffer(64 * 1024)
        self._weak_buffer_ref = weakref.ref(self.scratchpad)
        return residual, worm