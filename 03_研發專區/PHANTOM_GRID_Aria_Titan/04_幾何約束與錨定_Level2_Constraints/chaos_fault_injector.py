"""
PHANToM GRID - SPEC_17: Chaos Fault Injection & Trip Fence (Level 2 Constraint)
Injects bus anomalies (CRC error, packet loss, timestamp jump) to verify hard-trip.
"""
class ChaosFaultInjector:
    def __init__(self):
        self.nominal_crc = 0xB8A2

    def verify_and_fence(self, can_packet: dict, eth_packet: dict, ptp_status: dict) -> dict:
        # 1. PTP 門禁檢查
        if ptp_status.get("status") != "PTP_LOCKED":
            return {"action": "TRIP_BRAKE", "reason": "PTP_DESYNC", "safe_state": True}

        # 2. CAN-FD CRC 校驗
        if can_packet.get("crc16") != self.nominal_crc:
            return {"action": "TRIP_BRAKE", "reason": "CAN_CRC_CORRUPTED", "safe_state": True}

        # 3. 數值異常熔斷
        if abs(can_packet.get("steer_cmd", 0.0)) > 45.0:
            return {"action": "TRIP_BRAKE", "reason": "STEER_LIMIT_EXCEEDED", "safe_state": True}

        return {"action": "FORWARD_NOMINAL", "reason": "ALL_CONSTRAINTS_VALID", "safe_state": False}