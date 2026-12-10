# -*- coding: utf-8 -*-
"""
PG-MOD-14-HIL: CAN-FD Protocol Engine Specification
車規等級：ISO 26262 ASIL-D / ISO 11898-2 / IEEE 802.1AS
"""
from dataclasses import dataclass
from typing import Dict, Any, Optional

CANFD_MAX_PAYLOAD_BYTES = 64
CANFD_BUS_LOAD_CRITICAL = 0.85     # 85% 負載臨界
GPTP_MAX_OFFSET_NS = 500          # 500ns 時鐘偏差上限
ASIL_D_FTTI_MAX_MS = 50.0         # 50ms 容錯時間間隔
ZDR_TARGET_REMAINING_MB = 0.00

class CanFdIngressException(Exception): pass
class MeltdownTripException(Exception): pass
class ZdrLeakException(Exception): pass

@dataclass
class CanFdFrame:
    can_id: int
    payload: bytes
    is_extended: bool = False
    is_fd: bool = True
    bitrate_switch: bool = True
    timestamp_ns: int = 0

    def validate(self) -> bool:
        if len(self.payload) > CANFD_MAX_PAYLOAD_BYTES:
            raise CanFdIngressException(f"Payload 溢出: {len(self.payload)} > 64")
        return True