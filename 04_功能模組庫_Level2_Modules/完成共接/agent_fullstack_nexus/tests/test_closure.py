"""
PHANToM Grid - PG-MOD-61-AGENT-FULLSTACK-NEXUS
Step 3: Four Sovereign Hard-Gate Atomic Closure Verification Suite.
Pure ASCII Compliant per Section 3.4.24.
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from tests.test_langgraph_guardrails import test_langgraph_guardrails
from tests.test_mcp_protocol_isolation import test_mcp_protocol_isolation
from tests.test_realtime_damping_zdr import test_realtime_damping_zdr


def test_four_sovereign_gates_closure() -> None:
    test_langgraph_guardrails()
    test_mcp_protocol_isolation()
    test_realtime_damping_zdr()

    root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    for rel in (
        "README.md",
        "config/task_spec.yaml",
        "config/mcp_servers_registry.json",
        "docs/SPEC_AGENT_FULLSTACK.md",
        "docs/TABLE_01_DEFENSE_MATRIX.md",
        "diagrams/01_system_topology.mmd",
        "diagrams/02_lifecycle_sequence.mmd",
        "diagrams/03_state_transition.mmd",
        "diagrams/04_safety_boundaries.mmd",
        "src/kernels/Cargo.toml",
        "src/kernels/src/lib.rs",
        "src/kernels/src/physics_lora_sram.rs",
        "src/kernels/src/zdr_worm_guard.rs",
    ):
        with open(os.path.join(root, rel), "r", encoding="utf-8") as fh:
            assert fh.read().isascii(), f"Non-ASCII detected in {rel}"

    print("[ PG-MOD-61 STEP 3 FOUR SOVEREIGN GATES ATOMIC CLOSURE 100% PASS - ZDR 0.00MB ]")


if __name__ == "__main__":
    test_four_sovereign_gates_closure()
