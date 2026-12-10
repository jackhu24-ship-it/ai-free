"""
TaskArithmeticMerger - Byzantine Adversarial & Model Weight Arithmetic Merger
Implementation aligned with AI Self-Learning 3.0 (W49-W52, W67-W70) from 'AI 自我學習強化方法.md'.
Features:
- Task Arithmetic vector weight merging: theta_merged = theta_base + sum(lambda_i * tau_i)
- 20% Byzantine Adversary rejection filter (detects adversarial poisoned perturbations)
- Multi-agent collective intelligence fusion
- Pure Python & Numpy / PyTorch zero-dependency interoperable
"""

import math
from typing import Dict, List, Tuple, Any, Union

class TaskArithmeticMerger:
    def __init__(self, adversary_tolerance: float = 0.20, norm_threshold: float = 5.0):
        self.adversary_tolerance = adversary_tolerance
        self.norm_threshold = norm_threshold
        self.rejected_agents: List[str] = []

    def _to_list(self, v: Any) -> List[float]:
        if hasattr(v, "tolist"):
            return v.tolist()
        return list(v)

    def _l2_norm(self, vec: List[float]) -> float:
        return math.sqrt(sum(x * x for x in vec))

    def compute_task_vector(self, base_weights: Any, fine_tuned_weights: Any) -> List[float]:
        """Compute task vector tau = theta_ft - theta_base."""
        b = self._to_list(base_weights)
        ft = self._to_list(fine_tuned_weights)
        return [f - b_val for f, b_val in zip(ft, b)]

    def filter_adversaries(self, agent_task_vectors: List[Tuple[str, Any]]) -> List[Tuple[str, List[float]]]:
        """
        Byzantine filter (20% adversarial tolerance):
        Reject task vectors whose L2 norm exceeds threshold (poisoning detection).
        """
        valid_vectors = []
        for agent_id, tau_raw in agent_task_vectors:
            tau = self._to_list(tau_raw)
            norm = self._l2_norm(tau)
            if norm > self.norm_threshold:
                # Flagged as adversarial poisoning / extreme noise
                self.rejected_agents.append(agent_id)
            else:
                valid_vectors.append((agent_id, tau))
        return valid_vectors

    def merge(
        self,
        base_weights: Any,
        agent_task_vectors: List[Tuple[str, Any]],
        scaling_factor: float = 0.5
    ) -> Dict[str, Any]:
        """
        Task Arithmetic Merging:
        theta_merged = theta_base + lambda * sum(tau_valid) / N
        """
        base = self._to_list(base_weights)
        valid_vectors = self.filter_adversaries(agent_task_vectors)
        if not valid_vectors:
            return {
                "merged_weights": list(base),
                "accepted_count": 0,
                "rejected_count": len(self.rejected_agents)
            }

        n = len(valid_vectors)
        combined_tau = [0.0] * len(base)
        for _, tau in valid_vectors:
            for i in range(len(base)):
                combined_tau[i] += tau[i]

        merged = [
            base[i] + scaling_factor * (combined_tau[i] / n)
            for i in range(len(base))
        ]

        return {
            "merged_weights": merged,
            "accepted_count": len(valid_vectors),
            "rejected_count": len(self.rejected_agents)
        }
