"""
PHANToM Grid - PG-MOD-57-FDE-HYBRID-QNX-NEXUS
Pillar 3: GitLab Earned Autonomy Progressive Trust Scorer x CodeTinder Swipe Micro-Decision HITL Gate.
Pure ASCII Compliant.
"""
from typing import Any, Dict


class EarnedAutonomyCodeTinderEngine:
    """Graduates agent trust level via consecutive pass streaks and generates CodeTinder swipe cards."""

    LEVEL_NAMES = {
        1: "LEVEL_1_ASSISTED",
        2: "LEVEL_2_SUPERVISED",
        3: "LEVEL_3_EARNED_AUTONOMY",
        4: "LEVEL_4_HANDS_OFF",
    }

    def __init__(self) -> None:
        self.pass_streak = 0
        self.trust_level = 1

    def evaluate_trust_and_swipe(self, task_id: str, metadata: Dict[str, Any]) -> Dict[str, Any]:
        policy_breach = bool(metadata.get("inject_policy_breach", False))
        requires_hitl_swipe = bool(metadata.get("trigger_codetinder_swipe", False))
        swipe_decision = str(metadata.get("codetinder_swipe", "SWIPE_RIGHT_APPROVE"))

        if policy_breach:
            self.pass_streak = 0
            self.trust_level = 1
            return {
                "autonomy_level": self.LEVEL_NAMES[self.trust_level],
                "pass_streak": self.pass_streak,
                "status": "AUTONOMY_DEMOTED_TO_ASSISTED",
                "codetinder_card": {
                    "task_id": task_id,
                    "prompt": "Policy breach detected: review demotion",
                    "swipe_verdict": "SWIPE_LEFT_REJECT",
                },
                "damping_scalar": 1.35,
            }

        if requires_hitl_swipe:
            approved = swipe_decision == "SWIPE_RIGHT_APPROVE"
            return {
                "autonomy_level": self.LEVEL_NAMES[self.trust_level],
                "pass_streak": self.pass_streak,
                "status": "CODETINDER_SWIPE_APPROVED" if approved else "CODETINDER_SWIPE_REJECTED",
                "codetinder_card": {
                    "task_id": task_id,
                    "prompt": f"Approve 8% Sovereign action for {task_id}?",
                    "swipe_verdict": swipe_decision,
                },
                "damping_scalar": 1.0 if approved else 1.35,
            }

        self.pass_streak += 1
        if self.pass_streak >= 10:
            self.trust_level = 4
        elif self.pass_streak >= 6:
            self.trust_level = 3
        elif self.pass_streak >= 3:
            self.trust_level = 2
        else:
            self.trust_level = 1

        return {
            "autonomy_level": self.LEVEL_NAMES[self.trust_level],
            "pass_streak": self.pass_streak,
            "status": "EARNED_AUTONOMY_PROGRESSED",
            "codetinder_card": None,
            "damping_scalar": 1.0,
        }
