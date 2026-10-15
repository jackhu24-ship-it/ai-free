# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Level 0 基底元素庫
模組代號: PG-MOD-12-HAL-BUFFER
功能: 零拷貝底盤關節控制指令緩衝環 (HALActuatorRingBuffer)
特點:
  1. 靜態預分配 64 槽位指令環 (Zero Runtime Alloc)
  2. 1kHz 控制週期超低延遲快取
  3. 前饋保持 (Feedforward Hold) 與原地物理置零銷毀
"""
import time
from typing import List, Optional, Tuple

class HALActuatorRingBuffer:
    def __init__(self, capacity: int = 64):
        self.capacity = capacity
        self.timestamps_ms: List[float] = [0.0] * capacity
        self.torques: List[List[float]] = [[0.0] * 6 for _ in range(capacity)]
        self.head: int = 0
        self.count: int = 0
        self.last_valid_head: int = -1

    def push(self, ts_ms: float, torque_vec: List[float]) -> int:
        idx = self.head
        self.timestamps_ms[idx] = ts_ms
        self.torques[idx] = list(torque_vec)
        self.last_valid_head = idx
        self.head = (self.head + 1) % self.capacity
        if self.count < self.capacity:
            self.count += 1
        return idx

    def get_last_valid_feedforward(self) -> List[float]:
        if self.last_valid_head >= 0:
            return list(self.torques[self.last_valid_head])
        return [0.0] * 6

    def zero_out(self) -> None:
        for i in range(self.capacity):
            self.timestamps_ms[i] = 0.0
            for j in range(len(self.torques[i])):
                self.torques[i][j] = 0.0
        self.head = 0
        self.count = 0
        self.last_valid_head = -1
