# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Level 0 基底元素庫
模組代號: PG-MOD-11-CLOCK-CORE
功能: 原生納秒級硬體/系統時鐘原語 (PTPNanosecondClockCore)
特點:
  1. 高精度納秒級時鐘讀取 (perf_counter_ns / time_ns)
  2. 零拷貝時間戳四元組 (T1: Sync發送, T2: Sync接收, T3: DelayReq發送, T4: DelayReq接收)
  3. IEEE 1588v2 往返時延 (RTT) 與單向時間偏差 (Offset) 原語計算
"""
import time
from typing import Tuple

class PTPNanosecondClockCore:
    """高精度納秒時鐘核心原語"""
    @staticmethod
    def now_ns() -> int:
        return time.time_ns()

    @staticmethod
    def perf_ns() -> int:
        return time.perf_counter_ns()

    @staticmethod
    def calculate_offset_and_delay_ns(t1_ns: int, t2_ns: int, t3_ns: int, t4_ns: int) -> Tuple[float, float]:
        """
        IEEE 1588v2 標準雙向時間戳換算:
          One-way delay = ((t2 - t1) + (t4 - t3)) / 2
          Clock offset  = ((t2 - t1) - (t4 - t3)) / 2
        回傳單位: (offset_ms, delay_ms)
        """
        delay_ns = ((t2_ns - t1_ns) + (t4_ns - t3_ns)) / 2.0
        offset_ns = ((t2_ns - t1_ns) - (t4_ns - t3_ns)) / 2.0
        offset_ms = offset_ns / 1_000_000.0
        delay_ms = delay_ns / 1_000_000.0
        return offset_ms, delay_ms
