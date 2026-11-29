"""Gate 1 White-Box Closure Tests for PG-MOD-53-PPT-LAYOUT-SANITIZER."""
from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path

from pptx import Presentation
from pptx.enum.text import MSO_AUTO_SIZE
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.engine.layout_sanitizer import audit_presentation  # noqa: E402
from src.kernels.pptx_hygiene_kernel import PPTXIngressError, VRAMFuseTripped  # noqa: E402
from src.runner import PPTLayoutSanitizerRunner  # noqa: E402


def _make_dirty_deck(path: Path) -> None:
    """Create a realistic dirty .pptx with default placeholders, ghost empty frame, autofit trap, tiny fonts & overlap."""
    prs = Presentation()
    # Slide 1: Title + Content with tiny fonts & autofit shrink trap
    s1 = prs.slides.add_slide(prs.slide_layouts[1])
    s1.shapes.title.text = "Legacy Template Title"
    s1.shapes.title.text_frame.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE
    for r in s1.shapes.title.text_frame.paragraphs[0].runs:
        r.font.size = Pt(24)  # Violation: < 40pt

    body = s1.placeholders[1]
    body.text = "Legacy body bullet text"
    body.text_frame.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE
    for r in body.text_frame.paragraphs[0].runs:
        r.font.size = Pt(11)  # Violation: < 18pt
    # Force overlap with title
    body.top = s1.shapes.title.top + Inches(0.2)

    # Slide 2: Title & Ghost Empty Placeholder (user hit Delete on body text)
    s2 = prs.slides.add_slide(prs.slide_layouts[1])
    s2.shapes.title.text = "Slide With Ghost Frame"
    s2.placeholders[1].text = ""  # Ghost empty placeholder!

    prs.save(str(path))


class TestPPTLayoutSanitizerClosure(unittest.TestCase):
    def test1_full_sanitization_purges_placeholders_ghosts_autofit_and_damps_overlaps(self):
        with tempfile.TemporaryDirectory() as td:
            td_p = Path(td)
            dirty = td_p / "dirty.pptx"
            clean = td_p / "clean.pptx"
            _make_dirty_deck(dirty)

            pre = audit_presentation(dirty)
            self.assertGreaterEqual(pre["placeholder_count"], 4)
            self.assertGreaterEqual(pre["ghost_placeholder_count"], 1)
            self.assertGreaterEqual(pre["autofit_trap_count"], 2)
            self.assertGreaterEqual(pre["font_violations"], 2)

            runner = PPTLayoutSanitizerRunner(audit_dir=td_p / "audit", scratch_dir=td_p / "scratch")
            res = runner.run(dirty, clean, current_vram_gb=3.5)

            post = res["compute"]["post_audit"]
            self.assertEqual(post["placeholder_count"], 0)
            self.assertEqual(post["ghost_placeholder_count"], 0)
            self.assertEqual(post["autofit_trap_count"], 0)
            self.assertEqual(post["non_blank_layouts"], 0)
            self.assertEqual(post["font_violations"], 0)
            self.assertGreaterEqual(res["compute"]["damped_moves"], 1)
            self.assertEqual(res["governance"]["zdr"]["residual_bytes"], 0)
            self.assertEqual(res["governance"]["zdr"]["status"], "ZDR_VERIFIED")
            self.assertTrue(res["governance"]["worm_signature"].startswith("WORM-PPT53-"))

            # Verify legacy text was preserved in independent textboxes
            prs_out = Presentation(str(clean))
            s1_texts = [sh.text_frame.text for sh in prs_out.slides[0].shapes if sh.has_text_frame]
            self.assertIn("Legacy Template Title", s1_texts)
            self.assertIn("Legacy body bullet text", s1_texts)

    def test2_vram_50gb_fuse_trips_and_still_purges_zdr(self):
        with tempfile.TemporaryDirectory() as td:
            td_p = Path(td)
            dirty = td_p / "dirty.pptx"
            _make_dirty_deck(dirty)
            runner = PPTLayoutSanitizerRunner(audit_dir=td_p / "audit", scratch_dir=td_p / "scratch")
            with self.assertRaises(VRAMFuseTripped):
                runner.run(dirty, td_p / "out.pptx", current_vram_gb=50.5)
            # Scratch must still be 0 bytes after fault
            self.assertEqual(list((td_p / "scratch").rglob("*")) if (td_p / "scratch").exists() else [], [])

    def test3_invalid_file_rejected_fail_closed(self):
        with tempfile.TemporaryDirectory() as td:
            td_p = Path(td)
            bad = td_p / "corrupt.pptx"
            bad.write_bytes(b"NOT_A_ZIP_FILE")
            runner = PPTLayoutSanitizerRunner(audit_dir=td_p / "audit", scratch_dir=td_p / "scratch")
            with self.assertRaises(PPTXIngressError):
                runner.run(bad, td_p / "out.pptx")

    def test4_font_below_18pt_detected_and_enforced(self):
        with tempfile.TemporaryDirectory() as td:
            td_p = Path(td)
            tiny = td_p / "tiny.pptx"
            clean = td_p / "tiny_clean.pptx"
            prs = Presentation()
            s = prs.slides.add_slide(prs.slide_layouts[6])
            tb = s.shapes.add_textbox(Inches(1.5), Inches(1.5), Inches(5.0), Inches(1.5))
            r = tb.text_frame.paragraphs[0].add_run()
            r.text = "Micro text violation"
            r.font.size = Pt(10)
            prs.save(str(tiny))

            pre = audit_presentation(tiny)
            self.assertGreaterEqual(pre["font_violations"], 1)
            runner = PPTLayoutSanitizerRunner(audit_dir=td_p / "audit", scratch_dir=td_p / "scratch")
            res = runner.run(tiny, clean, current_vram_gb=1.0)
            self.assertEqual(res["compute"]["post_audit"]["font_violations"], 0)
            prs_out = Presentation(str(clean))
            out_pt = prs_out.slides[0].shapes[0].text_frame.paragraphs[0].runs[0].font.size.pt
            self.assertGreaterEqual(out_pt, 18.0)

    def test5_ep02_left_alignment_vertical_distribution_and_font_lock(self):
        with tempfile.TemporaryDirectory() as td:
            td_p = Path(td)
            messy = td_p / "ep02_messy.pptx"
            clean = td_p / "ep02_clean.pptx"
            prs = Presentation()
            s = prs.slides.add_slide(prs.slide_layouts[6])
            # 4 misaligned boxes with uneven vertical spacing
            coords = [
                (Inches(1.2), Inches(1.0), Inches(5.0), Inches(0.8), "Item 1"),
                (Inches(1.9), Inches(2.0), Inches(5.0), Inches(0.8), "Item 2"),
                (Inches(1.5), Inches(3.8), Inches(5.0), Inches(0.8), "Item 3"),
                (Inches(2.1), Inches(5.2), Inches(5.0), Inches(0.8), "Item 4"),
            ]
            for lx, ty, w, h, txt in coords:
                tb = s.shapes.add_textbox(lx, ty, w, h)
                r = tb.text_frame.paragraphs[0].add_run()
                r.text = txt
                r.font.size = Pt(20)
            prs.save(str(messy))

            runner = PPTLayoutSanitizerRunner(audit_dir=td_p / "audit", scratch_dir=td_p / "scratch")
            res = runner.run(messy, clean, current_vram_gb=1.5)
            self.assertGreaterEqual(res["compute"]["left_aligned_count"], 3)
            self.assertGreaterEqual(res["compute"]["v_distributed_count"], 1)

            prs_out = Presentation(str(clean))
            shapes = sorted(prs_out.slides[0].shapes, key=lambda sh: sh.top)
            lefts = {int(sh.left) for sh in shapes}
            self.assertEqual(len(lefts), 1, f"All boxes must align flush-left, got {lefts}")
            gaps = [int(shapes[i + 1].top) - int(shapes[i].top + shapes[i].height) for i in range(len(shapes) - 1)]
            self.assertLessEqual(max(gaps) - min(gaps), 2, f"Vertical gaps must be equal, got {gaps}")
            for sh in shapes:
                self.assertEqual(sh.text_frame.paragraphs[0].runs[0].font.name, "Microsoft JhengHei")

    def test6_ep03_master_safe_guides_whitespace_and_node_cap(self):
        from pptx.util import Cm
        with tempfile.TemporaryDirectory() as td:
            td_p = Path(td)
            widescreen = td_p / "ep03_16x9.pptx"
            clean = td_p / "ep03_clean.pptx"
            prs = Presentation()
            prs.slide_width = Cm(33.867)
            prs.slide_height = Cm(19.05)
            s = prs.slides.add_slide(prs.slide_layouts[6])
            tb = s.shapes.add_textbox(Cm(4.0), Cm(3.0), Cm(20.0), Cm(3.0))
            r = tb.text_frame.paragraphs[0].add_run()
            r.text = "Broadcast Safe 16:9 Slide"
            r.font.size = Pt(42)
            prs.save(str(widescreen))

            runner = PPTLayoutSanitizerRunner(audit_dir=td_p / "audit", scratch_dir=td_p / "scratch")
            res = runner.run(widescreen, clean, current_vram_gb=1.8)
            comp = res["compute"]
            self.assertEqual(comp["master_guides_locked"], 4)
            self.assertEqual(comp["post_audit"]["master_guides_count"], 4)
            v_offsets = sorted(g["offset_cm"] for g in comp["master_guides"] if g["orient"] == "vert")
            h_offsets = sorted(g["offset_cm"] for g in comp["master_guides"] if g["orient"] == "horz")
            self.assertEqual(v_offsets, [-13.55, 13.55])
            self.assertEqual(h_offsets, [-7.62, 7.62])
            self.assertTrue(comp["slide_density_audits"][0]["whitespace_ok"])
            self.assertTrue(comp["slide_density_audits"][0]["node_cap_ok"])

    def test7_ep04_wcag_contrast_auto_heal_and_theme_skin(self):
        from pptx.dml.color import RGBColor
        from src.kernels.pptx_hygiene_kernel import wcag_contrast_ratio
        with tempfile.TemporaryDirectory() as td:
            td_p = Path(td)
            low_c = td_p / "ep04_low_contrast.pptx"
            clean = td_p / "ep04_clean.pptx"
            prs = Presentation()
            s = prs.slides.add_slide(prs.slide_layouts[6])
            tb = s.shapes.add_textbox(Inches(1.5), Inches(1.5), Inches(6.0), Inches(1.5))
            r = tb.text_frame.paragraphs[0].add_run()
            r.text = "Unreadable Light Gray Text"
            r.font.size = Pt(22)
            r.font.color.rgb = RGBColor(0xCC, 0xCC, 0xCC)  # Contrast ~1.5:1 on F8F7F4
            prs.save(str(low_c))

            runner = PPTLayoutSanitizerRunner(
                audit_dir=td_p / "audit", scratch_dir=td_p / "scratch", skin="swiss_editorial"
            )
            res = runner.run(low_c, clean, current_vram_gb=2.0)
            self.assertGreaterEqual(res["compute"]["wcag_contrast_fixes"], 1)
            self.assertEqual(res["compute"]["skin_applied"], "swiss_editorial")

            prs_out = Presentation(str(clean))
            out_rgb = str(prs_out.slides[0].shapes[0].text_frame.paragraphs[0].runs[0].font.color.rgb)
            self.assertEqual(out_rgb, "111111")
            self.assertGreaterEqual(wcag_contrast_ratio(out_rgb, "F8F7F4"), 4.5)

    def test8_ep05_three_box_macro_compression_and_slide_synthesis(self):
        from src.engine.layout_sanitizer import build_three_box_macro_deck
        from src.kernels.pptx_hygiene_kernel import compress_macro_topology

        # Part A: Compress 6-node spaghetti diagram into 3 macro boxes
        nodes = [
            {"node_id": "in1", "tier": "input", "label": "Sensor Ingress", "font_pt": 22.0},
            {"node_id": "core1", "tier": "core", "label": "PHANToM Core", "font_pt": 24.0},
            {"node_id": "out1", "tier": "output", "label": "WORM Seal", "font_pt": 22.0},
            {"node_id": "sub1", "tier": "sub_detail", "label": "Sub A", "font_pt": 11.0},
            {"node_id": "sub2", "tier": "sub_detail", "label": "Sub B", "font_pt": 11.0},
            {"node_id": "sub3", "tier": "sub_detail", "label": "Sub C", "font_pt": 11.0},
        ]
        edges = [
            {"src_id": "in1", "dst_id": "core1", "label": "Zero-Copy DMA Stream", "routing": "diagonal_cross"},
            {"src_id": "core1", "dst_id": "out1", "label": "3-Pass ZDR Audit Seal", "routing": "orthogonal_lr"},
        ]
        comp = compress_macro_topology(nodes, edges)
        self.assertEqual(comp["final_node_count"], 3)
        self.assertTrue(all(e["routing"] == "orthogonal_lr" for e in comp["edges"]))
        self.assertTrue(all(len(e["label"]) <= 10 for e in comp["edges"]))

        # Part B: Synthesize real 16:9 Three-Box Macro .pptx slide
        with tempfile.TemporaryDirectory() as td:
            out_pptx = Path(td) / "ep05_three_box.pptx"
            res = build_three_box_macro_deck(
                out_pptx,
                "Three-Box Macro Architecture",
                [
                    {"title": "01 Ingress", "body": "Sensor & CAN-FD"},
                    {"title": "02 Core Engine", "body": "ASIL-D <=1.85us"},
                    {"title": "03 Output", "body": "3-Pass ZDR 0.00MB"},
                ],
                edge_labels=["DMA Flow", "WORM Seal"],
                skin="swiss_editorial",
            )
            post = res["post_audit"]
            self.assertEqual(post["placeholder_count"], 0)
            self.assertEqual(post["autofit_trap_count"], 0)
            self.assertEqual(post["font_violations"], 0)
            self.assertEqual(post["out_of_safe_zone_count"], 0)
            self.assertEqual(post["master_guides_count"], 4)

    def test9_ep06_hero_kpi_and_symmetric_dual_comparison_deck(self):
        from src.engine.layout_sanitizer import build_dual_comparison_deck
        from src.kernels.pptx_hygiene_kernel import align_dual_comparison_cards

        # Part A: Kernel symmetry + Hero KPI >=44pt + single-side accent heal
        healed = align_dual_comparison_cards(
            {"kpi_font_pt": 24.0, "label_font_pt": 14.0, "has_accent": True, "x_norm": 0.12, "y_norm": 0.25, "w_norm": 0.36, "h_norm": 0.50},
            {"kpi_font_pt": 28.0, "label_font_pt": 18.0, "has_accent": True, "x_norm": 0.49, "y_norm": 0.29, "w_norm": 0.38, "h_norm": 0.46},
        )
        self.assertGreaterEqual(healed["left"]["kpi_font_pt"], 44.0)
        self.assertGreaterEqual(healed["right"]["kpi_font_pt"], 44.0)
        self.assertFalse(healed["left"]["has_accent"])
        self.assertTrue(healed["right"]["has_accent"])
        self.assertEqual(healed["left"]["h_norm"], healed["right"]["h_norm"])

        # Part B: Real 16:9 Symmetric Dual-Column .pptx slide
        with tempfile.TemporaryDirectory() as td:
            out_pptx = Path(td) / "ep06_dual_compare.pptx"
            res = build_dual_comparison_deck(
                out_pptx,
                "As-Is vs. PHANToM Grid Latency",
                {"heading": "Legacy Baseline", "kpi": "> 15 ms", "label": "Manual workflow with drift risk"},
                {"heading": "PHANToM Kernel", "kpi": "0.42 us", "label": "Zero-copy SRAM deterministic guard"},
                skin="swiss_editorial",
            )
            post = res["post_audit"]
            self.assertEqual(post["placeholder_count"], 0)
            self.assertEqual(post["autofit_trap_count"], 0)
            self.assertEqual(post["font_violations"], 0)
            self.assertEqual(post["out_of_safe_zone_count"], 0)
            self.assertEqual(post["master_guides_count"], 4)

    def test10_ep07_fullbleed_16x9_fill_crop_and_gradient_scrim_cover(self):
        from PIL import Image
        from src.engine.layout_sanitizer import build_fullbleed_cover_deck
        from src.kernels.pptx_hygiene_kernel import audit_fullbleed_scrim

        # Part A: Kernel distortion & scrim auto-heal
        healed = audit_fullbleed_scrim(1.25, 0.92, 0.20, 0.50, 2.1)
        self.assertEqual(healed["scale_x"], healed["scale_y"])
        self.assertGreaterEqual(healed["scrim_copy_opacity"], 0.75)
        self.assertEqual(healed["scrim_subject_opacity"], 0.0)
        self.assertGreaterEqual(healed["effective_contrast"], 4.5)

        # Part B: Real 4:3 image -> 16:9 zero-distortion fill-crop + directional scrim .pptx cover
        with tempfile.TemporaryDirectory() as td:
            td_p = Path(td)
            src_img = td_p / "photo_4x3.png"
            Image.new("RGB", (1200, 900), (30, 80, 140)).save(str(src_img))
            out_pptx = td_p / "ep07_cover.pptx"
            res = build_fullbleed_cover_deck(
                out_pptx,
                src_img,
                "PHANToM Grid Sovereign Cover",
                "Zero-Distortion 16:9 Fill-Crop & Directional Scrim",
            )
            post = res["post_audit"]
            self.assertEqual(post["placeholder_count"], 0)
            self.assertEqual(post["autofit_trap_count"], 0)
            self.assertEqual(post["font_violations"], 0)
            self.assertEqual(post["out_of_safe_zone_count"], 0)
            self.assertEqual(post["master_guides_count"], 4)
            prs_out = Presentation(str(out_pptx))
            self.assertEqual(len(prs_out.slides[0].shapes), 3)

    def test11_ep08_morph_transition_xml_double_bang_anchor_and_225s_pacing(self):
        from src.engine.layout_sanitizer import assign_morph_anchor, inject_morph_transition
        from src.kernels.pptx_hygiene_kernel import optimize_morph_and_pacing

        # Part A: Kernel 225s pitch pacing + animation whitelist + !! anchor auto-heal
        timeline = [
            {"slide_index": 1, "transition_type": "morph", "duration_sec": 2.00, "animation_style": "bounce", "anchor_tag": "HeroCube", "allocated_speech_sec": 65.0},
            {"slide_index": 2, "transition_type": "morph", "duration_sec": 1.80, "animation_style": "spin", "anchor_tag": "!!CoreEngine", "allocated_speech_sec": 110.0},
            {"slide_index": 3, "transition_type": "morph", "duration_sec": 0.60, "animation_style": "fade", "anchor_tag": "!!MetricCard", "allocated_speech_sec": 90.0},
        ]
        opt = optimize_morph_and_pacing(timeline)
        self.assertLessEqual(opt["final_pitch_sec"], 225.0)
        self.assertGreaterEqual(opt["buffer_sec"], 15.0)
        self.assertEqual(opt["slides"][0]["anchor_tag"], "!!HeroCube")
        self.assertEqual(opt["slides"][0]["duration_sec"], 0.60)
        self.assertEqual(opt["slides"][0]["animation_style"], "fade")

        # Part B: Real .pptx Morph XML + !!HeroCard pairing surviving save & reload
        with tempfile.TemporaryDirectory() as td:
            morph_pptx = Path(td) / "ep08_morph.pptx"
            prs = Presentation()
            s1 = prs.slides.add_slide(prs.slide_layouts[6])
            tb1 = s1.shapes.add_textbox(Inches(1.5), Inches(1.5), Inches(4.0), Inches(1.2))
            tb1.text_frame.paragraphs[0].add_run().text = "Morph Start"
            assign_morph_anchor(tb1, "HeroCard")

            s2 = prs.slides.add_slide(prs.slide_layouts[6])
            tb2 = s2.shapes.add_textbox(Inches(3.0), Inches(2.5), Inches(5.0), Inches(1.5))
            tb2.text_frame.paragraphs[0].add_run().text = "Morph End"
            assign_morph_anchor(tb2, "HeroCard")
            dur_ms = inject_morph_transition(s2, duration_sec=2.00)  # Clamped to 600ms
            self.assertEqual(dur_ms, 600)
            prs.save(str(morph_pptx))

            post = audit_presentation(morph_pptx)
            self.assertEqual(post["morph_transitions_count"], 1)
            prs_out = Presentation(str(morph_pptx))
            self.assertEqual(prs_out.slides[0].shapes[0].name, "!!HeroCard")
            self.assertEqual(prs_out.slides[1].shapes[0].name, "!!HeroCard")

    def test12_auto09_iso26262_asil_d_gate_and_pptx_compliance_chrome(self):
        from src.engine.layout_sanitizer import build_dual_comparison_deck, stamp_automotive_compliance_chrome
        from src.kernels.pptx_hygiene_kernel import verify_automotive_asil_d

        # Part A: ISO 26262 ASIL-D FMEDA + RTM + ASPICE gate PASS & fail-closed rejection
        ok_res = verify_automotive_asil_d([
            {
                "slide_id": "S01",
                "asil_level": "ASIL-D",
                "req_trace_id": "REQ-DBW-042",
                "baseline_frozen": True,
                "has_three_role_signoff": True,
                "spfm_percent": 99.4,
                "lfm_percent": 92.1,
                "pmhf_fit": 6.2,
                "safe_state_defined": True,
            }
        ])
        self.assertTrue(ok_res["passed"])

        bad_res = verify_automotive_asil_d([
            {
                "slide_id": "S02",
                "asil_level": "ASIL-B",
                "req_trace_id": "NONE",
                "baseline_frozen": False,
                "has_three_role_signoff": False,
                "spfm_percent": 95.0,
                "lfm_percent": 80.0,
                "pmhf_fit": 25.0,
                "safe_state_defined": False,
            }
        ])
        self.assertFalse(bad_res["passed"])
        self.assertEqual(len(bad_res["violations"]), 8)

        # Part B: Stamp real .pptx with ISO 26262 / ASPICE / ISO 21434 compliance header & footer
        with tempfile.TemporaryDirectory() as td:
            td_p = Path(td)
            base_pptx = td_p / "base.pptx"
            auto_pptx = td_p / "auto_asil_d.pptx"
            build_dual_comparison_deck(
                base_pptx,
                "SBW-CCU ASIL-D Safety Comparison",
                {"heading": "Legacy ECU", "kpi": "45 FIT", "label": "No PUF or ZDR"},
                {"heading": "PHANToM SBW-CCU", "kpi": "6.2 FIT", "label": "SPFM 99.4% | LFM 92.1%"},
                skin="swiss_editorial",
            )
            stamp_res = stamp_automotive_compliance_chrome(base_pptx, auto_pptx)
            self.assertEqual(stamp_res["stamped_slides"], 1)
            prs_out = Presentation(str(auto_pptx))
            all_txt = " | ".join(sh.text_frame.text for sh in prs_out.slides[0].shapes if sh.has_text_frame)
            self.assertIn("[ISO 26262 ASIL-D]", all_txt)
            self.assertIn("REQ-SYS-001 -> TC-HIL-001", all_txt)
            self.assertIn("Baseline: v1.0-FROZEN", all_txt)
            self.assertIn("ISO 21434 CSMS", all_txt)
            self.assertIn("ZDR: 0.00 MB", all_txt)

    def test13_ss_ultimate_tmr_hitl_dynamic_hsl_and_mcp(self):
        import json
        from src.cli import handle_mcp_request
        from src.kernels.pptx_hygiene_kernel import (
            evaluate_hitl_gate,
            resolve_dynamic_theme_wcag,
            tmr_vote_int,
        )

        # 1. DO-254 DAL-A TMR 3-channel SEU recovery
        voted, seu = tmr_vote_int(2, 2, 99)
        self.assertEqual(voted, 2)
        self.assertTrue(seu)

        # 2. 8% Sovereign HITL Gate
        self.assertEqual(evaluate_hitl_gate(0.88), "HITL_APPROVAL_REQUIRED")
        self.assertEqual(evaluate_hitl_gate(0.98), "AUTONOMOUS_PASS")

        # 3. Dynamic HSL semantic theme with WCAG >= 4.5:1
        dyn = resolve_dynamic_theme_wcag("quantum_photonics_2026")
        self.assertEqual(dyn["source"], "dynamic_hsl")
        self.assertGreaterEqual(dyn["wcag_ratio"], 4.5)

        # 4. JSON-RPC 2.0 Stdio MCP protocol (initialize, tools/list, tools/call)
        r_init = handle_mcp_request({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
        self.assertEqual(r_init["result"]["serverInfo"]["name"], "pg-mod-53-ppt-layout-sanitizer")
        r_list = handle_mcp_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        self.assertEqual(len(r_list["result"]["tools"]), 4)
        r_hitl = handle_mcp_request({
            "jsonrpc": "2.0", "id": 3, "method": "tools/call",
            "params": {"name": "sanitize_pptx", "arguments": {"input_pptx": "a.pptx", "output_pptx": "b.pptx", "confidence": 0.85}},
        })
        payload = json.loads(r_hitl["result"]["content"][0]["text"])
        self.assertEqual(payload["gate_status"], "HITL_APPROVAL_REQUIRED")

    def test14_sandbox_path_traversal_blocked(self):
        from src.kernels.pptx_hygiene_kernel import SandboxPathTraversalError
        with tempfile.TemporaryDirectory() as td:
            td_p = Path(td)
            dirty = td_p / "dirty.pptx"
            _make_dirty_deck(dirty)
            runner = PPTLayoutSanitizerRunner(
                audit_dir=td_p / "audit", scratch_dir=td_p / "scratch", allowed_root=td_p
            )
            with self.assertRaises(SandboxPathTraversalError):
                runner.run(dirty, Path(r"C:\Windows\System32\evil_out.pptx"))

    def test15_omega_zk_commitment_and_12_planted_traps(self):
        from src.kernels.pptx_hygiene_kernel import audit_slide_patch_strict, zk_commit_compliance

        zk = zk_commit_compliance(verdict_flag=1, residual_mb=0.0)
        self.assertEqual(len(zk["commitment"]), 64)
        self.assertEqual(zk["nonce_bits"], "128")

        planted_traps = [
            {"remaining_placeholders": 1},
            {"remaining_placeholders": 3},
            {"title_pt": 28.0},
            {"body_pt": 12.0},
            {"safe_box": (0.02, 0.10, 0.90, 0.90)},
            {"safe_box": (0.10, 0.05, 0.90, 0.90)},
            {"safe_box": (0.10, 0.10, 0.98, 0.90)},
            {"safe_box": (0.10, 0.10, 0.90, 0.97)},
            {"has_drift": True, "damping": 1.0},
            {"has_drift": True, "damping": 0.5},
            {"zdr_residual_mb": 0.12},
            {"remaining_placeholders": 2, "title_pt": 18.0, "zdr_residual_mb": 1.5},
        ]
        caught = sum(1 for trap in planted_traps if not audit_slide_patch_strict(trap))
        self.assertEqual(caught, 12)
        self.assertTrue(audit_slide_patch_strict({}))

    def test16_motion_dual_output_single_source_v11(self):
        from src.engine.motion_deck_bridge import build_dual_output_motion_package
        with tempfile.TemporaryDirectory() as td:
            slides_spec = [
                {"role": "cover", "frame": "01-cover", "title": "PHANToM Motion Deck", "narration": "Welcome to single-source dual output.", "bullets": ["Track A PPTX", "Track B HyperFrames"]},
                {"role": "content", "frame": "02-kernel", "title": "Deterministic Kernel", "animate": True, "poster": "last", "narration": "First clause explains SRAM. Second clause locks 50GB VRAM fuse.", "bullets": ["<=1.85us SRAM", "50GB VRAM fuse"]},
                {"role": "closing", "frame": "03-close", "title": "Zero Residual Seal", "narration": "3-Pass ZDR leaves 0.00 MB.", "bullets": ["0.00 MB ZDR"]},
            ]
            out = build_dual_output_motion_package(slides_spec, td)
            self.assertEqual(out["version"], "11.1.0-MOTION-DUAL-OUTPUT")
            self.assertTrue(out["motion_cap_ok"])
            self.assertTrue(Path(out["track_a_pptx"]).exists())
            prs_check = Presentation(out["track_a_pptx"])
            self.assertIn("PAUSE CUES", prs_check.slides[1].notes_slide.notes_text_frame.text)
            self.assertTrue(Path(out["track_b_index_html"]).exists())
            self.assertTrue(Path(out["track_b_srt"]).exists())
            self.assertEqual(len(out["animated_slides"]), 1)
            self.assertEqual(out["animated_slides"][0]["clip"], "p02")
            self.assertEqual(out["cjk_font_check_remaining"], 0)

    def test17_silent_clip_overlap_windowing(self):
        from src.engine.motion_deck_bridge import compute_silent_clip_windows
        scenes = [
            ("01-intro", 0.0, 5.0),
            ("02-proof", 4.5, 12.0),
            ("03-outro", 11.2, 16.0),
        ]
        win = compute_silent_clip_windows(scenes)
        self.assertEqual(win["01-intro"], (0.0, 4.5))
        self.assertEqual(win["02-proof"], (5.0, 11.2))
        self.assertEqual(win["03-outro"], (12.0, 16.0))

    def test18_cjk_font_charset_xml_sanitizer(self):
        import zipfile
        from src.engine.motion_deck_bridge import strip_cjk_font_charset_hints
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "cjk_dirty.pptx"
            prs = Presentation()
            s = prs.slides.add_slide(prs.slide_layouts[6])
            tb = s.shapes.add_textbox(Inches(1), Inches(1), Inches(4), Inches(1))
            tb.text_frame.paragraphs[0].add_run().text = "CJK Table Check"
            prs.save(str(p))
            # Inject GB2312 charset & pitchFamily hint like PptxGenJS does
            with zipfile.ZipFile(p, "r") as zin:
                items = [(i, zin.read(i.filename)) for i in zin.infolist()]
            with zipfile.ZipFile(p, "w", zipfile.ZIP_DEFLATED) as zout:
                for info, data in items:
                    if info.filename == "ppt/slides/slide1.xml":
                        xml = data.decode("utf-8").replace(
                            "<a:t>CJK Table Check</a:t>",
                            '<a:rPr dirty="0"><a:ea typeface="GenSekiGothic2 TW M" charset="-122" pitchFamily="34"/></a:rPr><a:t>CJK Table Check</a:t>',
                            1,
                        )
                        data = xml.encode("utf-8")
                    zout.writestr(info, data)
            before = strip_cjk_font_charset_hints(p, check_only=True)
            self.assertGreaterEqual(before["hints_found"], 1)
            fixed = strip_cjk_font_charset_hints(p, check_only=False)
            self.assertGreaterEqual(fixed["hints_found"], 1)
            after = strip_cjk_font_charset_hints(p, check_only=True)
            self.assertEqual(after["hints_found"], 0)

    def test19_motion_worthiness_gate_filters_static_slides(self):
        from src.engine.motion_deck_bridge import classify_motion_worthiness
        dyn = classify_motion_worthiness({"role": "content", "title": "CAN-FD Physics Pipeline Flow", "bullets": ["Step 1 delta"]})
        stat = classify_motion_worthiness({"role": "content", "title": "Glossary Definition Table", "bullets": ["Terms"]})
        cov = classify_motion_worthiness({"role": "cover", "title": "Title", "bullets": []})
        self.assertTrue(dyn["recommended"])
        self.assertFalse(stat["recommended"])
        self.assertFalse(cov["recommended"])

    def test20_ep09_diagonal_pill_mask_and_linear_parallax_cover(self):
        from PIL import Image
        from pptx.oxml.ns import qn
        from src.engine.layout_sanitizer import build_diagonal_mask_parallax_cover

        with tempfile.TemporaryDirectory() as td:
            td_p = Path(td)
            src_img = td_p / "backdrop.png"
            Image.new("RGB", (1920, 1080), (24, 90, 165)).save(str(src_img))
            for skin in ("swiss_editorial", "cyber_obsidian"):
                out_pptx = td_p / f"ep09_{skin}.pptx"
                res = build_diagonal_mask_parallax_cover(
                    out_pptx,
                    src_img,
                    "PHANToM Grid",
                    "45-Deg Pill Cutout Mask & 4.0s Linear Parallax Cover",
                    skin=skin,
                    duration_sec=4.0,
                )
                post = res["post_audit"]
                self.assertEqual(post["placeholder_count"], 0)
                self.assertEqual(post["autofit_trap_count"], 0)
                self.assertEqual(post["font_violations"], 0)
                self.assertEqual(post["out_of_safe_zone_count"], 0)
                self.assertEqual(post["master_guides_count"], 4)
                self.assertEqual(res["motion_path"]["dur_ms"], 4000)
                self.assertEqual(res["motion_path"]["accel"], 0)
                self.assertEqual(res["motion_path"]["decel"], 0)
                prs_out = Presentation(str(out_pptx))
                anim_nodes = prs_out.slides[0]._element.findall(f".//{qn('p:animMotion')}")
                self.assertEqual(len(anim_nodes), 1)
                self.assertIn("L -0.1600 0", anim_nodes[0].get("path", ""))

    def test21_ep09_unlimited_palette_vault_and_procedural_hsl_wcag(self):
        import importlib.util
        from PIL import Image
        from src.kernels.pptx_hygiene_kernel import wcag_contrast_ratio

        gen_path = Path(__file__).resolve().parent.parent / "scripts" / "generate_ep09_cover_image.py"
        spec = importlib.util.spec_from_file_location("ep09_gen_test", str(gen_path))
        mod = importlib.util.module_from_spec(spec)
        assert spec and spec.loader
        spec.loader.exec_module(mod)

        vault = mod.load_palette_vault()
        self.assertGreaterEqual(len(vault), 12)
        k_cad, _ = mod.resolve_palette("AutoCAD 911976 Wire Harness")
        self.assertEqual(k_cad, "cad_blueprint")
        k_proc, skin_proc = mod.resolve_palette("Deep Sea Sonar Optical Relay 9981")
        self.assertEqual(k_proc, "procedural")

        # Verify WCAG >= 4.5:1 contrast on procedural HSL palette
        bg_hex = "".join(f"{c:02X}" for c in skin_proc["mask_rgb"])
        fg_hex = "".join(f"{c:02X}" for c in skin_proc["ink_rgb"])
        self.assertGreaterEqual(wcag_contrast_ratio(fg_hex, bg_hex), 4.5)

        with tempfile.TemporaryDirectory() as td:
            out_png = Path(td) / "proc_cover.png"
            mod.render_cover(skin_proc, "SONAR", "OPTICAL", "Procedural WCAG Cover", out_png)
            self.assertTrue(out_png.exists())
            self.assertGreater(out_png.stat().st_size, 10000)
            with Image.open(out_png) as im:
                self.assertEqual(im.size, (1920, 1080))

    def test22_ep09_automotive_grade_asil_d_png_cover_and_fmeda_gate(self):
        import importlib.util
        from PIL import Image

        gen_path = Path(__file__).resolve().parent.parent / "scripts" / "generate_ep09_cover_image.py"
        spec = importlib.util.spec_from_file_location("ep09_auto_test", str(gen_path))
        mod = importlib.util.module_from_spec(spec)
        assert spec and spec.loader
        spec.loader.exec_module(mod)

        with tempfile.TemporaryDirectory() as td:
            out_png = Path(td) / "asil_d_cover.png"
            # Fail-closed on FMEDA violation (SPFM < 99.0%)
            with self.assertRaises(ValueError):
                mod.render_automotive_grade_cover("車規底盤", "DBW", "ECU", "Bad FMEDA", out_png, spfm_pct=95.0)
            # Valid ASIL-D FMEDA passes and writes 1920x1080 PNG
            mod.render_automotive_grade_cover(
                "車規級 ASIL-D 線控底盤",
                "DRIVE-BY-WIRE",
                "ASIL-D ECU",
                "ISO 26262 Functional Safety",
                out_png,
                spfm_pct=99.42,
                lfm_pct=94.15,
                pmhf_fit=4.8,
            )
            self.assertTrue(out_png.exists())
            self.assertGreater(out_png.stat().st_size, 10000)
            with Image.open(out_png) as im:
                self.assertEqual(im.size, (1920, 1080))

    def test23_ep09_4way_chaos_guards_and_multitopic_stress(self):
        import importlib.util

        gen_path = Path(__file__).resolve().parent.parent / "scripts" / "generate_ep09_cover_image.py"
        spec = importlib.util.spec_from_file_location("ep09_chaos_test", str(gen_path))
        mod = importlib.util.module_from_spec(spec)
        assert spec and spec.loader
        spec.loader.exec_module(mod)

        # Chaos B1: VRAM > 50GB hard circuit breaker
        b1 = mod.run_ep09_guarded_pipeline({"topic": "Chaos VRAM", "vram_used_gb": 53.2})
        self.assertEqual(b1["status"], "VRAM_CIRCUIT_BREAKER_TRIPPED")
        self.assertEqual(b1["zdr_residual_mb"], 0.0)

        # Chaos B2: Non-zero smooth ease jitter rejected
        b2 = mod.run_ep09_guarded_pipeline({"topic": "Chaos Jitter", "override_smooth_start": 0.75})
        self.assertEqual(b2["status"], "DAMPING_INVARIANT_VIOLATION")

        # Chaos B3: Under-width backdrop edge-bleed rejected
        b3 = mod.run_ep09_guarded_pipeline({"topic": "Chaos Bleed", "override_backdrop_ratio": 0.95})
        self.assertEqual(b3["status"], "BACKDROP_EDGE_BLEED_TRIPPED")

        # Chaos B4 + Multi-topic diversity (6+ distinct palettes, 500-char title clamped inside 40% zone)
        with tempfile.TemporaryDirectory() as td:
            out_png = Path(td) / "stress.png"
            b4 = mod.run_ep09_guarded_pipeline({
                "topic": "Chaos Overflow",
                "title1": "X" * 500,
                "title2": "Y" * 500,
                "out_png": str(out_png),
            })
            self.assertEqual(b4["status"], "SUCCESS")
            self.assertTrue(b4["title_clamped_to_40pct_zone"])

            topics = [
                ("AI 算力神經網路", "commercial"),
                ("車規級 ASIL-D 線控底盤", "automotive"),
                ("生醫新藥研發", "commercial"),
                ("創投募資商業白皮書", "commercial"),
                ("後量子密碼學資安", "commercial"),
                ("AutoCAD 911976 線束工程圖", "commercial"),
                ("深海聲納雷射通訊", "commercial"),
            ]
            palettes = set()
            for t, m in topics:
                r = mod.run_ep09_guarded_pipeline({"topic": t, "title1": "PHANTOM", "title2": "GRID", "mode": m, "out_png": str(out_png)})
                self.assertEqual(r["status"], "SUCCESS")
                self.assertEqual(r["zdr_residual_mb"], 0.0)
                palettes.add(r["palette_id"])
            self.assertGreaterEqual(len(palettes), 6)

    def test24_ep09_v3_ultimate_css_learner_critic_and_60fps_mp4(self):
        import importlib.util
        import shutil

        gen_path = Path(__file__).resolve().parent.parent / "scripts" / "generate_ep09_cover_image.py"
        spec = importlib.util.spec_from_file_location("ep09_v3_test", str(gen_path))
        mod = importlib.util.module_from_spec(spec)
        assert spec and spec.loader
        spec.loader.exec_module(mod)

        # 1. CSS/URL palette learner (85/10/5 + WCAG >= 4.5:1)
        learned = mod.learn_palette_from_css_text(":root { --brand: #00E5FF; --bg: #050814; }", "demo_web_neon", ["demo"], save_to_vault=False)
        self.assertEqual(learned["accent_rgb"], [0, 229, 255])

        # 2. Real 1920x1080 60FPS linear parallax MP4 + 33%/66% Critic + 3-Pass ZDR
        if shutil.which("ffmpeg"):
            with tempfile.TemporaryDirectory() as td:
                out_mp4 = Path(td) / "ep09_parallax_60fps.mp4"
                res = mod.render_parallax_mp4_60fps(
                    "AI 算力神經網路",
                    "PHANTOM",
                    "MASK GRID",
                    "4.0s 60FPS Linear Parallax",
                    out_mp4,
                    duration_sec=1.0,
                    fps=30,
                )
                self.assertEqual(res["status"], "SUCCESS")
                self.assertEqual(res["zdr_passes"], 3)
                self.assertEqual(res["zdr_residual_mb"], 0.0)
                self.assertEqual(len(res["critic_33_66"]["keyframes"]), 2)
                self.assertGreater(res["bytes"], 5000)

    def test25_ep09_v4_omega_openusd_usda_3d_stage(self):
        import importlib.util

        gen_path = Path(__file__).resolve().parent.parent / "scripts" / "generate_ep09_cover_image.py"
        spec = importlib.util.spec_from_file_location("ep09_v4_test", str(gen_path))
        mod = importlib.util.module_from_spec(spec)
        assert spec and spec.loader
        spec.loader.exec_module(mod)

        with tempfile.TemporaryDirectory() as td:
            out_usda = Path(td) / "stage.usda"
            res = mod.export_openusd_stage("車規級 ASIL-D 線控底盤", out_usda, duration_frames=240, fps=60)
            self.assertEqual(res["status"], "SUCCESS")
            txt = out_usda.read_text(encoding="utf-8")
            self.assertTrue(txt.startswith("#usda 1.0"))
            self.assertIn("LINEAR_0.0S_SMOOTH", txt)
            self.assertIn("endTimeCode = 240", txt)
            self.assertTrue(all(ord(c) < 128 for c in txt))


if __name__ == "__main__":
    unittest.main(verbosity=2)
