"""
PHANToM Grid :: Phase 1 Ingress Validator & Hardware Timestamp Delta Assertion
Module: PG-MOD-45-VEHICLE-INTERFACE
Standard: IEEE 802.1AS gPTP / ISO 26262 ASIL-D
Architect: Supreme Sovereign Jack Hu (霸丸哥) & Commander Xiaomi
"""

import time
from typing import Dict, Any

class Phase1IngressValidator:
    """
    Validates physical CAN frame ingress timestamps against IEEE 802.1AS PTP clock.
    Asserts delta < 100 microseconds to eliminate phase error in Plant Model HIL.
    """
    def __init__(self, max_delta_sec: float = 0.0001): # 100 microseconds max drift
        self.max_delta_sec = max_delta_sec
        self.validated_count = 0
        self.drift_fault_count = 0

    def validate_can_packet(self, packet_meta: Dict[Any, Any], reference_time: float = None) -> bool:
        hw_timestamp = packet_meta.get("hw_timestamp", 0.0)
        sys_timestamp = reference_time if reference_time is not None else time.time()
        
        delta = abs(sys_timestamp - hw_timestamp)
        if delta > self.max_delta_sec:
            self.drift_fault_count += 1
            return False
        self.validated_count += 1
        return True
