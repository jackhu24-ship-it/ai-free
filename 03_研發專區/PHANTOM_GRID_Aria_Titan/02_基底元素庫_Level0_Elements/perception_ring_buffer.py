# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Level 0 基底元素庫 (perception_ring_buffer.py)
模組代號: PG-MOD-06-PERCEPTION-L0
功能: 零拷貝環形點雲/影像張量快取與片上物理清零 (0xAA -> 0x00)
"""
import ctypes
from typing import Optional, Tuple

class PerceptionRingBuffer:
    def __init__(self, capacity: int = 16, slot_size: int = 64 * 1024):
        self.capacity = capacity
        self.slot_size = slot_size
        self._buffer = [bytearray(slot_size) for _ in range(capacity)]
        self._write_idx = 0
        self._read_idx = 0
        self._count = 0

    def write_slot(self, data: bytes) -> int:
        if len(data) > self.slot_size:
            raise ValueError(f"Payload size {len(data)} exceeds slot size {self.slot_size}")
        slot_idx = self._write_idx
        target = self._buffer[slot_idx]
        target[:len(data)] = data
        self._write_idx = (self._write_idx + 1) % self.capacity
        if self._count < self.capacity:
            self._count += 1
        return slot_idx

    def read_slot(self, slot_idx: int, length: int) -> memoryview:
        if slot_idx < 0 or slot_idx >= self.capacity:
            raise IndexError("Slot index out of range")
        return memoryview(self._buffer[slot_idx])[:length]

    def physical_purge_slot(self, slot_idx: int) -> bool:
        """執行 0xAA -> 0x00 雙重覆寫物理清零"""
        if slot_idx < 0 or slot_idx >= self.capacity:
            return False
        buf = self._buffer[slot_idx]
        # 第一遍: 覆寫 0xAA
        for i in range(len(buf)):
            buf[i] = 0xAA
        # 第二遍: 覆寫 0x00
        for i in range(len(buf)):
            buf[i] = 0x00
        return True

    def reset_all(self):
        for i in range(self.capacity):
            self.physical_purge_slot(i)
        self._write_idx = 0
        self._read_idx = 0
        self._count = 0
