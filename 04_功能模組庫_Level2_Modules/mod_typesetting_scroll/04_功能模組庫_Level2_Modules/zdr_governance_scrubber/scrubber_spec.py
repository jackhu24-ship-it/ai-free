# -*- coding: utf-8 -*-
"""
👑 PHANToM GRID :: ZDR GOVERNANCE SCRUBBER SPECIFICATION CONTRACT
模組抽屜: 04_功能模組庫_Level2_Modules/zdr_governance_scrubber/scrubber_spec.py
職責: 鎖定跨模組記憶體物理雙程置零 (0xAA -> 0x00)、0.00MB 殘留與 HMAC-SHA256 存證
安全標準: ASIL-D / 表一臨界矩陣定錨 / 0 外部相依 (純標準庫)
"""
import dataclasses
from typing import Optional

# 記憶體治理臨界門檻
MAX_ALLOWED_RESIDUAL_MB: float = 0.000000  # 殘留量硬上限：嚴格等於 0.00 MB
DEFAULT_SCRUB_PATTERN_PASS1: int = 0xAA    # 第一程掩碼：擾動覆寫
DEFAULT_SCRUB_PATTERN_PASS2: int = 0x00    # 第二程掩碼：物理置零
AUDIT_SALT_SEED: str = "PHANTOM_TYPESETTING_ZDR_IMMUTABLE_SALT"

@dataclasses.dataclass(frozen=True)
class ScrubTargetContract:
    """待銷毀記憶體標的合約"""
    target_id: str
    target_size_bytes: int
    module_origin: str

@dataclasses.dataclass
class ScrubberAuditReceipt:
    """物理銷毀完成審計收執"""
    receipt_id: str
    target_id: str
    bytes_scrubbed: int
    residual_mb: float
    is_weakref_dead: bool
    audit_hash: str