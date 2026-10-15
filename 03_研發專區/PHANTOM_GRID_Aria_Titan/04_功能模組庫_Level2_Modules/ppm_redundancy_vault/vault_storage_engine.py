# -*- coding: utf-8 -*-
import time
from typing import Dict, List, Tuple

class PPMVaultSnapshot:
    def __init__(self, nonce: int, timestamp_ms: float, state_vector: List[float]):
        self.nonce = nonce
        self.timestamp_ms = timestamp_ms
        self.state_vector = list(state_vector)

class PPMVaultStorageEngine:
    def __init__(self, max_history: int = 32, max_recovery_budget_ms: float = 95.0):
        self.max_history = max_history
        self.max_recovery_budget_ms = max_recovery_budget_ms
        self.history: Dict[int, PPMVaultSnapshot] = {}
        self.last_nonce: int = 0

    def verify_ingress_nonce(self, nonce: int) -> bool:
        return nonce > self.last_nonce

    def stash_snapshot(self, nonce: int, ts_ms: float, vector: List[float]) -> bool:
        if not self.verify_ingress_nonce(nonce):
            return False
        if len(self.history) >= self.max_history:
            del self.history[min(self.history.keys())]
        self.history[nonce] = PPMVaultSnapshot(nonce, ts_ms, vector)
        self.last_nonce = nonce
        return True

    def fast_in_place_rollback(self) -> Tuple[List[float], float]:
        t0 = time.perf_counter()
        if not self.history:
            return [0.0] * 64, 0.0
        target = self.history[max(self.history.keys())]
        elapsed = (time.perf_counter() - t0) * 1000.0
        return list(target.state_vector), round(elapsed, 3)
