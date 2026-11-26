"""
PHANToM Grid - PG-MOD-57-FDE-HYBRID-QNX-NEXUS
Pillar 2: Firebase AI Logic On-Device Edge First x Meta Muse Ember 1/3-Cost Work-Splitting Router.
Pure ASCII Compliant.
"""
from typing import Any, Dict, List


class HybridEmberWorkSplitter:
    """Splits agent tasks into 3 micro-ops at 1/3 cost and routes On-Device Edge first with Hybrid Fallback."""

    def __init__(self, confidence_floor: float = 0.90) -> None:
        self.confidence_floor = confidence_floor

    def route_and_split(self, task_id: str, metadata: Dict[str, Any]) -> Dict[str, Any]:
        on_device_conf = float(metadata.get("on_device_confidence", 0.97))
        baseline_tokens = int(metadata.get("baseline_tokens", 1200))
        ember_tokens = max(1, baseline_tokens // 3)
        subtasks: List[str] = [
            f"{task_id}:REASON_EXTRACT",
            f"{task_id}:CONNECT_MCP_TOOL",
            f"{task_id}:ACT_AND_PROVE",
        ]

        if on_device_conf >= self.confidence_floor:
            mode = "ON_DEVICE_EDGE_PRIMARY"
            fallback_triggered = False
        else:
            mode = "HYBRID_CLOUD_FALLBACK_ENGAGED"
            fallback_triggered = True

        return {
            "execution_mode": mode,
            "fallback_triggered": fallback_triggered,
            "on_device_confidence": round(on_device_conf, 4),
            "subtasks": subtasks,
            "baseline_tokens": baseline_tokens,
            "ember_split_tokens": ember_tokens,
            "cost_ratio": round(ember_tokens / float(baseline_tokens), 4),
            "cost_savings_pct": round((1.0 - ember_tokens / float(baseline_tokens)) * 100.0, 2),
        }
