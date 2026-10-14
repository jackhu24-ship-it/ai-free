# -*- coding: utf-8 -*-
import time
from typing import Dict, Any, Tuple

class DualStreamPTPAligner:
    """
    SPEC_17 軌道 B: 雙流時鐘微秒級對齊引擎
    監控 CAN-FD (0x1A0) 與 SOME/IP (0x1001) 時間戳偏差
    """
    def __init__(self, max_skew_ms: float = 5.0):
        self.max_skew_ms = max_skew_ms
        self.last_sync_skew = 0.0

    def align_streams(self, ts_can_ms: float, ts_eth_ms: float) -> Tuple[bool, float, str]:
        skew = abs(ts_can_ms - ts_eth_ms)
        self.last_sync_skew = skew
        if skew <= self.max_skew_ms:
            return True, skew, "PTP_LOCKED"
        else:
            return False, skew, "CLOCK_SKEW_FAULT"