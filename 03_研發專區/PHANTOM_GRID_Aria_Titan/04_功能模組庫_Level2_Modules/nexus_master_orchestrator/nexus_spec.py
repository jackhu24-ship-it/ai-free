# -*- coding: utf-8 -*-
"""
PHANToM Grid :: 第十一站 中央總裝編排大腦規格契約 (nexus_spec.py)
================================================================================
模組代號: PG-NEXUS-CORE (SPEC-13)
職責:
  1. 定義系統級中央總裝合約、跨模組封包結構與 ASIL-D 零腦裂狀態機
  2. 規範全系統 16.66ms 端到端主週期 (60 FPS) 與微秒級調度預算
  3. 定義 1.35x 全域動態平滑阻尼、85.0 Nm 扭矩碰撞過載、50GB 顯存硬熔斷
  4. 規範 32MB 跨模組共享記憶體與 ZDR 物理銷毀 (0.000000 MB)
================================================================================
"""
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Tuple
import time

class NexusStateMachine(Enum):
    STANDBY = "STANDBY"          # 冷開機與模組握手註冊
    INGRESS = "INGRESS"          # 感知流與時鐘同步數據採集
    COMPUTING = "COMPUTING"      # 雙流並行計算與共識裁決
    AUDIT_GATE = "AUDIT_GATE"    # 幾何防護、碰撞與顯存門禁審查
    DISPATCHED = "DISPATCHED"    # 具身指令下發與呈現
    ESTOP_TRIP = "ESTOP_TRIP"    # 碰撞過載、顯存超標或嚴重超時鎖死

@dataclass(frozen=True)
class NexusThresholds:
    NOMINAL_CYCLE_MS: float = 16.66        # 60 FPS 標稱週期 (ms)
    MAX_CYCLE_CEILING_MS: float = 20.0     # 掉幀超標門檻 (ms)
    P99_LATENCY_CEILING_MS: float = 5.0    # 標稱調度 P99 預算 (ms)
    MAX_PTP_SKEW_NS: float = 500.0         # 全域時鐘偏差上限 (ns)
    NOMINAL_TORQUE_NM: float = 45.0        # 標稱關節扭矩 (Nm)
    CRITICAL_TORQUE_LIMIT_NM: float = 85.0 # 碰撞過載抱閘門檻 (Nm)
    VRAM_LIMIT_GIB: float = 50.0           # 顯存熔斷紅線 (GiB)
    SHARED_BUFFER_LIMIT_MB: float = 32.0   # 跨模組交換顯存上限 (MB)
    DAMPING_FACTOR: float = 1.35           # 全域剛性幾何平滑阻尼

@dataclass
class SubsystemTelemetry:
    module_id: str
    status: str
    latency_ms: float = 0.0
    vram_gib: float = 0.0
    torque_nm: float = 0.0
    ptp_skew_ns: float = 0.0
    healthy: bool = True

@dataclass
class NexusFramePacket:
    frame_id: int
    timestamp_ns: int = field(default_factory=lambda: time.time_ns())
    subsystems: Dict[str, SubsystemTelemetry] = field(default_factory=dict)
    state: NexusStateMachine = NexusStateMachine.STANDBY
    active_damping: float = 1.0
    payload_size_mb: float = 0.0
    estop_tripped: bool = False
    estop_reason: Optional[str] = None
    zdr_scrubbed: bool = False

@dataclass
class NexusAuditResult:
    frame_id: int
    cycle_time_ms: float
    state: NexusStateMachine
    damping_ratio: float
    peak_vram_gib: float
    max_torque_nm: float
    estop_triggered: bool
    zdr_residue_mb: float
    receipt_token: str
