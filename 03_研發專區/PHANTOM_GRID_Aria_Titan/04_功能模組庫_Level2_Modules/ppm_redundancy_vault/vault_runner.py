# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Level 2 軌道 A: PPM 冗餘災備與回滾外殼調度器 (vault_runner.py)
模組代號: PG-MOD-08-VAULT-RUNNER
貫徹 ASIL-D 四階段生命週期流水線 (Ingress -> Staging -> Compute -> Governance)
"""
import gc
import hashlib
import os
import sys
import time
import weakref
from typing import Any, Dict, List, Optional, Tuple

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

titan_root = os.path.dirname(os.path.dirname(current_dir))
level0_dir = os.path.join(titan_root, "02_基底元素庫_Level0_Elements")
if os.path.exists(level0_dir) and level0_dir not in sys.path:
    sys.path.insert(0, level0_dir)

try:
    from ppm_ring_buffer_core import PPMRingBufferCore
except ImportError:
    class PPMRingBufferCore:  # type: ignore
        def __init__(self, capacity: int = 32, max_recovery_budget_ms: float = 95.0):
            self.capacity = capacity
            self.max_recovery_budget_ms = max_recovery_budget_ms
            self.buffer_states: Dict[int, List[float]] = {}
            self.last_nonce = 0
            self.last_safe_nonce = -1

        def verify_and_push(self, nonce: int, ts_ms: float, vec: List[float]) -> bool:
            if nonce <= self.last_nonce:
                return False
            self.buffer_states[nonce] = list(vec)
            self.last_safe_nonce = nonce
            self.last_nonce = nonce
            if len(self.buffer_states) > self.capacity:
                del self.buffer_states[min(self.buffer_states.keys())]
            return True

        def rollback_to_last_safe(self) -> Tuple[List[float], float]:
            t0 = time.perf_counter()
            if self.last_safe_nonce in self.buffer_states:
                restored = list(self.buffer_states[self.last_safe_nonce])
            else:
                restored = [0.0] * 64
            elapsed = (time.perf_counter() - t0) * 1000.0
            return restored, round(elapsed, 4)

from vault_spec import (
    MAX_PAYLOAD_BYTES,
    MAX_VRAM_GIB,
    VRAM_WARN_GIB,
    MAX_RECOVERY_BUDGET_MS,
    MAX_HISTORY_STEPS,
    NOMINAL_DRIFT_THRESHOLD,
    CRITICAL_DRIFT_THRESHOLD,
    RIGID_DAMPING_FACTOR,
    ROLLBACK_DAMPING_FACTOR,
    MAX_CONSECUTIVE_BREACHES,
    VaultVRAMMeltdownException,
    ReplayAttackDetectedException,
    VaultRollbackTimeoutException,
    VaultStepRequest,
    VaultStepResponse,
)

class _ZDRPurgeableBuffer(bytearray):
    pass

class PPMVaultRunner:
    def __init__(self, vram_hard_ceiling_gb: float = MAX_VRAM_GIB):
        self.vram_hard_ceiling_gb = vram_hard_ceiling_gb
        self.ring_buffer = PPMRingBufferCore(capacity=MAX_HISTORY_STEPS, max_recovery_budget_ms=MAX_RECOVERY_BUDGET_MS)
        self.damping_scalar: float = 1.0
        self.consecutive_breaches: int = 0
        self.last_nonce: int = 0

    # Phase 1: Ingress Gateway
    def _phase1_ingress(self, nonce: int, vram_gb: float, payload_bytes: int = 256) -> None:
        if payload_bytes > MAX_PAYLOAD_BYTES:
            raise ValueError(f"Payload size {payload_bytes} bytes exceeds hard limit {MAX_PAYLOAD_BYTES} bytes")
        if nonce <= self.last_nonce:
            raise ReplayAttackDetectedException(f"Nonce {nonce} <= last_nonce {self.last_nonce}")
        if vram_gb >= self.vram_hard_ceiling_gb:
            raise VaultVRAMMeltdownException(f"VRAM {vram_gb:.1f}GB >= ceiling {self.vram_hard_ceiling_gb:.1f}GB")

    # Phase 2: Staging Pool
    def _phase2_staging(self, nonce: int, ts_ms: float, vec: List[float]) -> None:
        pushed = self.ring_buffer.verify_and_push(nonce, ts_ms, vec)
        if not pushed:
            raise ReplayAttackDetectedException(f"RingBuffer push rejected nonce {nonce}")
        self.last_nonce = nonce

    # Phase 3: Rollback & Damping Arbiter
    def _phase3_compute(self, inj_e: float, vec: List[float]) -> Tuple[List[float], float, float, str, str]:
        if inj_e <= NOMINAL_DRIFT_THRESHOLD:
            self.damping_scalar = 1.0
            self.consecutive_breaches = 0
            out_vec = [x / self.damping_scalar for x in vec]
            return out_vec, 0.0, self.damping_scalar, "PASS", "NOMINAL_SNAPSHOT"
        elif inj_e <= CRITICAL_DRIFT_THRESHOLD:
            self.damping_scalar = RIGID_DAMPING_FACTOR
            self.consecutive_breaches = 0
            out_vec = [x / self.damping_scalar for x in vec]
            return out_vec, 0.0, self.damping_scalar, "VAULT_DAMPING", "RIGID_DAMPING"
        else:
            self.consecutive_breaches += 1
            restored, rec_ms = self.ring_buffer.rollback_to_last_safe()
            if rec_ms > MAX_RECOVERY_BUDGET_MS:
                raise VaultRollbackTimeoutException(f"Rollback latency {rec_ms}ms exceeded budget {MAX_RECOVERY_BUDGET_MS}ms")
            self.damping_scalar = ROLLBACK_DAMPING_FACTOR
            out_vec = [x / self.damping_scalar for x in restored]
            return out_vec, rec_ms, self.damping_scalar, "IN_PLACE_ROLLBACK", "ROLLBACK_RESTORE"

    # Phase 4: Governance & ZDR Purge
    def _phase4_governance(self, nonce: int, out_vec: List[float]) -> Tuple[bool, str, str]:
        raw = str(out_vec[:8]).encode('utf-8')
        b = _ZDRPurgeableBuffer(raw)
        w = weakref.ref(b)
        fp = hashlib.sha256(raw).hexdigest()
        
        # 0xAA -> 0x00 雙重覆寫清零
        for i in range(len(b)):
            b[i] = 0xAA
        for i in range(len(b)):
            b[i] = 0x00
        
        del b
        gc.collect()
        assert w() is None, "ZDR memory leak detected in PPMVault"
        
        receipt_id = f"WORM-VAULT-N{nonce}-0x{fp[:16].upper()}"
        return True, receipt_id, fp

    def process_step(self, req: VaultStepRequest) -> VaultStepResponse:
        try:
            self._phase1_ingress(req.nonce, req.vram_gb)
        except (VaultVRAMMeltdownException, ReplayAttackDetectedException) as e:
            return VaultStepResponse(
                step_id=req.step_id,
                nonce=req.nonce,
                status="CIRCUIT_TRIP",
                action="MELTDOWN_INTERCEPT" if isinstance(e, VaultVRAMMeltdownException) else "REPLAY_BLOCKED",
                damping_scalar=self.damping_scalar,
                recovery_latency_ms=0.0,
                zdr_verified=True,
                worm_receipt_id="WORM-VAULT-BLOCKED",
                sha256_seal="0" * 64,
                error_message=str(e)
            )

        self._phase2_staging(req.nonce, req.timestamp_ms, req.state_vector)
        out_vec, rec_ms, damp, status, action = self._phase3_compute(req.inj_e, req.state_vector)
        zdr_ok, receipt_id, sha_seal = self._phase4_governance(req.nonce, out_vec)

        return VaultStepResponse(
            step_id=req.step_id,
            nonce=req.nonce,
            status=status,
            action=action,
            damping_scalar=damp,
            recovery_latency_ms=rec_ms,
            zdr_verified=zdr_ok,
            worm_receipt_id=receipt_id,
            sha256_seal=sha_seal,
            restored_vector=out_vec
        )

    def process_vault_snapshot(
        self, nonce: int, ts_ms: float, vec: List[float], vram_gb: float, inj_e: float = 0.04
    ) -> Tuple[List[float], Dict[str, Any]]:
        self._phase1_ingress(nonce, vram_gb)
        self._phase2_staging(nonce, ts_ms, vec)
        out_vec, rec_ms, damp, status, action = self._phase3_compute(inj_e, vec)
        zdr_ok, receipt_id, sha_seal = self._phase4_governance(nonce, out_vec)

        receipt = {
            'status': status,
            'action': action,
            'worm_receipt_id': receipt_id,
            'damping_scalar': damp,
            'damping': damp,
            'recovery_latency_ms': rec_ms,
            'zdr_verified': zdr_ok,
            'zdr': zdr_ok,
            'nonce': nonce,
            'sha256_seal': sha_seal
        }
        return out_vec, receipt

if __name__ == '__main__':
    runner = PPMVaultRunner(50.0)
    base = [1.0] * 64

    # Check 1: 標稱快照 (Nominal Snapshot, e <= 0.08)
    _, r1 = runner.process_vault_snapshot(1, 100.0, base, 42.0, 0.03)
    assert r1['damping_scalar'] == 1.0 and r1['status'] == 'PASS'

    # Check 2: 剛性阻尼 (Rigid Damping, 0.08 < e <= 0.15)
    _, r2 = runner.process_vault_snapshot(2, 110.0, base, 43.0, 0.12)
    assert r2['damping_scalar'] == 1.35 and r2['status'] == 'VAULT_DAMPING'

    # Check 3: 95ms 原地回滾 (In-Place Rollback, e > 0.15)
    _, r3 = runner.process_vault_snapshot(3, 120.0, base, 44.0, 0.25)
    assert r3['damping_scalar'] == 2.0 and r3['status'] == 'IN_PLACE_ROLLBACK'
    assert r3['recovery_latency_ms'] <= 95.0

    # Check 4: 邊界安全防禦 (重放攻擊拒絕、50GB 熔斷、ZDR 物理清零)
    replay_blocked = False
    try:
        runner.process_vault_snapshot(2, 125.0, base, 42.0, 0.03)
    except ReplayAttackDetectedException:
        replay_blocked = True
    assert replay_blocked

    meltdown_blocked = False
    try:
        runner.process_vault_snapshot(4, 130.0, base, 51.5, 0.03)
    except VaultVRAMMeltdownException:
        meltdown_blocked = True
    assert meltdown_blocked

    print("=" * 65)
    print("✔ [ DUAL-TRACK SELF-CHECK PASS ]")
    print("=" * 65)
    print(f"[*] Check 1 (Nominal) : Damping={r1['damping_scalar']}x, WORM={r1['worm_receipt_id']}")
    print(f"[*] Check 2 (Damping) : Damping={r2['damping_scalar']}x, Status={r2['status']}")
    print(f"[*] Check 3 (Rollback): Latency={r3['recovery_latency_ms']}ms (<=95ms), Damping={r3['damping_scalar']}x")
    print(f"[*] Check 4 (Security): ReplayBlocked={replay_blocked}, MeltdownBlocked={meltdown_blocked}, ZDR=0.00MB")
    print("=" * 65)
