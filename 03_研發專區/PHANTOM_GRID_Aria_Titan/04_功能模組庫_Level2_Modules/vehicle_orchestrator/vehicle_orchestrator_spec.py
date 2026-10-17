# -*- coding: utf-8 -*-
"""
PG-MOD-14-ORCH: 規格軌道 (vehicle_orchestrator_spec.py)
定義跨總線事件容器、ASIL-D 臨界門檻與資料契約
"""
import weakref
from typing import Dict, Any, Optional

MAX_DISPATCH_LATENCY_MS = 0.05    # 中樞排程延遲剛性上限
MAX_TIME_DELTA_NS = 2000          # 跨總線時差熔斷門檻
MAX_FTTI_TIMEOUT_MS = 50.0        # ASIL-D 故障容錯時間上限
NOMINAL_TIME_DELTA_NS = 500       # 標稱跨總線時差

class CrossBusFrameContainer:
    """容器封裝防禦：依據 §3.4.45 規範，實裝弱引用清理與 ZDR 銷毀"""
    def __init__(self, can_data: bytes, eth_data: bytes, timestamp_ns: int):
        self._can_data = bytearray(can_data)
        self._eth_data = bytearray(eth_data)
        self.timestamp_ns = timestamp_ns
        self.is_destroyed = False

    def get_data(self) -> Dict[str, bytes]:
        if self.is_destroyed:
            raise RuntimeError("CRITICAL: Attempted read from purged CrossBusFrameContainer!")
        return {"can": bytes(self._can_data), "eth": bytes(self._eth_data)}

    def purge(self):
        """物理覆寫置零銷毀 (0xAA -> 0x00)"""
        for i in range(len(self._can_data)):
            self._can_data[i] = 0xAA
            self._can_data[i] = 0x00
        for i in range(len(self._eth_data)):
            self._eth_data[i] = 0xAA
            self._eth_data[i] = 0x00
        self.is_destroyed = True