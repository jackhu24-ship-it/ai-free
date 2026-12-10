from __future__ import annotations
import os
import sys
from pathlib import Path
from dag_orchestrator import CrossAppDAGOrchestrator, DAGStep
from event_bus import PhantomEventBus

def run_all_v4_tests() -> None:
    bus_file = Path("test_v4_event_bus.jsonl")
    if bus_file.exists():
        bus_file.unlink()
    bus = PhantomEventBus(queue_path=str(bus_file))
    orch = CrossAppDAGOrchestrator(event_bus=bus)

    trace = []
    res_ok = orch.execute_dag([
        DAGStep("extract_win_a", "HWND_EXCEL", lambda c: trace.append("A") or {"value": 42}, lambda c: trace.append("UNDO_A")),
        DAGStep("typeset_win_b", "HWND_DOC", lambda c: trace.append("B") or {"formatted": c["out_extract_win_a"]["value"]}, lambda c: trace.append("UNDO_B"), depends_on=["extract_win_a"]),
    ])
    assert res_ok["status"] == "COMMITTED" and trace == ["A", "B"]
    print("[PASS] Task 1: Cross-App DAG Multi-Window Commit")

    rb_trace = []
    def _fail(_c): raise RuntimeError("Escalation exhausted")
    res_rb = orch.execute_dag([
        DAGStep("s1", "HWND_A", lambda c: rb_trace.append("S1") or {}, lambda c: rb_trace.append("ROLLBACK_S1")),
        DAGStep("s2", "HWND_B", lambda c: rb_trace.append("S2") or {}, lambda c: rb_trace.append("ROLLBACK_S2"), depends_on=["s1"]),
        DAGStep("s3", "HWND_C", _fail, lambda c: rb_trace.append("ROLLBACK_S3"), depends_on=["s2"]),
    ])
    assert res_rb["status"] == "ROLLED_BACK" and res_rb["rolled_back_steps"] == ["s2", "s1"]
    print("[PASS] Task 2: Cross-App DAG Atomic Rollback Verified")

    received = []
    bus.subscribe("desktop.file_ready", lambda evt: received.append(evt["payload"]["target_module"]))
    bus.publish("desktop.file_ready", "mod_agent_desktop_ax_core", {"target_module": "mod_doc_typesetter"})
    assert received == ["mod_doc_typesetter"]
    print("[PASS] Task 3: Cross-Module Event Bus Dispatch")

    stress = orch.rust_bridge.run_chaos_stress(10_000)
    assert stress["total_nodes"] == 10_000 and stress["visible_nodes"] == 8_000 and stress["zdr_residual_bytes"] == 0
    print(f"[PASS] Task 4: Chaos Stress 10,000 Nodes ({stress['engine']}, {stress['parse_ms']}ms, ZDR residual=0B)")

    if bus_file.exists():
        os.remove(bus_file)
    print("[ ALL 4 V4 TASKS PASSED - PRODUCTION READY ]")

if __name__ == "__main__":
    try:
        run_all_v4_tests()
    except Exception as exc:
        print(f"[FAILED] {exc}", file=sys.stderr)
        sys.exit(1)
