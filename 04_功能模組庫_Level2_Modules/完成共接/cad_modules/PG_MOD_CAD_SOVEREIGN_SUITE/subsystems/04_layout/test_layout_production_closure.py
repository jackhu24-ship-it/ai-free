# -*- coding: utf-8 -*-
"""
PHANToM GRID - Unit Test Closure: test_layout_production_closure.py
Tests the AutoCAD Layout & Sheet Production Engine (PG-ENG-SPEC-01).
Asserts 100% PASS across Page Setup, Title Block, Viewport, Safety Gates & AutoLISP Generation.
"""

import unittest
from layout_production_engine import (
    PageSetupConfig,
    TitleBlockConfig,
    ViewportConfig,
    AutoCADLayoutProductionEngine,
    StandardPaperSizes,
    StandardScales,
)


class TestAutoCADLayoutProductionClosure(unittest.TestCase):

    def setUp(self):
        self.engine = AutoCADLayoutProductionEngine()
        self.page_setup = PageSetupConfig(
            printer_name="DWG To PDF.pc3",
            canonical_media_name="ISO_A3_(420.00_x_297.00_MM)",
            paper_width_mm=420.0,
            paper_height_mm=297.0,
            plot_scale_num=1.0,
            plot_scale_den=1.0,
            plot_style_table="monochrome.ctb",
        )
        self.title_block = TitleBlockConfig(
            paper_width_mm=420.0,
            paper_height_mm=297.0,
            margin_left_mm=25.0,
            margin_right_mm=10.0,
            margin_top_mm=10.0,
            margin_bottom_mm=10.0,
            drawing_title="VEHICLE ENGINE HARNESS LAYOUT",
            drawing_number="PG-HARNESS-A3-01",
        )

    def test_01_page_setup_validation(self):
        """Test valid 1:1 paper space setup and rejection of non-1:1 distortion."""
        result = self.engine.validate_page_setup(self.page_setup)
        self.assertTrue(result["is_valid"])
        self.assertEqual(len(result["issues"]), 0)
        self.assertEqual(result["paper_size"], (420.0, 297.0))

        # Test invalid scale
        bad_setup = PageSetupConfig(plot_scale_num=1.0, plot_scale_den=2.0)
        bad_res = self.engine.validate_page_setup(bad_setup)
        self.assertFalse(bad_res["is_valid"])
        self.assertIn("Page setup scale violation", bad_res["issues"][0])

    def test_02_printable_envelope_calculation(self):
        """Test inner printable boundary calculation with standard margins."""
        envelope = self.engine.calculate_printable_envelope(self.title_block)
        # Expected:
        # x_min = 25.0, x_max = 410.0, width = 385.0
        # y_min = 10.0, y_max = 287.0, height = 277.0
        self.assertEqual(envelope["x_min"], 25.0)
        self.assertEqual(envelope["x_max"], 410.0)
        self.assertEqual(envelope["width"], 385.0)
        self.assertEqual(envelope["y_min"], 10.0)
        self.assertEqual(envelope["y_max"], 287.0)
        self.assertEqual(envelope["height"], 277.0)

    def test_03_optimal_scale_selection(self):
        """Test automatic standard scale ratio determination based on model extents."""
        envelope = self.engine.calculate_printable_envelope(self.title_block)
        
        # Vehicle harness span: 12000mm x 4500mm
        model_bbox = (0.0, 0.0, 12000.0, 4500.0)
        scale_res = self.engine.calculate_optimal_viewport_scale(
            model_bbox=model_bbox,
            printable_width_mm=envelope["width"],
            printable_height_mm=envelope["height"],
            padding_factor=0.85
        )

        # In 385x277 mm printable, 12000mm at 1:50 is 240mm (fits within 385mm * 0.85 = 327.25mm)
        # 4500mm at 1:50 is 90mm (fits within 277mm * 0.85 = 235.45mm)
        # At 1:25, 12000mm is 480mm (exceeds 327.25mm)
        # Therefore optimal scale must be 1:50
        self.assertEqual(scale_res["selected_scale_label"], "1:50")
        self.assertEqual(scale_res["selected_scale_ratio"], 0.02)
        self.assertEqual(scale_res["zoom_xp_command"], "0.02XP")
        self.assertEqual(scale_res["model_center"], (6000.0, 2250.0))

    def test_04_viewport_safety_gates(self):
        """Test Gate 1~4 safety assertions (boundary, lock, defpoints layer, psltscale)."""
        envelope = self.engine.calculate_printable_envelope(self.title_block)

        # Valid Viewport
        vp_valid = ViewportConfig(
            viewport_id="VP_MAIN",
            center_layout_x=envelope["center_x"],
            center_layout_y=envelope["center_y"],
            width_mm=350.0,
            height_mm=250.0,
            model_center_x=6000.0,
            model_center_y=2250.0,
            scale_ratio=0.02,
            display_locked=True,
            layer_name="Defpoints",
            psltscale=1
        )
        gate_res = self.engine.validate_viewport_safety(vp_valid, envelope)
        self.assertTrue(gate_res["passed"])
        self.assertEqual(len(gate_res["violations"]), 0)

        # Violation 1: Unlocked Viewport
        vp_unlocked = ViewportConfig(
            viewport_id="VP_UNLOCKED",
            center_layout_x=envelope["center_x"],
            center_layout_y=envelope["center_y"],
            width_mm=300.0,
            height_mm=200.0,
            model_center_x=0.0,
            model_center_y=0.0,
            scale_ratio=0.02,
            display_locked=False,
            layer_name="Defpoints",
            psltscale=1
        )
        gate_unlocked = self.engine.validate_viewport_safety(vp_unlocked, envelope)
        self.assertFalse(gate_unlocked["passed"])
        self.assertIn("display_locked=False", gate_unlocked["violations"][0])

        # Violation 2: Assigned to plottable layer
        vp_bad_layer = ViewportConfig(
            viewport_id="VP_BAD_LAYER",
            center_layout_x=envelope["center_x"],
            center_layout_y=envelope["center_y"],
            width_mm=300.0,
            height_mm=200.0,
            model_center_x=0.0,
            model_center_y=0.0,
            scale_ratio=0.02,
            display_locked=True,
            layer_name="Layer0_Wires",
            psltscale=1
        )
        gate_bad_layer = self.engine.validate_viewport_safety(vp_bad_layer, envelope)
        self.assertFalse(gate_bad_layer["passed"])
        self.assertIn("assigned to plottable layer", gate_bad_layer["violations"][0])

        # Violation 3: Exceeding paper printable boundary
        vp_oversize = ViewportConfig(
            viewport_id="VP_OVERSIZE",
            center_layout_x=envelope["center_x"],
            center_layout_y=envelope["center_y"],
            width_mm=450.0,  # Exceeds 385mm
            height_mm=300.0,  # Exceeds 277mm
            model_center_x=0.0,
            model_center_y=0.0,
            scale_ratio=0.02,
            display_locked=True,
            layer_name="Defpoints",
            psltscale=1
        )
        gate_oversize = self.engine.validate_viewport_safety(vp_oversize, envelope)
        self.assertFalse(gate_oversize["passed"])
        self.assertIn("exceeds printable envelope", gate_oversize["violations"][0])

    def test_05_autolisp_script_generation(self):
        """Test AutoLISP script generation syntax and key ASIL-D commands."""
        envelope = self.engine.calculate_printable_envelope(self.title_block)
        vp = ViewportConfig(
            viewport_id="VP_MAIN_01",
            center_layout_x=envelope["center_x"],
            center_layout_y=envelope["center_y"],
            width_mm=320.0,
            height_mm=220.0,
            model_center_x=5000.0,
            model_center_y=1500.0,
            scale_ratio=0.02,
            display_locked=True,
            layer_name="Defpoints",
            psltscale=1
        )
        lisp = self.engine.generate_autolisp_script(
            layout_name="ISO_A3_HARNESS",
            page_setup=self.page_setup,
            title_block=self.title_block,
            viewports=[vp]
        )

        self.assertIn("(setvar \"PSLTSCALE\" 1)", lisp)
        self.assertIn("(setvar \"MSLTSCALE\" 1)", lisp)
        self.assertIn("(setvar \"LTSCALE\" 1.0)", lisp)
        self.assertIn("\"Defpoints\"", lisp)
        self.assertIn("(command \"MVIEW\"", lisp)
        self.assertIn("\"0.020000XP\"", lisp)
        self.assertIn("(command \"MVIEW\" \"L\" \"ON\" vp_ent \"\")", lisp)
        self.assertIn("(command \"REGENALL\")", lisp)


if __name__ == "__main__":
    unittest.main()
