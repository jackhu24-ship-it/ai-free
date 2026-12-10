"""
PHANToM Grid - PG-MOD-EMBODIED-SYNAPSE: Dual-Brain Planner (System 2 & System 1)
Implements:
  - System 2 (1-5 Hz): Semantic sub-goal decomposition & World Model forward prediction y_hat(t)
  - System 1 (10-50 Hz): Diffusion Policy trajectory chunk generation with kinematic clamping
Pure ASCII Compliant.
"""
import time
import math
from typing import Dict, Any, List


class DualBrainPlanner:
    def __init__(self, dof: int = 7, chunk_horizon: int = 8):
        self.dof = dof
        self.chunk_horizon = chunk_horizon
        self.joint_limits_rad = (-2.8, 2.8)
        self.cached_subgoal_embedding: List[float] = [0.25] * dof

    def run_system2_world_model(
        self,
        task_instruction: str,
        current_joints: List[float],
        simulated_vlm_latency_ms: float = 45.0,
    ) -> Dict[str, Any]:
        """
        System 2 (Slow Cognitive Cortex): Parses instruction and predicts expected physical torque.
        Bypasses if latency exceeds 300ms budget to prevent control starvation.
        """
        if simulated_vlm_latency_ms > 300.0:
            # Timeout bypass: hold last safe subgoal embedding
            predicted_torque = sum(abs(q) for q in current_joints) * 3.5
            return {
                "status": "SYSTEM2_TIMEOUT_BYPASS",
                "subgoal_embedding": list(self.cached_subgoal_embedding),
                "predicted_torque_nm": round(predicted_torque, 4),
                "latency_ms": simulated_vlm_latency_ms,
            }

        # Deterministic semantic hash projection into joint sub-goal space
        seed = sum(ord(ch) for ch in task_instruction) % 100
        scale = 0.15 + (seed / 500.0)
        subgoal = [
            round(max(self.joint_limits_rad[0], min(self.joint_limits_rad[1], q + scale * math.sin(i + 1))), 4)
            for i, q in enumerate(current_joints)
        ]
        self.cached_subgoal_embedding = subgoal
        predicted_torque = sum(abs(g - q) * 18.0 for g, q in zip(subgoal, current_joints)) + 12.0

        return {
            "status": "SYSTEM2_NOMINAL",
            "subgoal_embedding": subgoal,
            "predicted_torque_nm": round(predicted_torque, 4),
            "latency_ms": simulated_vlm_latency_ms,
        }

    def run_system1_diffusion_policy(
        self,
        current_joints: List[float],
        subgoal_embedding: List[float],
        denoise_steps: int = 4,
    ) -> Dict[str, Any]:
        """
        System 1 (Fast Motor Cortex): Generates smooth K-step action chunks via iterative denoising
        and enforces kinematic joint limits.
        """
        t0 = time.perf_counter_ns()
        trajectory_chunks: List[List[float]] = []

        for step_k in range(1, self.chunk_horizon + 1):
            alpha = step_k / float(self.chunk_horizon)
            # Smooth cosine interpolation simulating denoised diffusion trajectory
            smooth_alpha = 0.5 * (1.0 - math.cos(math.pi * alpha))
            step_pose = []
            for q_cur, q_goal in zip(current_joints, subgoal_embedding):
                q_next = q_cur + smooth_alpha * (q_goal - q_cur)
                # Kinematic safety clamp
                q_clamped = max(self.joint_limits_rad[0], min(self.joint_limits_rad[1], q_next))
                step_pose.append(round(q_clamped, 4))
            trajectory_chunks.append(step_pose)

        t1 = time.perf_counter_ns()
        latency_ms = round((t1 - t0) / 1_000_000.0, 4)

        return {
            "status": "SYSTEM1_CHUNK_READY",
            "denoise_steps": denoise_steps,
            "chunk_horizon": self.chunk_horizon,
            "action_chunks": trajectory_chunks,
            "latency_ms": latency_ms,
        }
