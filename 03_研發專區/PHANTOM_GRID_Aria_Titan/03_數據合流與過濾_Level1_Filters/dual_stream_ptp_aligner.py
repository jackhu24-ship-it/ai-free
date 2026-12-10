"""
PHANToM GRID - SPEC_17: Dual-Stream PTP Temporal Synchronizer (Level 1 Filter)
Aligns CAN-FD chassis timestamps with SOME/IP vision frames under ASIL-D limits.
"""
class DualStreamPTPAligner:
    def __init__(self, max_skew_ms: float = 5.0):
        self.max_skew_ms = max_skew_ms

    def align_streams(self, can_ts_ms: float, eth_ts_ms: float) -> dict:
        skew_ms = abs(can_ts_ms - eth_ts_ms)
        is_synchronized = skew_ms <= self.max_skew_ms
        return {
            "status": "PTP_LOCKED" if is_synchronized else "CLOCK_SKEW_FAULT",
            "skew_ms": round(skew_ms, 3),
            "max_skew_ms": self.max_skew_ms,
            "can_timestamp": can_ts_ms,
            "eth_timestamp": eth_ts_ms
        }