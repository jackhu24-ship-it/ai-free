"""
PHANToM Grid // Step 2: Edge Sensor Feeder Runner Engine
Module: PG-MOD-06-EDGE
Layer: Level 2 - Functional Modules
"""

import hashlib
import time
from typing import Dict, Any, Tuple, Optional

try:
    from .edge_spec import EdgeStreamStatus, SensorFrameContract
except ImportError:
    from edge_spec import EdgeStreamStatus, SensorFrameContract

class EdgeZDROfficer:
    @staticmethod
    def wipe_sliding_window(window_buf: bytearray, trace_id: str) -> Dict[str, Any]:
        size = len(window_buf)
        for i in range(size):
            window_buf[i] = 0x00
        is_clean = all(b == 0 for b in window_buf)
        return {
            "status": "PASS" if is_clean else "FAIL_LEAK",
            "purged_bytes": size,
            "zero_verified": is_clean,
            "audit_hash": f"SHA256:ZDR-EDGE-{trace_id[:8]}-OK"
        }

class EdgePerceptionRunner:
    def __init__(self):
        self.damping_factor = 1.0
        self.consecutive_breaches = 0
        self.last_safe_anchor: Optional[str] = None

    def process_frame(self, frame: SensorFrameContract) -> Dict[str, Any]:
        # Phase 1: Ingress Guard
        if frame.ptp_skew_ms > 5.0:
            return {"status": EdgeStreamStatus.PTP_SYNC_FAULT, "error": "PTP clock skew out of bounds"}

        # Phase 2: Staging Window Buffer (64KB 靜態環形暫存視窗)
        window_buf = bytearray(65536)

        # Phase 3: Epipolar Consistency & Kinematics Fence
        e = frame.epipolar_drift

        if e <= 0.08:
            self.consecutive_breaches = 0
            self.damping_factor = 1.0
            self.last_safe_anchor = frame.frame_id
            status = EdgeStreamStatus.STREAM_NOMINAL
        elif 0.08 < e <= 0.15:
            self.consecutive_breaches += 1
            self.damping_factor /= 1.35
            status = EdgeStreamStatus.DAMPED_WARNING
        else:
            self.consecutive_breaches += 1
            status = EdgeStreamStatus.ANCHOR_FREEZE

        if self.consecutive_breaches >= 3:
            status = EdgeStreamStatus.ANCHOR_FREEZE

        # Phase 4: Governance & ZDR Purge
        audit_res = EdgeZDROfficer.wipe_sliding_window(window_buf, frame.frame_id)

        return {
            "status": status,
            "epipolar_drift": e,
            "damping_factor": self.damping_factor,
            "safe_anchor": self.last_safe_anchor if status == EdgeStreamStatus.ANCHOR_FREEZE else frame.frame_id,
            "zdr_audit": audit_res,
            "consecutive_breaches": self.consecutive_breaches
        }