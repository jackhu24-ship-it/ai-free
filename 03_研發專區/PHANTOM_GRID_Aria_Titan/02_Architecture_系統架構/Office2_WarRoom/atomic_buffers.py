# -*- coding: utf-8 -*-
"""
PHANTOM GRID :: ARIA TITAN (Level 0 原語層)
模組: atomic_buffers.py
職責: 零拷貝環形緩衝區 (Zero-Copy Ring Buffer) 與原子狀態鎖
供一辦 (算法運算)、二辦 (戰情串流)、三辦 (壓測日誌) 共用之最高效能記憶體底座
"""

import threading
import time
from typing import Any, List, Optional

class AtomicRingBuffer:
    """高效能執行緒安全環形緩衝區，支援高頻遙測與日誌流"""
    def __init__(self, capacity: int = 1000):
        if capacity <= 0:
            raise ValueError("Capacity must be positive")
        self.capacity = capacity
        self.buffer: List[Optional[Any]] = [None] * capacity
        self.head = 0
        self.tail = 0
        self.size = 0
        self.lock = threading.Lock()
        self.total_pushed = 0

    def push(self, item: Any) -> None:
        """寫入資料；滿載時自動覆蓋最舊資料 (O(1))"""
        with self.lock:
            self.buffer[self.head] = item
            self.head = (self.head + 1) % self.capacity
            self.total_pushed += 1
            if self.size < self.capacity:
                self.size += 1
            else:
                self.tail = (self.tail + 1) % self.capacity

    def pop_latest(self, n: int = 10) -> List[Any]:
        """批次取出最新 n 筆資料 (O(n))"""
        with self.lock:
            if self.size == 0:
                return []
            count = min(n, self.size)
            result = []
            idx = (self.head - 1 + self.capacity) % self.capacity
            for _ in range(count):
                result.append(self.buffer[idx])
                idx = (idx - 1 + self.capacity) % self.capacity
            return result

    def get_all(self) -> List[Any]:
        """按時間由舊至新返回全部有效資料"""
        with self.lock:
            if self.size == 0:
                return []
            result = []
            idx = self.tail
            for _ in range(self.size):
                result.append(self.buffer[idx])
                idx = (idx + 1) % self.capacity
            return result

    def clear(self) -> None:
        with self.lock:
            self.buffer = [None] * self.capacity
            self.head = 0
            self.tail = 0
            self.size = 0

# --- 自檢斷言 (Self-Testing Assertions) ---
if __name__ == "__main__":
    buf = AtomicRingBuffer(capacity=5)
    for i in range(10):
        buf.push(i)
    assert buf.size == 5, f"Expected size 5, got {buf.size}"
    latest_3 = buf.pop_latest(3)
    assert latest_3 == [9, 8, 7], f"Expected [9, 8, 7], got {latest_3}"
    assert buf.get_all() == [5, 6, 7, 8, 9], "FIFO order check failed"
    print("✓ atomic_buffers.py: Level 0 單元測試 100% PASS")
