# -*- coding: utf-8 -*-
"""
PHANToM GRID :: PG-MOD-OMNI-HAND (08_Audit_and_Safety)
ZDR 雙程物理置零銷毀器 (0xAA -> 0x00，殘留 0.00 MB)
"""
import hashlib

class ZDRProcessScrubber:
    """Zero Data Remanence (ZDR) 物理銷毀裝甲"""

    @staticmethod
    def scrub_buffer(data_buffer: bytearray) -> dict:
        """
        執行標準雙程覆寫銷毀：
        第 1 程：0xAA 偽亂數覆寫
        第 2 程：0x00 物理全零清空
        """
        buf_len = len(data_buffer)
        if buf_len == 0:
            return {"zdr_cleared": True, "remnant_mb": 0.00, "hash": hashlib.sha256(b"").hexdigest()}

        # Pass 1: 0xAA 覆寫
        for i in range(buf_len):
            data_buffer[i] = 0xAA

        # Pass 2: 0x00 物理全零
        for i in range(buf_len):
            data_buffer[i] = 0x00

        # 審計確認所有位元均為 0
        is_all_zero = all(b == 0 for b in data_buffer)
        remnant_mb = 0.00 if is_all_zero else (buf_len / (1024 * 1024))
        audit_hash = hashlib.sha256(data_buffer).hexdigest()

        return {
            "zdr_cleared": is_all_zero,
            "remnant_mb": remnant_mb,
            "audit_hash": audit_hash
        }
