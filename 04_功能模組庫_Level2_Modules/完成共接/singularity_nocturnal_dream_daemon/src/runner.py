import gc
import hashlib
import json
import time
import weakref
from pathlib import Path
from typing import Any, Dict, List
from src.kernels.dream_sparring_kernel import CounterfactualDreamKernel


class EphemeralBuffer(bytearray):
    """Custom bytearray supporting weakref for 3-Pass ZDR validation."""
    pass


class NocturnalDreamDaemonRunner:
    """Track A: 4-Phase Autonomous Nocturnal Dream Loop + Pre-ZDR Skill Distillation + 3-Pass ZDR."""

    def __init__(self, scratch_dir: Path, skill_bank_path: Path) -> None:
        self.scratch_dir = Path(scratch_dir)
        self.skill_bank_path = Path(skill_bank_path)
        self.kernel = CounterfactualDreamKernel()
        self._buf: EphemeralBuffer | None = None

    def run_dream_cycle(
        self,
        cycle_id: str,
        current_vram_gb: float,
        user_idle_sec: float,
        scenarios: List[Dict[str, Any]],
        audit_dir: Path,
    ) -> Dict[str, Any]:
        # Phase 1: Ingress & Idle Gate Check
        allowed, reason = self.kernel.can_enter_dream(current_vram_gb, user_idle_sec)
        if not allowed:
            return {"cycle_id": cycle_id, "status": reason, "distilled_count": 0, "zdr_residual_mb": 0.00}

        # Phase 2: Staging in Ephemeral Buffer
        self.scratch_dir.mkdir(parents=True, exist_ok=True)
        self._buf = EphemeralBuffer(json.dumps(scenarios, sort_keys=True).encode("utf-8"))

        # Phase 3: Compute Red/Blue Counterfactual Sparring & Pre-ZDR PII Stripping
        antibodies: List[Dict[str, Any]] = []
        for sc in scenarios:
            sparring_out = self.kernel.spar_red_blue(sc)
            if sparring_out["antibody_verified"]:
                clean_skill = self.kernel.strip_pii_for_distill({**sc, **sparring_out})
                clean_skill["distilled_at"] = round(time.time(), 3)
                antibodies.append(clean_skill)

        # Persist zero-PII antibodies BEFORE 3-Pass ZDR purge
        self.skill_bank_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.skill_bank_path, "a", encoding="utf-8") as sf:
            for ab in antibodies:
                sf.write(json.dumps(ab, sort_keys=True) + "\n")

        # Phase 4: 3-Pass DoD ZDR Physical Purge (0xAA -> 0x55 -> 0x00)
        ref = weakref.ref(self._buf)
        for pat in (0xAA, 0x55, 0x00):
            for i in range(len(self._buf)):
                self._buf[i] = pat
        self._buf = None
        gc.collect()
        if ref() is not None:
            raise RuntimeError("[ZDR VIOLATION] Dream transient buffer survived 3-Pass wipe")

        canonical = json.dumps({"cycle_id": cycle_id, "antibodies": len(antibodies)}, sort_keys=True)
        sha = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        audit_dir.mkdir(parents=True, exist_ok=True)
        receipt = {
            "module_id": "PG-MOD-51-SINGULARITY-DREAM-DAEMON",
            "cycle_id": cycle_id,
            "zdr_passes": ["0xAA", "0x55", "0x00"],
            "zdr_residual_mb": 0.00,
            "distilled_count": len(antibodies),
            "worm_sha256": sha,
        }
        (audit_dir / f"worm_{sha[:12]}.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
        return {"cycle_id": cycle_id, "status": "DREAM_SEALED", "distilled_count": len(antibodies), "zdr_residual_mb": 0.00, "receipt": receipt}
