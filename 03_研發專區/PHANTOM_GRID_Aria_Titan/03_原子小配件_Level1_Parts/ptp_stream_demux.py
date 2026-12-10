# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Level 1 原子小配件庫 (ptp_stream_demux.py)
模組代號: PG-MOD-06-PERCEPTION-L1
功能: gPTP 納秒級時鐘標籤多路解複用器與時鐘偏差過濾
"""
import time
from typing import Tuple, Dict, Any

class PTPStreamDemux:
    def __init__(self, skew_limit_ms: float = 2.00, latency_limit_ms: float = 0.50):
        self.skew_limit_ms = skew_limit_ms
        self.latency_limit_ms = latency_limit_ms
        self._last_trusted_timestamp = 0.0

    def demux_and_verify(self, frame_timestamp_ms: float, capture_latency_ms: float, reference_ptp_ms: float) -> Tuple[bool, bool, float, str]:
        """
        校驗時空同步與進港延遲
        返回: (is_clock_trusted, should_drop_residual, clock_skew_ms, reason)
        """
        clock_skew_ms = abs(frame_timestamp_ms - reference_ptp_ms)
        
        # 門禁 1: 感測幀擷取延遲檢查 (> 0.50ms 丟棄殘幀)
        should_drop_residual = capture_latency_ms > self.latency_limit_ms
        
        # 門禁 2: PTP 時鐘偏差檢查 (> 2.00ms 標記不可信)
        is_clock_trusted = clock_skew_ms <= self.skew_limit_ms
        
        reason = "OK"
        if should_drop_residual and not is_clock_trusted:
            reason = f"LATENCY_AND_CLOCK_FAULT (Latency={capture_latency_ms:.2f}ms, Skew={clock_skew_ms:.2f}ms)"
        elif should_drop_residual:
            reason = f"RESIDUAL_FRAME_TIMEOUT (Latency={capture_latency_ms:.2f}ms > {self.latency_limit_ms}ms)"
        elif not is_clock_trusted:
            reason = f"CLOCK_SKEW_UNTRUSTED (Skew={clock_skew_ms:.2f}ms > {self.skew_limit_ms}ms)"
        else:
            self._last_trusted_timestamp = frame_timestamp_ms

        return is_clock_trusted, should_drop_residual, clock_skew_ms, reason
