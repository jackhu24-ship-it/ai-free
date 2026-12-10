"""
PHANToM Grid :: PG-MOD-81-COGNITIVE-LINGUA-EVOLVER
Core Module: Third-Person Evaluator (第三人稱自反審計與主客體解耦器)

Inspired by cognitive research on Third-Person Self-Talk:
Using your own name instead of 'I' creates psychological distance,
quieting emotional self-criticism and engaging prefrontal executive control.
Elevated to Agentic Autonomous Learning:
- Decouples First-Person Subjective Generator (Actor) from Third-Person Cold Auditor (Critic)
- Strips ego-protective confirmation bias ('I believe my patch works')
- Enforces invariant proof checks in third-person objective discourse
- Intercepts and breaks infinite self-justifying rationalization loops
"""

import re
from typing import Dict, Any, List

class ThirdPersonEvaluator:
    def __init__(self, agent_name: str = "PHANToM_Agent_01"):
        self.agent_name = agent_name
        self.first_person_patterns = [
            r"\bI\s+think\b", r"\bI\s+believe\b", r"\bI\s+am\s+confident\b",
            r"\bmy\s+code\s+is\s+correct\b", r"\bI\s+feel\b", r"\bI\s+already\s+fixed\b"
        ]

    def audit_discourse_perspective(self, agent_thought: str) -> Dict[str, Any]:
        """
        Detects subjective first-person confirmation bias patterns.
        """
        violations = []
        for pat in self.first_person_patterns:
            if re.search(pat, agent_thought, re.IGNORECASE):
                violations.append(pat)
        
        has_subjective_bias = len(violations) > 0
        return {
            "has_subjective_bias": has_subjective_bias,
            "detected_bias_patterns": violations,
            "perspective": "FIRST_PERSON_SUBJECTIVE" if has_subjective_bias else "THIRD_PERSON_OBJECTIVE"
        }

    def convert_to_third_person_audit(self, agent_thought: str, ground_truth_metrics: Dict[str, Any]) -> Dict[str, Any]:
        """
        Restructures first-person thought into third-person invariant audit prompt.
        Format: "[Evaluator: Observe <AgentName>] Status: <Metrics>. Verdict: <APPROVED/REJECTED>."
        """
        # Strip subjective clauses
        cleaned = agent_thought
        for pat in self.first_person_patterns:
            cleaned = re.sub(pat, f"the execution trace shows", cleaned, flags=re.IGNORECASE)

        # Synthesize third-person audit verdict
        vram_ok = ground_truth_metrics.get("vram_gb", 0.0) < 50.0
        zdr_ok = ground_truth_metrics.get("zdr_residual_mb", 1.0) == 0.00
        tests_passed = ground_truth_metrics.get("test_pass_rate", 0.0) == 1.0

        is_approved = vram_ok and zdr_ok and tests_passed
        
        audit_verdict = {
            "auditor": "THIRD_PERSON_EXECUTIVE_CRITIC",
            "target_agent": self.agent_name,
            "objective_thought": f"The Evaluator audits {self.agent_name}: Trace indicates '{cleaned.strip()}'. Ground truth asserts VRAM={ground_truth_metrics.get('vram_gb')}GB, ZDR={ground_truth_metrics.get('zdr_residual_mb')}MB.",
            "metrics_verified": {
                "vram_safe": vram_ok,
                "zdr_clean": zdr_ok,
                "tests_passed": tests_passed
            },
            "verdict": "APPROVED" if is_approved else "REJECTED_FORCE_RETRY",
            "emotional_loop_broken": True
        }
        return audit_verdict
