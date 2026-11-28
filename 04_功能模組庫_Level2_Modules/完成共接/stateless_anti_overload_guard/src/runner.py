import gc
import hashlib
import json
import time
import weakref
from pathlib import Path
from typing import Any, Dict, List
from src.engine.context_register_freezer import ContextRegisterFreezer
from src.kernels.hysteresis_overload_kernel import HysteresisOverloadKernel


class EphemeralBuffer(bytearray):
    """Ephemeral memory buffer supporting weakref for 3-Pass ZDR verification."""
    pass


class StatelessAntiOverloadRunner:
    """Track A: 4-Phase Stateless Closed-Loop State Machine (_phase1_ingress ~ _phase4_governance)."""

    def __init__(self, scratch_dir: Path) -> None:
        self.scratch_dir = Path(scratch_dir)
        self.freezer = ContextRegisterFreezer()
        self.kernel = HysteresisOverloadKernel()
        self._ephemeral_buf: EphemeralBuffer | None = None

    def _phase1_ingress(self, payload: Dict[str, Any]) -> dict:
        if not payload or "task_id" not in payload:
            raise ValueError("[INGRESS GATE] Missing task_id")
        self.scratch_dir.mkdir(parents=True, exist_ok=True)
        self._ephemeral_buf = EphemeralBuffer(json.dumps(payload, sort_keys=True).encode("utf-8"))
        return self.freezer.freeze_and_mount(
            prior_context=payload.get("prior_context", {}),
            requested_modules=payload.get("requested_modules", ["CORE_DEFAULT"]),
            is_deterministic_macro=bool(payload.get("is_deterministic_macro", False)),
        )

    def _phase2_staging(self, mount_info: dict) -> dict:
        return {"staged": True, "route": mount_info["route"], "mounted": mount_info["mounted_modules"]}

    def _phase3_compute(self, payload: Dict[str, Any]) -> dict:
        t0 = time.perf_counter_ns()
        verdict = self.kernel.tmr_vote_evaluate(
            vram_gb=float(payload.get("vram_gb", 12.0)),
            retry_loop=int(payload.get("retry_loop", 0)),
            raw_pressure=float(payload.get("raw_pressure", 0.30)),
        )
        latency_us = round((time.perf_counter_ns() - t0) / 1000.0, 3)
        verdict["latency_us"] = latency_us
        return verdict

    def _phase4_governance(self, task_id: str, compute_res: dict, audit_dir: Path) -> dict:
        distilled = {
            "damping_scalar": compute_res["damping_scalar"],
            "rebirth_triggered": compute_res["rebirth_triggered"],
            "fatigue_score": compute_res["fatigue_score"],
        }
        buf_ref = weakref.ref(self._ephemeral_buf) if self._ephemeral_buf is not None else None
        if self._ephemeral_buf is not None:
            for pat in (0xAA, 0x55, 0x00):
                for i in range(len(self._ephemeral_buf)):
                    self._ephemeral_buf[i] = pat
            self._ephemeral_buf = None
        self.freezer.purge_registers()
        gc.collect()
        if buf_ref is not None and buf_ref() is not None:
            raise RuntimeError("[ZDR VIOLATION] Ephemeral buffer survived 3-Pass wipe")

        sha = hashlib.sha256(json.dumps({"task_id": task_id, "distilled": distilled}, sort_keys=True).encode("utf-8")).hexdigest()
        audit_dir.mkdir(parents=True, exist_ok=True)
        receipt = {
            "module_id": "PG-MOD-49-STATELESS-ANTI-OVERLOAD",
            "task_id": task_id,
            "zdr_passes": ["0xAA", "0x55", "0x00"],
            "zdr_residual_mb": 0.00,
            "distilled_summary": distilled,
            "worm_sha256": sha,
        }
        (audit_dir / f"worm_{sha[:12]}.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
        return receipt

    def execute_cycle(self, payload: Dict[str, Any], audit_dir: Path) -> dict:
        m = self._phase1_ingress(payload)
        s = self._phase2_staging(m)
        c = self._phase3_compute(payload)
        r = self._phase4_governance(payload["task_id"], c, audit_dir)
        return {"staging": s, "compute": c, "receipt": r}
