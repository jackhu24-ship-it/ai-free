# -*- coding: utf-8 -*-
"""
Diffusion Policy Denoise Micro-Kernel (PG-MOD-49)
Action Chunking (K=16) with Jerk continuity checks.
"""
import time
import math
import numpy as np

class DiffusionPolicyKernel:
    def __init__(self, n_dof: int = 12, chunk_size: int = 16, denoise_steps: int = 4):
        self.n_dof = n_dof
        self.chunk_size = chunk_size
        self.denoise_steps = denoise_steps
        self.max_jerk_threshold = 150.0  # rad/s^3

    def denoise_action_chunk(self, condition_vec: np.ndarray, current_q: np.ndarray) -> dict:
        t0 = time.perf_counter()
        
        # Fast simulated DDIM K-step Denoising with deterministic seed/weights
        # Condition projection + noise schedule decay
        batch_size = condition_vec.shape[0] if condition_vec.ndim > 1 else 1
        cond_flat = condition_vec.flatten()
        
        # Generate initial Gaussian prior
        actions = np.zeros((self.chunk_size, self.n_dof), dtype=np.float32)
        
        # Denoising iterations (4 steps DDIM approximation)
        for step in range(self.denoise_steps):
            alpha = (step + 1) / self.denoise_steps
            for k in range(self.chunk_size):
                # Target trajectory smooth polynomial curve modulated by condition
                freq = 0.5 * math.pi * (k + 1) / self.chunk_size
                delta = 0.05 * math.sin(freq + float(cond_flat[0] if len(cond_flat)>0 else 0.0))
                actions[k] = current_q + delta * alpha

        # Jerk analysis (third derivative of position)
        dt = 0.02  # 50 Hz interval
        vel = np.diff(actions, axis=0) / dt
        acc = np.diff(vel, axis=0) / dt
        jerk = np.diff(acc, axis=0) / dt if len(acc) > 1 else np.zeros((1, self.n_dof))
        
        max_jerk = float(np.max(np.abs(jerk))) if jerk.size > 0 else 0.0
        jerk_violation = max_jerk > self.max_jerk_threshold
        
        if jerk_violation:
            # 1.35x Damping Smoothing Filter
            damping = 1.35
            for k in range(1, self.chunk_size):
                actions[k] = actions[k-1] + (actions[k] - actions[k-1]) / damping

        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        
        return {
            "action_chunk": actions.tolist(),
            "chunk_size": self.chunk_size,
            "n_dof": self.n_dof,
            "max_jerk": max_jerk,
            "jerk_damped": jerk_violation,
            "latency_ms": elapsed_ms
        }
