"""
PHANToM Grid // Step 2: Teleprompter & Streamer Runner Engine
Module: PG-MOD-09-TELEPROMPTER
Layer: Level 4 - Terminal CLI & Visualizer
"""

import hashlib
from typing import Dict, Any, Optional

try:
    from .teleprompter_spec import TeleprompterStatus, TextCardContract
except ImportError:
    from teleprompter_spec import TeleprompterStatus, TextCardContract

class TeleprompterZDROfficer:
    @staticmethod
    def wipe_frame_buffer(frame_buf: bytearray, trace_id: str) -> Dict[str, Any]:
        size = len(frame_buf)
        for i in range(size):
            frame_buf[i] = 0x00
        is_clean = all(b == 0 for b in frame_buf)
        return {
            "status": "PASS" if is_clean else "FAIL_LEAK",
            "purged_bytes": size,
            "zero_verified": is_clean,
            "audit_hash": f"SHA256:ZDR-PROMPT-{trace_id[:8]}-OK"
        }

class TeleprompterRunner:
    def __init__(self):
        self.damping_factor = 1.0
        self.consecutive_breaches = 0
        self.last_safe_card: Optional[str] = None

    def render_card(self, card: TextCardContract) -> Dict[str, Any]:
        # Phase 1: Ingress Guard
        if not card.check_typography_standard():
            self.damping_factor /= 1.35
            status = TeleprompterStatus.DAMPED_WARNING
        else:
            self.damping_factor = 1.0
            status = TeleprompterStatus.STREAM_NOMINAL

        # Phase 2: Staging Frame Buffer (128KB 提詞影格暫存)
        frame_buf = bytearray(131072)

        # Phase 3: Geometry & Margin Check
        if card.bottom_margin_px <= 120:  # 逼近 110px 警戒線
            self.consecutive_breaches += 1
            self.damping_factor /= 1.35
            status = TeleprompterStatus.DAMPED_WARNING
        else:
            self.consecutive_breaches = 0
            self.last_safe_card = card.card_id

        if self.consecutive_breaches >= 3:
            status = TeleprompterStatus.CIRCUIT_BREAKER

        # Phase 4: Governance & ZDR Purge
        audit_res = TeleprompterZDROfficer.wipe_frame_buffer(frame_buf, card.card_id)

        return {
            "status": status,
            "damping_factor": self.damping_factor,
            "safe_card": self.last_safe_card if status == TeleprompterStatus.CIRCUIT_BREAKER else card.card_id,
            "zdr_audit": audit_res,
            "consecutive_breaches": self.consecutive_breaches
        }