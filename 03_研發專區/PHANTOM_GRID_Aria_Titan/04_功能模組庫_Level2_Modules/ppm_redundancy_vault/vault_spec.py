# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Level 2 軌道 B: PPM 冗餘災備與回滾保險庫規格協定 (vault_spec.py)
模組代號: PG-MOD-08-VAULT-SPEC
依據 SPEC_08 四圖一表技術白皮書定義臨界常數與資料契約
"""
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional, Tuple

# 臨界邊界常數定義 (Threshold Constants)
MAX_PAYLOAD_BYTES: int = 64 * 1024         # 單幀快照負載 <= 64 KB
MAX_VRAM_GIB: float = 50.0                 # 全域顯存硬紅線 (> 50.0 GiB 立即熔斷)
VRAM_WARN_GIB: float = 45.0                # 單節點軟預警水位 (啟動靜態緩衝池非同步回收)
MAX_RECOVERY_BUDGET_MS: float = 95.0       # 原地災備回滾延遲上限 <= 95.0 ms
MAX_HISTORY_STEPS: int = 32                # 歷史快照容量上限 (32 步靜態環形深度)
NOMINAL_DRIFT_THRESHOLD: float = 0.08       # 狀態對齊幾何殘差標稱線 e <= 0.08
CRITICAL_DRIFT_THRESHOLD: float = 0.15      # 幾何殘差嚴重破裂警戒線 e > 0.15
RIGID_DAMPING_FACTOR: float = 1.35          # 輕微漂移時 1.35x 剛性幾何阻尼衰減
ROLLBACK_DAMPING_FACTOR: float = 2.0        # 原地回滾後 2.0x 安全阻尼
MAX_CONSECUTIVE_BREACHES: int = 3           # 連續嚴重殘差步數閾值 (觸發回滾)

class VaultVRAMMeltdownException(Exception):
    """顯存水位超標熔斷異常"""
    pass

class ReplayAttackDetectedException(Exception):
    """快照序號 Nonce 倒退或重複之重放攻擊異常"""
    pass

class VaultRollbackTimeoutException(Exception):
    """原地回滾超過車規 95ms 預算異常"""
    pass

@dataclass
class VaultSnapshotData:
    nonce: int
    timestamp_ms: float
    state_vector: List[float]
    vram_gb: float

@dataclass
class VaultStepRequest:
    step_id: int
    nonce: int
    timestamp_ms: float
    state_vector: List[float] = field(default_factory=lambda: [1.0] * 64)
    vram_gb: float = 42.0
    inj_e: float = 0.04

@dataclass
class VaultStepResponse:
    step_id: int
    nonce: int
    status: str            # "PASS", "VAULT_DAMPING", "IN_PLACE_ROLLBACK", "CIRCUIT_TRIP"
    action: str            # "NOMINAL_SNAPSHOT", "RIGID_DAMPING", "ROLLBACK_RESTORE", "MELTDOWN_INTERCEPT"
    damping_scalar: float  # 1.0, 1.35, or 2.0
    recovery_latency_ms: float
    zdr_verified: bool
    worm_receipt_id: str
    sha256_seal: str
    restored_vector: List[float] = field(default_factory=lambda: [0.0] * 64)
    error_message: Optional[str] = None
