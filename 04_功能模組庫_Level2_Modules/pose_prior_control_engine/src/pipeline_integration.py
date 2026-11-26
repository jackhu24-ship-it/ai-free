# -*- coding: utf-8 -*-
# PHANToM Grid Non-Default CUDA Stream Zero-Blocking Pipeline Hook (Critic 33% Window)

import time
from typing import Dict, Any, List
from src.kernels.pose_prior_kernel import PoseAssetRecord, TriDomainTelemetryEnvelope
from src.engine.runner import PosePriorControlRunner


class DualStreamPoseHook:
    """Simulates Priority-0 Non-Default CUDA Stream handshake with Main DiT/VLA Pipeline."""

    def __init__(self):
        self.runner = PosePriorControlRunner()
        self.stream_priority = 0

    def hook_critic_33pct_window(
        self,
        main_pipeline_step: int,
        total_steps: int,
        record: PoseAssetRecord,
        requested_angles: List[str],
        occupant_hazard_score: float = 0.10,
        env: TriDomainTelemetryEnvelope = None,
    ) -> Dict[str, Any]:
        progress_pct = round((main_pipeline_step / max(1, total_steps)) * 100.0, 1)
        in_critic_window = (30.0 <= progress_pct <= 36.0)

        t0 = time.perf_counter()
        result = self.runner.execute(
            record=record,
            requested_angles=requested_angles,
            occupant_hazard_score=occupant_hazard_score,
            env=env,
        )
        # Non-blocking event synchronization overhead
        sync_overhead_ms = round((time.perf_counter() - t0) * 1000.0, 4)

        return {
            "main_pipeline_progress_pct": progress_pct,
            "critic_33pct_window_active": in_critic_window,
            "cuda_stream_priority": self.stream_priority,
            "wait_stream_sync_ms": sync_overhead_ms,
            "pose_engine_output": result,
        }
