"""
PHANToM Grid - PG-MOD-66-AUTONOMOUS-TOOL-GENESIS
Capability Gap Detector.
Analyzes required tasks against active registry to identify missing tools.
Pure ASCII Compliant per Section 3.4.24.
"""
from typing import Dict, Any, List, Set

class CapabilityGapDetector:
    def __init__(self, registered_capabilities: Set[str] = None):
        self.registered_capabilities = registered_capabilities or {
            "harness_routing",
            "kicad_hil_sim",
            "foc_motor_ctrl",
            "b2b_ledger_eval",
            "skill_distillation"
        }

    def detect_gap(self, task_spec: Dict[str, Any]) -> Dict[str, Any]:
        required_capability = str(task_spec.get("required_capability", ""))
        if not required_capability:
            return {"gap_detected": False, "reason": "NO_CAPABILITY_SPECIFIED"}

        if required_capability in self.registered_capabilities:
            return {
                "gap_detected": False,
                "capability": required_capability,
                "status": "CAPABILITY_ACTIVE"
            }
        
        return {
            "gap_detected": True,
            "missing_capability": required_capability,
            "task_context": task_spec.get("context", {}),
            "suggested_tool_name": f"tool_{required_capability.lower()}"
        }

    def register_capability(self, capability_name: str) -> None:
        self.registered_capabilities.add(capability_name)
