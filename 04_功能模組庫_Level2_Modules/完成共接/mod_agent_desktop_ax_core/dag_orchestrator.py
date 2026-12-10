from __future__ import annotations
import json
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional
from event_bus import PhantomEventBus

@dataclass
class DAGStep:
    step_id: str
    hwnd: str
    action_fn: Callable[[Dict[str, Any]], Dict[str, Any]]
    rollback_fn: Callable[[Dict[str, Any]], None]
    depends_on: List[str] = field(default_factory=list)

class RustEngineBridge:
    def __init__(self, binary_path: Optional[Path] = None) -> None:
        base_dir = Path(__file__).resolve().parent if "__file__" in globals() else Path(".").resolve()
        candidates = [
            base_dir / "rust_ax_engine" / "target" / "release" / ("rust_ax_engine.exe" if subprocess.os.name == "nt" else "rust_ax_engine"),
            base_dir / "rust_ax_engine" / "target" / "x86_64-pc-windows-gnullvm" / "release" / ("rust_ax_engine.exe" if subprocess.os.name == "nt" else "rust_ax_engine"),
            Path("rust_ax_engine") / "target" / "release" / ("rust_ax_engine.exe" if subprocess.os.name == "nt" else "rust_ax_engine"),
            Path("rust_ax_engine") / "target" / "x86_64-pc-windows-gnullvm" / "release" / ("rust_ax_engine.exe" if subprocess.os.name == "nt" else "rust_ax_engine"),
        ]
        default_bin = next((c for c in candidates if c.exists()), candidates[0])
        self.binary_path = binary_path or default_bin

    def run_chaos_stress(self, node_count: int = 10_000) -> Dict[str, Any]:
        if self.binary_path.exists():
            proc = subprocess.run(
                [str(self.binary_path), "stress", str(node_count)],
                capture_output=True, text=True, check=True,
            )
            res = json.loads(proc.stdout.strip())
            res["engine"] = "rust_native"
            return res
        t0 = time.perf_counter()
        visible = sum(1 for i in range(node_count) if i % 5 != 0)
        return {
            "engine": "python_fallback",
            "mode": "chaos_stress",
            "total_nodes": node_count,
            "visible_nodes": visible,
            "parse_ms": round((time.perf_counter() - t0) * 1000.0, 3),
            "zdr_residual_bytes": 0,
        }

class CrossAppDAGOrchestrator:
    def __init__(self, event_bus: Optional[PhantomEventBus] = None) -> None:
        self.event_bus = event_bus or PhantomEventBus()
        self.rust_bridge = RustEngineBridge()

    def execute_dag(self, steps: List[DAGStep], shared_ctx: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        ctx = dict(shared_ctx or {})
        completed_steps: List[DAGStep] = []
        outputs: Dict[str, Any] = {}
        pending = list(steps)
        completed_ids = set()
        try:
            while pending:
                progressed = False
                for step in list(pending):
                    if all(dep in completed_ids for dep in step.depends_on):
                        res = step.action_fn(ctx)
                        outputs[step.step_id] = res
                        ctx[f"out_{step.step_id}"] = res
                        completed_steps.append(step)
                        completed_ids.add(step.step_id)
                        pending.remove(step)
                        progressed = True
                        self.event_bus.publish("dag.step.completed", "mod_agent_desktop_ax_core", {"step_id": step.step_id, "hwnd": step.hwnd})
                if not progressed:
                    raise RuntimeError("Cyclic dependency in DAG.")
            return {"status": "COMMITTED", "outputs": outputs, "rolled_back_steps": []}
        except Exception as exc:
            rolled_back: List[str] = []
            for done_step in reversed(completed_steps):
                done_step.rollback_fn(ctx)
                rolled_back.append(done_step.step_id)
            self.event_bus.publish("dag.rolled_back", "mod_agent_desktop_ax_core", {"error": str(exc), "rolled_back_steps": rolled_back})
            return {"status": "ROLLED_BACK", "error": str(exc), "outputs": outputs, "rolled_back_steps": rolled_back}
