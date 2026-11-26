# -*- coding: utf-8 -*-
"""
PG-MOD-11-DIST: 軌道 B 抽象規格契約與分布式常數 (distributed_spec.py)
Conforms to IEEE 1588 PTP and Raft Consensus Protocols.
"""
from __future__ import annotations

import enum
from dataclasses import dataclass, field
import time
from typing import Any, Dict, List, Optional

# 1. 規格軌常數宣告 (對齊 SPEC_11 表一)
MAX_SAFE_PTP_OFFSET_NS: float = 500.0
CRITICAL_PTP_OFFSET_NS: float = 2000.0
MAX_SAFE_NETWORK_RTT_MS: float = 1.0
CRITICAL_NETWORK_RTT_MS: float = 5.0
MAX_SAFE_UNCOMMITTED_LOGS: int = 32
CRITICAL_UNCOMMITTED_LOGS: int = 128
MAX_SAFE_DIST_SHM_MB: float = 64.0
CRITICAL_DIST_SHM_MB: float = 128.0
NOMINAL_QUORUM_RATIO: float = 0.667
CRITICAL_QUORUM_SPLIT_RATIO: float = 0.50
NOMINAL_CLUSTER_HEARTBEAT_MS: float = 50.0
CRITICAL_CLUSTER_TIMEOUT_MS: float = 150.0
PTP_JITTER_DAMPING_FACTOR: float = 1.25
ZDR_PASS1_BYTE: int = 0xAA
ZDR_PASS2_BYTE: int = 0x00


class ClusterSyncState(enum.Enum):
    """叢集狀態列舉"""
    CONSENSUS_COMMITTED = "CONSENSUS_COMMITTED"
    QUORUM_LOST_ISOLATED = "QUORUM_LOST_ISOLATED"
    SPLIT_BRAIN_EVICTED = "SPLIT_BRAIN_EVICTED"
    NOMINAL_SYNC = "NOMINAL_SYNC"


@dataclass
class ClusterSyncStepResult:
    """四階段步進結算資料契約"""
    phase1: Dict[str, Any]
    phase2: Dict[str, Any]
    phase3: Dict[str, Any]
    phase4: Dict[str, Any]
    timestamp: float = field(default_factory=time.time)
