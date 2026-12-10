import gc
import hashlib
import json
import weakref
from pathlib import Path
from typing import Any, Dict
from src.kernels.pyo3_zerocopy_bridge import PyO3ZeroCopyBridge


class EphemeralBuffer(bytearray):
    """Custom bytearray supporting weakref for 3-Pass ZDR validation."""
    pass


class SingularityPyO3Runner:
    """Track A: 4-Phase Zero-Copy Native Orchestrator."""

    def __init__(self, scratch_dir: Path) -> None:
        self.scratch_dir = Path(scratch_dir)
        self.bridge = PyO3ZeroCopyBridge()
        self._buf: EphemeralBuffer | None = None

    def run_zerocopy_cycle(self, task_id: str, payload_bytes: bytes, vram_gb: float, step_ratio: float, audit_dir: Path) -> Dict[str, Any]:
        self.scratch_dir.mkdir(parents=True, exist_ok=True)
        self._buf = EphemeralBuffer(payload_bytes)
        mv = memoryview(self._buf)

        compute_res = self.bridge.evaluate_batch_zerocopy(mv, vram_gb=vram_gb, step_ratio=step_ratio)
        mv.release()

        ref = weakref.ref(self._buf)
        residual = self.bridge.volatile_3pass_purge(self._buf)
        self._buf = None
        gc.collect()
        if ref() is not None or residual != 0.00:
            raise RuntimeError("[ZDR VIOLATION] Zero-copy buffer survived volatile 3-Pass wipe")

        canonical = json.dumps({"task_id": task_id, "backend": compute_res["backend"], "val": compute_res["stabilized_val"]}, sort_keys=True)
        sha = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        audit_dir.mkdir(parents=True, exist_ok=True)
        receipt = {
            "module_id": "PG-MOD-52-SINGULARITY-PYO3-CORE",
            "task_id": task_id,
            "zdr_passes": ["0xAA", "0x55", "0x00"],
            "zdr_residual_mb": 0.00,
            "compute": compute_res,
            "worm_sha256": sha,
        }
        (audit_dir / f"worm_{sha[:12]}.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
        return receipt
