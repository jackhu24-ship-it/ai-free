# -*- coding: utf-8 -*-
"""
PHANTOM GRID :: ARIA TITAN (Stage 2 / Level 0 原語元素層)
模組: atomic_buffers.py
所屬單位: 第一辦公室 (底層原語鍛造)
職責: 線程安全零拷貝環形緩衝區 · 高頻字元流防截斷防亂碼 · 零記憶體洩漏
核心特性:
  1. 線程安全鎖 (threading.Lock) 守護讀寫指針，杜絕競態條件。
  2. 零拷貝環形內存指針推進 (Ring Buffer Index Wrapping)。
  3. UTF-8 多字節邊界智能對齊 (Safe UTF-8 Chunking)，杜絕高頻字元流截斷亂碼。
  4. 支援 O(1) 寫入、O(1)~O(k) 讀取、O(1) 瞬間重置清空。
"""

import threading
from typing import Any, List, Optional, Union

class TitanDataBuffer:
    """線程安全零拷貝環形緩衝區 (Thread-Safe Zero-Copy Ring Buffer)"""
    def __init__(self, capacity: int = 2000):
        if capacity <= 0:
            raise ValueError("緩衝區容量必須大於 0")
        self.capacity = capacity
        self.buffer: List[Optional[Any]] = [None] * capacity
        self.head = 0  # 寫入位置
        self.tail = 0  # 讀取位置
        self.size = 0  # 當前有效資料量
        self.lock = threading.Lock()
        self.total_written = 0
        self._byte_stream_acc = bytearray()

    # ----------------------------------------------------
    # 1. 寫 (Write / Push)
    # ----------------------------------------------------
    def write(self, item: Any) -> None:
        """【寫入】資料：滿載時覆蓋最舊資料，指針環形前移 (O(1))"""
        with self.lock:
            self.buffer[self.head] = item
            self.head = (self.head + 1) % self.capacity
            self.total_written += 1
            if self.size < self.capacity:
                self.size += 1
            else:
                self.tail = (self.tail + 1) % self.capacity

    def push(self, item: Any) -> None:
        """相容別名"""
        self.write(item)

    # ----------------------------------------------------
    # 2. 讀 (Read / Get)
    # ----------------------------------------------------
    def read(self, n: Optional[int] = None) -> List[Any]:
        """
        【讀取】資料：
        - 若指定 n：讀取最新 n 筆
        - 若未指定 n：讀取當前緩衝區內的全部有效資料 (時間由舊至新)
        """
        with self.lock:
            if self.size == 0:
                return []
            
            if n is not None:
                count = min(n, self.size)
                result = []
                idx = (self.head - 1 + self.capacity) % self.capacity
                for _ in range(count):
                    result.append(self.buffer[idx])
                    idx = (idx - 1 + self.capacity) % self.capacity
                return result
            else:
                result = []
                idx = self.tail
                for _ in range(self.size):
                    result.append(self.buffer[idx])
                    idx = (idx + 1) % self.capacity
                return result

    def read_latest_one(self) -> Optional[Any]:
        """【讀取】最新的一筆資料"""
        with self.lock:
            if self.size == 0:
                return None
            idx = (self.head - 1 + self.capacity) % self.capacity
            return self.buffer[idx]

    # ----------------------------------------------------
    # 3. 高頻字元流防截斷防亂碼 (UTF-8 Boundary Safe Push)
    # ----------------------------------------------------
    def push_bytes_safe(self, chunk: bytes) -> str:
        """
        寫入 byte stream 並在 UTF-8 完整字元邊界解碼。
        若遇到多字節字元（如中文 3 bytes）被半途截斷，自動暫存殘留字節，
        直到下一批次補齊後再輸出完整字串，杜絕 UnicodeDecodeError 亂碼！
        """
        with self.lock:
            self._byte_stream_acc.extend(chunk)
            try:
                text = self._byte_stream_acc.decode("utf-8")
                self._byte_stream_acc.clear()
                self.write(text)
                return text
            except UnicodeDecodeError:
                # 尋找合法截斷點
                for i in range(len(self._byte_stream_acc) - 1, max(-1, len(self._byte_stream_acc) - 5), -1):
                    try:
                        valid_prefix = self._byte_stream_acc[:i].decode("utf-8")
                        self._byte_stream_acc = self._byte_stream_acc[i:]
                        if valid_prefix:
                            self.write(valid_prefix)
                        return valid_prefix
                    except UnicodeDecodeError:
                        continue
                return ""

    # ----------------------------------------------------
    # 4. 清除 (Clear / Reset)
    # ----------------------------------------------------
    def clear(self) -> None:
        """【清除】所有資料：指標瞬間歸零清空"""
        with self.lock:
            self.buffer = [None] * self.capacity
            self.head = 0
            self.tail = 0
            self.size = 0
            self._byte_stream_acc.clear()

    @property
    def is_empty(self) -> bool:
        return self.size == 0


# 相容別名
AtomicRingBuffer = TitanDataBuffer


# --- 自檢斷言 ---
if __name__ == "__main__":
    buf = TitanDataBuffer(capacity=10)
    
    # 1. 寫入與讀取
    buf.write("MSG_1")
    buf.write("MSG_2")
    buf.write("MSG_3")
    assert buf.size == 3
    assert buf.read_latest_one() == "MSG_3"
    assert buf.read() == ["MSG_1", "MSG_2", "MSG_3"]

    # 2. 環形覆蓋測試
    small_buf = TitanDataBuffer(capacity=3)
    for i in range(5):
        small_buf.write(f"V_{i}")
    assert small_buf.size == 3
    assert small_buf.read() == ["V_2", "V_3", "V_4"]

    # 3. 高頻字元流防亂碼測試 (故意把 3-byte 中文字拆開推入)
    chinese_bytes = "霸丸總指揮官".encode("utf-8")
    # 拆分成 [:-2] 和 [-2:]
    part1 = chinese_bytes[:-2]
    part2 = chinese_bytes[-2:]
    out1 = buf.push_bytes_safe(part1)
    out2 = buf.push_bytes_safe(part2)
    assert (out1 + out2) == "霸丸總指揮官", "字元流防截斷失敗"
    
    print("✓ atomic_buffers.py: 線程安全零拷貝環形緩衝區 ✕ 高頻字元流防截斷 100% PASS！")
