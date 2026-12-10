# -*- coding: utf-8 -*-
"""
PG-MOD-11-DIST: 軌道 A 分布式叢集時鐘與狀態機同步器 (distributed_runner.py)
"""
from __future__ import annotations

import gc
import hashlib
import sys
import time
from typing import Any, Dict, List, Optional

if sys.stdout and hasattr(sys.stdout, 'encoding') and sys.stdout.encoding:
    if sys.stdout.encoding.lower() != 'utf-8':
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except Exception:
            pass

from distributed_spec import (
    CRITICAL_CLUSTER_TIMEOUT_MS,
    CRITICAL_DIST_SHM_MB,
    CRITICAL_NETWORK_RTT_MS,
    CRITICAL_PTP_OFFSET_NS,
    CRITICAL_QUORUM_SPLIT_RATIO,
    CRITICAL_UNCOMMITTED_LOGS,
    MAX_SAFE_DIST_SHM_MB,
    MAX_SAFE_NETWORK_RTT_MS,
    MAX_SAFE_PTP_OFFSET_NS,
    MAX_SAFE_UNCOMMITTED_LOGS,
    NOMINAL_CLUSTER_HEARTBEAT_MS,
    NOMINAL_QUORUM_RATIO,
    PTP_JITTER_DAMPING_FACTOR,
    ZDR_PASS1_BYTE,
    ZDR_PASS2_BYTE,
    ClusterSyncStepResult,
)


class DistributedClusterSynchronizerRunner:
    """
    IEEE 1588 PTP 亞微秒時鐘同步與輕量 Raft 狀態機複製運行器
    """
    def __init__(self, node_id: str = "node_master", total_cluster_nodes: int = 3):
        self.node_id = node_id
        self.total_cluster_nodes = total_cluster_nodes
        self.term = 1
        self.uncommitted_logs: List[Dict[str, Any]] = []
        self.committed_logs: List[Dict[str, Any]] = []
        self.is_isolated = False
        self.is_read_only = False
        self.dist_shm_buffer = bytearray(16 * 1024 * 1024)  # 16MB 緩衝區

    def _phase1_ingress(self, ptp_offset_ns: float, network_rtt_ms: float) -> Dict[str, Any]:
        damping_active = ptp_offset_ns > CRITICAL_PTP_OFFSET_NS
        rtt_backpressure = network_rtt_ms > CRITICAL_NETWORK_RTT_MS
        effective_damping = PTP_JITTER_DAMPING_FACTOR if damping_active else 1.0
        corrected_offset_ns = ptp_offset_ns / effective_damping if damping_active else ptp_offset_ns

        return {
            "ptp_offset_ns": ptp_offset_ns,
            "corrected_offset_ns": corrected_offset_ns,
            "damping_active": damping_active,
            "damping_factor": effective_damping,
            "network_rtt_ms": network_rtt_ms,
            "rtt_backpressure": rtt_backpressure,
            "healthy": ptp_offset_ns <= CRITICAL_PTP_OFFSET_NS and network_rtt_ms <= CRITICAL_NETWORK_RTT_MS,
        }

    def _phase2_staging(self, new_logs_count: int, shm_alloc_mb: float) -> Dict[str, Any]:
        for i in range(new_logs_count):
            self.uncommitted_logs.append({
                "index": len(self.uncommitted_logs) + len(self.committed_logs) + 1,
                "term": self.term,
                "data": f"sync_payload_{i}",
                "ts": time.time(),
            })

        log_queue_compacted = len(self.uncommitted_logs) > CRITICAL_UNCOMMITTED_LOGS
        shm_leak_defense = shm_alloc_mb > CRITICAL_DIST_SHM_MB

        if log_queue_compacted:
            compact_count = len(self.uncommitted_logs) - MAX_SAFE_UNCOMMITTED_LOGS
            self.committed_logs.extend(self.uncommitted_logs[:compact_count])
            self.uncommitted_logs = self.uncommitted_logs[compact_count:]

        return {
            "uncommitted_len": len(self.uncommitted_logs),
            "committed_len": len(self.committed_logs),
            "log_queue_compacted": log_queue_compacted,
            "shm_leak_defense": shm_leak_defense,
            "shm_alloc_mb": shm_alloc_mb,
        }

    def _phase3_compute(self, acked_nodes_count: int, heartbeat_elapsed_ms: float) -> Dict[str, Any]:
        quorum_ratio = acked_nodes_count / float(self.total_cluster_nodes)
        heartbeat_timeout = heartbeat_elapsed_ms > CRITICAL_CLUSTER_TIMEOUT_MS

        if quorum_ratio < CRITICAL_QUORUM_SPLIT_RATIO or heartbeat_timeout:
            self.is_isolated = True
            self.is_read_only = True
            return {
                "state": "QUORUM_LOST_ISOLATED",
                "quorum_ratio": quorum_ratio,
                "is_read_only": True,
                "heartbeat_timeout": heartbeat_timeout,
                "status": "CIRCUIT_BREAKER_ACTIVE",
            }

        committed_delta = len(self.uncommitted_logs)
        self.committed_logs.extend(self.uncommitted_logs)
        self.uncommitted_logs = []

        return {
            "state": "CONSENSUS_COMMITTED",
            "quorum_ratio": quorum_ratio,
            "is_read_only": False,
            "committed_delta": committed_delta,
            "status": "NORMAL_OPERATION",
        }

    def _phase4_governance(self, compute_res: Dict[str, Any]) -> Dict[str, Any]:
        token = hashlib.sha256(str(compute_res).encode("utf-8")).hexdigest()
        return {
            "audit_hash": token,
            "asil_d_intact": not self.is_isolated,
            "cluster_state": compute_res["state"],
        }

    def execute_partition_zdr_scrub(self) -> Dict[str, Any]:
        for i in range(len(self.dist_shm_buffer)):
            self.dist_shm_buffer[i] = ZDR_PASS1_BYTE
        for i in range(len(self.dist_shm_buffer)):
            self.dist_shm_buffer[i] = ZDR_PASS2_BYTE
        gc.collect()
        return {
            "status": "ZDR_SCRUB_SUCCESS",
            "shm_residual_bytes": sum(self.dist_shm_buffer),
            "passes": ["0xAA", "0x00"],
            "node_isolated": True,
        }

    def step(
        self,
        ptp_offset_ns: float,
        network_rtt_ms: float,
        new_logs: int,
        shm_mb: float,
        acked_nodes: int,
        heartbeat_elapsed_ms: float,
    ) -> ClusterSyncStepResult:
        p1 = self._phase1_ingress(ptp_offset_ns, network_rtt_ms)
        p2 = self._phase2_staging(new_logs, shm_mb)
        p3 = self._phase3_compute(acked_nodes, heartbeat_elapsed_ms)
        p4 = self._phase4_governance(p3)
        return ClusterSyncStepResult(phase1=p1, phase2=p2, phase3=p3, phase4=p4)
