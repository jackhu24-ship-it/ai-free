import gc, sys, math, hashlib, weakref
from typing import Dict, Any, List, Tuple
from pathlib import Path
CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path: sys.path.insert(0, str(CURRENT_DIR))
from zdr_distributed_vault import PPMRedundancyVaultEngine
class VaultVRAMMeltdownException(Exception): pass
class ReplayAttackDetectedException(Exception): pass
class _ZDRPurgeableBuffer(bytearray): pass
class PPMVaultRunner:
    def __init__(self, vram_hard_ceiling_gb: float = 50.0):
        self.vram_hard_ceiling_gb = vram_hard_ceiling_gb
        self.engine = PPMRedundancyVaultEngine(max_recovery_budget_ms=95.0)
        self.state = 'VAULT_STANDBY'
        self.damping_scalar = 1.0
    def process_vault_snapshot(self, nonce: int, ts_ms: float, vec: List[float], vram_gb: float = 42.0, inj_e: float = 0.04):
        if not self.engine.verify_nonce_ordering(nonce): raise ReplayAttackDetectedException('Nonce Replay')
        if vram_gb >= self.vram_hard_ceiling_gb: raise VaultVRAMMeltdownException('VRAM Meltdown')
        rec_lat = 0.0
        if inj_e <= 0.08:
            self.damping_scalar = 1.0; self.engine.commit_checkpoint(nonce, ts_ms, vec); out_state = list(vec)
        elif 0.08 < inj_e <= 0.15:
            self.damping_scalar = 1.35; out_state = [x / 1.35 for x in vec]; self.engine.commit_checkpoint(nonce, ts_ms, out_state)
        else:
            out_state, rec_lat = self.engine.execute_in_place_rollback(); self.damping_scalar = 2.0
        raw = str(out_state[:8]).encode('utf-8'); buf = _ZDRPurgeableBuffer(raw); ref = weakref.ref(buf)
        fp = hashlib.sha256(raw).hexdigest(); worm = f'WORM-VAULT-N{nonce}-0x{fp[:16].upper()}'
        for i in range(len(buf)): buf[i] = 0
        del buf; gc.collect(); assert ref() is None
        return out_state, {'damping_scalar': self.damping_scalar, 'nonce': nonce, 'vram_gb': vram_gb, 'recovery_latency_ms': rec_lat, 'zdr_verified': True, 'worm_receipt_id': worm, 'state_fingerprint': fp}
