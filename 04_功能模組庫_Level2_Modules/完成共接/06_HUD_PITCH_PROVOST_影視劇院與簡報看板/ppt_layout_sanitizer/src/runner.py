"""Track A: 4-Phase State Machine Runner for PG-MOD-53-PPT-LAYOUT-SANITIZER."""
from __future__ import annotations

import shutil
import tempfile
from pathlib import Path
from typing import Any, Dict, Optional

from src.engine.layout_sanitizer import PPTXLayoutSanitizer, audit_presentation
from src.kernels.pptx_hygiene_kernel import (
    DAMPING_FACTOR,
    MAX_VRAM_GB,
    TITLE_SAFE_RATIO,
    assert_safe_path,
    check_vram_fuse,
    purge_zdr_3pass,
    sha256_file,
    write_worm_receipt,
)


class PPTLayoutSanitizerRunner:
    """Strict 4-Phase Closed-Loop Runner (Ingress -> Staging -> Compute -> Governance/ZDR)."""

    def __init__(
        self,
        audit_dir: Path | str,
        scratch_dir: Optional[Path | str] = None,
        max_vram_gb: float = MAX_VRAM_GB,
        skin: Optional[str] = None,
        allowed_root: Optional[Path | str] = None,
    ):
        self.audit_dir = Path(audit_dir)
        self.scratch_dir = Path(scratch_dir) if scratch_dir else Path(tempfile.mkdtemp(prefix="ppt53_zdr_"))
        self.max_vram_gb = max_vram_gb
        self.allowed_root = Path(allowed_root) if allowed_root else None
        self.sanitizer = PPTXLayoutSanitizer(safe_ratio=TITLE_SAFE_RATIO, damping=DAMPING_FACTOR, skin=skin)

    def _phase1_ingress(self, input_pptx: Path) -> Dict[str, Any]:
        return audit_presentation(input_pptx, safe_ratio=TITLE_SAFE_RATIO)

    def _phase2_staging(self, input_pptx: Path, current_vram_gb: float) -> Dict[str, Any]:
        check_vram_fuse(current_vram_gb, self.max_vram_gb)
        self.scratch_dir.mkdir(parents=True, exist_ok=True)
        staged_copy = self.scratch_dir / f"staged_{input_pptx.name}"
        shutil.copy2(input_pptx, staged_copy)
        return {
            "staged_path": staged_copy,
            "source_sha256": sha256_file(input_pptx),
            "vram_gb": current_vram_gb,
        }

    def _phase3_compute(self, staged_copy: Path, output_pptx: Path) -> Dict[str, Any]:
        res = self.sanitizer.sanitize(staged_copy, output_pptx)
        post = res["post_audit"]
        if post["placeholder_count"] != 0 or post["autofit_trap_count"] != 0:
            raise RuntimeError(f"Post-audit invariant violated: {post}")
        return res

    def _phase4_governance(self, summary: Dict[str, Any]) -> Dict[str, Any]:
        # Pre-ZDR zero-PII abstract rule distillation (before 3-Pass physical wipe)
        distilled_path = None
        if summary.get("healed_events", 0) > 0:
            self.audit_dir.mkdir(parents=True, exist_ok=True)
            dp = self.audit_dir / "distilled_skills_ss.jsonl"
            rule = {
                "module": "PG-MOD-53-PPT-LAYOUT-SANITIZER",
                "signature": "PPT53::LAYOUT_AND_WCAG_AUTOCORRECT",
                "healed_events": int(summary["healed_events"]),
                "action": "PURGE_PH_AND_1.35X_DAMP_AND_WCAG_LOCK",
            }
            import json
            with dp.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(rule) + "\n")
            distilled_path = str(dp)
        zdr = purge_zdr_3pass(self.scratch_dir)
        receipt = write_worm_receipt(self.audit_dir, {"summary": summary, "zdr": zdr})
        return {"zdr": zdr, "distilled_skills_path": distilled_path, **receipt}

    def run(self, input_pptx: Path | str, output_pptx: Path | str, current_vram_gb: float = 2.0) -> Dict[str, Any]:
        src = Path(input_pptx)
        dst = Path(output_pptx)
        if self.allowed_root is not None:
            assert_safe_path(src, self.allowed_root)
            assert_safe_path(dst, self.allowed_root)
        ingress = None
        compute = None
        try:
            ingress = self._phase1_ingress(src)
            staging = self._phase2_staging(src, current_vram_gb)
            compute = self._phase3_compute(staging["staged_path"], dst)
        finally:
            healed_events = 0
            if compute:
                healed_events = (
                    int(compute.get("purged_placeholders", 0))
                    + int(compute.get("damped_moves", 0))
                    + int(compute.get("wcag_contrast_fixes", 0))
                )
            gov = self._phase4_governance({
                "module_id": "PG-MOD-53-PPT-LAYOUT-SANITIZER",
                "input": src.name,
                "healed_events": healed_events,
                "ingress": ingress,
                "post_audit": compute["post_audit"] if compute else None,
            })
        return {
            "ingress": ingress,
            "compute": compute,
            "governance": gov,
        }
