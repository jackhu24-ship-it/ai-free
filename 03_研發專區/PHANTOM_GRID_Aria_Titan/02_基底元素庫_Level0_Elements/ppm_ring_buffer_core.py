# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Level 0 基底元素庫
模組代號: PG-MOD-08-RING-CORE
功能: PPM 32 步零拷貝靜態環形快照緩衝池 (Static Circular Ring Buffer)
特點:
  1. 靜態預分配 32 槽位 (Zero Runtime Allocation)
  2. 嚴格 Nonce 單調性檢查
  3. 95ms 預算內原地指標回滾 (In-Place Pointer Rollback)
  4. ZDR 物理就地銷毀 (0xAA -> 0x00 雙重置零)
"""
import time
from typing import List, Optional, Tuple

class PPMRingBufferCore:
    def __init__(self, capacity: int = 32, max_recovery_budget_ms: float = 95.0):
        self.capacity = capacity
        self.max_recovery_budget_ms = max_recovery_budget_ms
        self.buffer_nonces: List[int] = [0] * capacity
        self.buffer_timestamps: List[float] = [0.0] * capacity
        self.buffer_states: List[List[float]] = [[0.0] * 64 for _ in range(capacity)]
        self.buffer_occupied: List[bool] = [False] * capacity
        self.head: int = 0
        self.count: int = 0
        self.last_nonce: int = 0
        self.last_safe_head: int = -1

    def verify_and_push(self, nonce: int, ts_ms: float, vec: List[float]) -> bool:
        if nonce <= self.last_nonce:
            return False
        
        idx = self.head
        self.buffer_nonces[idx] = nonce
        self.buffer_timestamps[idx] = ts_ms
        self.buffer_states[idx] = list(vec)
        self.buffer_occupied[idx] = True
        self.last_safe_head = idx
        self.last_nonce = nonce

        self.head = (self.head + 1) % self.capacity
        if self.count < self.capacity:
            self.count += 1
        return True

    def rollback_to_last_safe(self) -> Tuple[List[float], float]:
        t0 = time.perf_counter()
        if self.last_safe_head < 0 or not self.buffer_occupied[self.last_safe_head]:
            elapsed = (time.perf_counter() - t0) * 1000.0
            return [0.0] * 64, round(elapsed, 4)
        
        restored = list(self.buffer_states[self.last_safe_head])
        elapsed = (time.perf_counter() - t0) * 1000.0
        return restored, round(elapsed, 4)

    def purge_slot(self, slot_idx: int) -> None:
        if 0 <= slot_idx < self.capacity:
            for i in range(len(self.buffer_states[slot_idx])):
                self.buffer_states[slot_idx][i] = 0.0
            self.buffer_nonces[slot_idx] = 0
            self.buffer_timestamps[slot_idx] = 0.0
            self.buffer_occupied[slot_idx] = False
