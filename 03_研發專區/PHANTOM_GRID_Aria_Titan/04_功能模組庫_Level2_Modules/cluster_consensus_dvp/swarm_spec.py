# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Level 2 軌道 B: 分散式異質叢集共識協定規格 (swarm_spec.py)
模組代號: PG-MOD-07-SWARM-SPEC
依據 SPEC_07 四圖一表技術白皮書定義臨界常數與資料契約
"""
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional, Tuple

# 臨界邊界常數定義 (Threshold Constants)
MAX_PAYLOAD_BYTES: int = 64 * 1024         # 單節點通訊負載 <= 64 KB
MAX_VRAM_GIB: float = 50.0                 # 全域集體顯存硬紅線 (超標立即集群熔斷)
VRAM_WARN_GIB: float = 45.0                # 單卡軟預警水位 (啟動靜態緩衝池非同步回收)
NOMINAL_PING_MS: float = 5.0               # 標稱 NCCL 心跳延遲 <= 5.0 ms
MAX_PING_MS: float = 10.0                  # 臨界連通心跳門檻 > 10.0 ms (阻斷腦裂)
MIN_OVERLAP_RATIO: float = 85.0            # 通訊遮蔽率底線 Target >= 85%
NOMINAL_DRIFT_THRESHOLD: float = 0.08       # 跨卡對極殘差標稱線 e <= 0.08
CRITICAL_DRIFT_THRESHOLD: float = 0.15      # 跨卡對極殘差嚴重發散線 e > 0.15
RIGID_DAMPING_FACTOR: float = 1.35          # 全叢集 1.35x 剛性幾何阻尼衰減
MAX_CONSECUTIVE_BREACHES: int = 3           # 連續嚴重發散步數閾值 (觸發 Cluster Freeze)
BYZANTINE_DISCREPANCY_LIMIT: float = 0.10   # 跨節點殘差最大差距門檻 (超標判定拜占庭分叉)

@dataclass
class SwarmNodeState:
    """叢集單節點遙測與硬體狀態合約"""
    rank: int
    vram_gb: float
    local_residual_e: float
    ping_ms: float = 1.5

@dataclass
class SwarmStepRequest:
    step_id: int
    world_size: int
    node_states: List[SwarmNodeState]
    input_latents: List[float] = field(default_factory=lambda: [1.0] * 64)
    compute_cost_ms: float = 2.50
    comm_cost_ms: float = 2.10

@dataclass
class SwarmStepResponse:
    step_id: int
    status: str            # "PASS", "COLLECTIVE_DAMPING", "CLUSTER_FREEZE", "MELTDOWN", "BYZANTINE_ABORT"
    action: str            # "NOMINAL_DISPATCH", "BROADCAST_DAMP", "CLUSTER_FREEZE", "TRIP_BRAKE"
    damping_scalar: float  # 1.0, 1.35, or 2.5
    consensus_e: float
    overlap_ratio: float
    zdr_verified: bool
    dvp_receipt_id: str
    sha256_seal: str
    error_message: Optional[str] = None
