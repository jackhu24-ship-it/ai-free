"""
PHANToM Grid - PG-MOD-63-NEXUS-FIVE-PILLAR-FUSION
Pillar 2 & Pillar 3 Kernel: MCP 2026-07-28 1-to-1 Host Isolation + Sticky Local StateGraph Vigil Guard.
Pure ASCII Compliant.
"""
from typing import Any, Dict, Optional


class StickyVigilMcpKernel:
    """Enforces loop_count < 5, Sticky Local Brain Affinity with Confidentiality Override, and 1-to-1 MCP 85Nm Gate."""

    MAX_LOOPS = 5
    MAX_TORQUE_NM = 85.0
    DEPRECATED_MCP = {"sampling/createMessage", "roots/list"}

    def __init__(self) -> None:
        self._sticky_brain: Optional[str] = None

    def release_sticky_lock(self) -> None:
        self._sticky_brain = None

    def evaluate_state_and_mcp(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        loop_count = int(payload.get("loop_count", 1))
        confidential = bool(payload.get("contains_confidential_data", True))
        complexity = float(payload.get("complexity_score", 0.3))
        lock_session = bool(payload.get("lock_session", True))
        mcp_method = str(payload.get("mcp_method", "tools/call"))
        cross_snoop = bool(payload.get("attempt_cross_server_snoop", False))
        torque_nm = float(payload.get("torque_nm", 45.0))

        # 1. Pillar 3A: Deterministic StateGraph Loop Circuit Breaker
        if loop_count >= self.MAX_LOOPS:
            return {
                "gate_status": "STATEGRAPH_LOOP_CIRCUIT_BREAKER_HITL",
                "selected_brain": "HUMAN_GATE_INTERRUPT",
                "mcp_isolated": True,
                "damping_scalar": 1.35,
                "approved": False,
            }

        # 2. Pillar 3B: Session Sticky Lock + Confidentiality Override
        if self._sticky_brain is not None:
            if self._sticky_brain == "CLOUD_SYSTEM2" and confidential:
                self._sticky_brain = "LOCAL_OLLAMA_RUST"
                brain_reason = "CONFIDENTIAL_OVERRIDES_CLOUD_STICKY_LOCK"
            else:
                brain_reason = f"STICKY_LOCK_HELD:{self._sticky_brain}"
            chosen_brain = self._sticky_brain
        else:
            chosen_brain = "LOCAL_OLLAMA_RUST" if (confidential or complexity < 0.75) else "CLOUD_SYSTEM2"
            if lock_session:
                self._sticky_brain = chosen_brain
            brain_reason = "INITIAL_AFFINITY_LOCK"

        # 3. Pillar 2: MCP 2026-07-28 1-to-1 Host Isolation & 85.0 Nm Torque Gate
        if cross_snoop:
            return {
                "gate_status": "MCP_HOST_1TO1_SNOOP_BLOCKED",
                "selected_brain": chosen_brain,
                "brain_reason": brain_reason,
                "mcp_isolated": True,
                "jsonrpc_error": -32004,
                "damping_scalar": 1.35,
                "approved": False,
            }

        if mcp_method in self.DEPRECATED_MCP:
            return {
                "gate_status": "MCP_DEPRECATED_PRIMITIVE_BLOCKED",
                "selected_brain": chosen_brain,
                "brain_reason": brain_reason,
                "mcp_isolated": True,
                "jsonrpc_error": -32002,
                "damping_scalar": 1.35,
                "approved": False,
            }

        if abs(torque_nm) > self.MAX_TORQUE_NM:
            return {
                "gate_status": "MCP_TORQUE_85NM_HARD_GATE_VIOLATION",
                "selected_brain": chosen_brain,
                "brain_reason": brain_reason,
                "mcp_isolated": True,
                "jsonrpc_error": -32001,
                "damping_scalar": 1.35,
                "approved": False,
            }

        return {
            "gate_status": "STATE_AND_MCP_1TO1_VERIFIED",
            "selected_brain": chosen_brain,
            "brain_reason": brain_reason,
            "mcp_isolated": True,
            "committed_torque_nm": torque_nm,
            "damping_scalar": 1.0,
            "approved": True,
        }
