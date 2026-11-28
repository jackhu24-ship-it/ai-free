# -*- coding: utf-8 -*-
"""
PG-MOD-14-ETH-PTP: SOME/IP & gPTP Protocol Engine Specification
車規等級：ISO 26262 ASIL-D / IEEE 802.1AS / AUTOSAR SOME/IP
"""
from dataclasses import dataclass
from typing import Dict, Any, Optional

SOMEIP_MAX_PAYLOAD_BYTES = 1400       # 標準 MTU 安全負載
GPTP_NOMINAL_OFFSET_NS = 100         # 標稱時鐘偏差 <= 100ns
GPTP_DAMPED_OFFSET_NS = 500          # 阻尼門檻 500ns
GPTP_CRITICAL_OFFSET_NS = 2000       # 孤島計時門檻 2000ns
GATEWAY_MAX_LATENCY_MS = 10.0        # 端到端最大延遲 10ms
PACKET_DROP_RATIO_LIMIT = 1e-6       # 丟包率臨界

VALID_SERVICE_IDS = {0x1001, 0x1002, 0x2001, 0x3001}  # 註冊服務清單

class SomeIpProtocolException(Exception): pass
class ClockDesyncException(Exception): pass
class GatewayCongestionException(Exception): pass
class ZdrLeakException(Exception): pass

@dataclass
class SomeIpPacket:
    service_id: int
    method_id: int
    client_id: int
    session_id: int
    payload: bytes
    timestamp_ns: int = 0

    def validate(self) -> bool:
        if self.service_id not in VALID_SERVICE_IDS:
            raise SomeIpProtocolException(f"未授權之 Service ID: 0x{self.service_id:04X}，拒絕穿透！")
        if len(self.payload) > SOMEIP_MAX_PAYLOAD_BYTES:
            raise SomeIpProtocolException(f"Payload 超出 MTU: {len(self.payload)} > 1400 bytes")
        return True