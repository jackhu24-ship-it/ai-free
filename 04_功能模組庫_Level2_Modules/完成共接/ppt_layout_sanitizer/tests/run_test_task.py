"""Gate 2 Black-Box Stress & Chaos Test for PG-MOD-53-PPT-LAYOUT-SANITIZER."""
from __future__ import annotations

import sys
import tempfile
import time
from pathlib import Path

from pptx import Presentation
from pptx.enum.text import MSO_AUTO_SIZE
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.kernels.pptx_hygiene_kernel import PPTXIngressError, VRAMFuseTripped  # noqa: E402
from src.runner import PPTLayoutSanitizerRunner  # noqa: E402


def main() -> int:
    t0 = time.perf_counter()
    with tempfile.TemporaryDirectory() as td:
        td_p = Path(td)
        # 1. Golden 12-slide batch stress test with overlapping placeholders, ghosts & out-of-bounds boxes
        deck = td_p / "stress_12p.pptx"
        prs = Presentation()
        for i in range(12):
            slide = prs.slides.add_slide(prs.slide_layouts[1])
            slide.shapes.title.text = f"Slide {i + 1:02d} Sovereign Pitch"
            slide.shapes.title.left = Inches(0.05)  # Out of 80% safe zone
            slide.shapes.title.text_frame.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE
            for r in slide.shapes.title.text_frame.paragraphs[0].runs:
                r.font.size = Pt(20)
            if i % 3 == 0:
                slide.placeholders[1].text = ""  # Ghost frame
            else:
                slide.placeholders[1].text = f"Body point for slide {i + 1}"
                slide.placeholders[1].top = slide.shapes.title.top + Inches(0.1)  # Overlap
                for r in slide.placeholders[1].text_frame.paragraphs[0].runs:
                    r.font.size = Pt(12)
        prs.save(str(deck))

        runner = PPTLayoutSanitizerRunner(audit_dir=td_p / "audit", scratch_dir=td_p / "scratch")
        res = runner.run(deck, td_p / "clean_12p.pptx", current_vram_gb=4.2)
        post = res["compute"]["post_audit"]
        assert post["total_slides"] == 12
        assert post["placeholder_count"] == 0
        assert post["ghost_placeholder_count"] == 0
        assert post["autofit_trap_count"] == 0
        assert post["non_blank_layouts"] == 0
        assert post["font_violations"] == 0
        assert post["out_of_safe_zone_count"] == 0
        assert res["governance"]["zdr"]["residual_bytes"] == 0

        # 2. Chaos 1: VRAM >= 50GB E-STOP
        try:
            runner.run(deck, td_p / "fail_vram.pptx", current_vram_gb=51.0)
            raise AssertionError("Expected VRAMFuseTripped")
        except VRAMFuseTripped:
            pass

        # 3. Chaos 2: NaN VRAM reading
        try:
            runner.run(deck, td_p / "fail_nan.pptx", current_vram_gb=float("nan"))
            raise AssertionError("Expected PPTXIngressError")
        except PPTXIngressError:
            pass

        # 4. Chaos 3: Missing / wrong extension file
        try:
            runner.run(td_p / "missing.txt", td_p / "fail_ext.pptx")
            raise AssertionError("Expected PPTXIngressError")
        except PPTXIngressError:
            pass

    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    print(f"[PG-MOD-53 GATE-2 PASS] 12-slide batch + 3 chaos scenarios PASSED in {elapsed_ms:.1f}ms (ZDR=0.00MB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
