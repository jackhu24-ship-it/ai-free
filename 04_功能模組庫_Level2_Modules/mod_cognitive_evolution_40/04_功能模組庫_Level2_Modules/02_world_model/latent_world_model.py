"""
LatentWorldModelPredictor - Latent Space State Transition & Counterfactual Simulator
Implementation aligned with AI Self-Learning 2.0 (W29-W31) from 'AI 自我學習強化方法.md'.
Features:
- Latent Space internal simulation (Rollout) without invoking physical sandbox
- Counterfactual reasoning ('What-If' evaluation)
- Zero-Dependency / Pure Python & Numpy implementation with PyTorch interoperability
- Phase 4 Zero-Data-Residual (ZDR) verification support
"""

import math
from typing import Dict, Any, List, Union

try:
    import numpy as np
except ImportError:
    np = None

class LatentWorldModelPredictor:
    def __init__(self, latent_dim: int = 64):
        self.latent_dim = latent_dim
        # Deterministic simulation projection weights
        self.transition_weights = [math.sin(i + 1) for i in range(latent_dim)]
        self.value_weights = [math.cos(i + 1) for i in range(latent_dim)]

    def _step(self, latent: List[float], action: List[float]) -> List[float]:
        """Compute latent transition: next_state = tanh(state + action * w)."""
        next_state = []
        for i in range(self.latent_dim):
            s = latent[i] if i < len(latent) else 0.0
            a = action[i] if i < len(action) else 0.0
            w = self.transition_weights[i]
            val = math.tanh(s + a * w)
            next_state.append(val)
        return next_state

    def _eval_value(self, state: List[float]) -> float:
        """Evaluate state value using value weights projection."""
        val = sum(s * w for s, w in zip(state, self.value_weights))
        return val

    def imagine_rollout(
        self,
        initial_latent: Union[List[float], Any],
        action_seq: List[Union[List[float], Any]]
    ) -> Dict[str, Any]:
        """
        Internal mental simulation: runs forward rollouts in latent space
        without triggering external sandbox computation.
        """
        if hasattr(initial_latent, "tolist"):
            curr_state = initial_latent.tolist()
            if isinstance(curr_state[0], list):
                curr_state = curr_state[0]
        else:
            curr_state = list(initial_latent)

        accumulated_value = 0.0
        trajectory = []

        for action in action_seq:
            act_list = action.tolist()[0] if hasattr(action, "tolist") and isinstance(action.tolist()[0], list) else (action.tolist() if hasattr(action, "tolist") else list(action))
            curr_state = self._step(curr_state, act_list)
            v = self._eval_value(curr_state)
            accumulated_value += v
            trajectory.append(list(curr_state))

        return {
            "final_latent": curr_state,
            "accumulated_value": accumulated_value,
            "steps": len(action_seq)
        }

    def counterfactual_eval(
        self,
        base_latent: Union[List[float], Any],
        action_a: Union[List[float], Any],
        action_b: Union[List[float], Any]
    ) -> Dict[str, Any]:
        """
        What-If Counterfactual comparison: evaluates outcome of action_a vs action_b.
        """
        res_a = self.imagine_rollout(base_latent, [action_a])
        res_b = self.imagine_rollout(base_latent, [action_b])

        val_a = res_a["accumulated_value"]
        val_b = res_b["accumulated_value"]
        chosen = "A" if val_a >= val_b else "B"

        return {
            "val_a": val_a,
            "val_b": val_b,
            "delta": abs(val_a - val_b),
            "chosen_branch": chosen
        }

    def zdr_scrub_tensor(self, tensor_or_list: Any) -> float:
        """Phase 4 ZDR physical zeroing."""
        if hasattr(tensor_or_list, "detach") and hasattr(tensor_or_list, "zero_"):
            tensor_or_list.detach().zero_()
            return float(tensor_or_list.abs().max().item())
        elif isinstance(tensor_or_list, list):
            for i in range(len(tensor_or_list)):
                tensor_or_list[i] = 0.0
            return 0.0
        return 0.0
