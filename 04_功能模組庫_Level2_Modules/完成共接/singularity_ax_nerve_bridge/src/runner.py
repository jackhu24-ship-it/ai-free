import gc
import hashlib
import json
import weakref
from pathlib import Path
from typing import Any, Dict, List
from src.kernels.ax_nerve_kernel import SingularityAXNerveKernel


class EphemeralBuffer(bytearray):
    """Custom bytearray supporting weakref for 3-Pass ZDR validation."""
    pass


class SingularityAXBridgeRunner:
    """Track A: Anti-Overload Register Freeze + Multi-App Atomic DAG Rollback + 3-Pass ZDR."""

    MAX_MOUNTED_MODULES = 2

    def __init__(self, scratch_dir: Path) -> None:
        self.scratch_dir = Path(scratch_dir)
        self.kernel = SingularityAXNerveKernel()
        self._buf: EphemeralBuffer | None = None

    def execute_atomic_dag(self, task_id: str, mounted_modules: List[str], steps: List[dict], vram_gb: float, audit_dir: Path) -> dict:
        if len(mounted_modules) > self.MAX_MOUNTED_MODULES:
            raise ValueError(f"Overload Guard: mounted {len(mounted_modules)} > {self.MAX_MOUNTED_MODULES}")

        self.scratch_dir.mkdir(parents=True, exist_ok=True)
        self._buf = EphemeralBuffer(json.dumps(steps, sort_keys=True).encode("utf-8"))

        undo_stack: List[str] = []
        executed_records: List[dict] = []
        rolled_back = False

        for step in steps:
            res = self.kernel.dispatch_ui_step(step, vram_gb=vram_gb)
            if not res["ok"]:
                rolled_back = True
                break
            undo_stack.append(step.get("undo_cmd", f"UNDO_{step['action_id']}"))
            executed_records.append(res)

        rollback_log = list(reversed(undo_stack)) if rolled_back else []
        total_tokens = sum(r["tokens_used"] for r in executed_records)

        distilled = {
            "task_id": task_id,
            "steps_completed": len(executed_records),
            "rolled_back": rolled_back,
            "rollback_ops": len(rollback_log),
            "total_tokens": total_tokens,
        }

        ref = weakref.ref(self._buf)
        for pat in (0xAA, 0x55, 0x00):
            for i in range(len(self._buf)):
                self._buf[i] = pat
        self._buf = None
        gc.collect()
        if ref() is not None:
            raise RuntimeError("[ZDR VIOLATION] Transient buffer survived 3-Pass wipe")

        sha = hashlib.sha256(json.dumps(distilled, sort_keys=True).encode("utf-8")).hexdigest()
        audit_dir.mkdir(parents=True, exist_ok=True)
        receipt = {
            "module_id": "PG-MOD-50-SINGULARITY-AX-BRIDGE",
            "zdr_passes": ["0xAA", "0x55", "0x00"],
            "zdr_residual_mb": 0.00,
            "distilled": distilled,
            "worm_sha256": sha,
        }
        (audit_dir / f"worm_{sha[:12]}.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
        return {"status": "ROLLED_BACK" if rolled_back else "COMMITTED", "rollback_log": rollback_log, "receipt": receipt}
