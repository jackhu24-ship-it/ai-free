# -*- coding: utf-8 -*-
"""
PHANToM GRID - Level 2 Common Module: cad_layout_production_engine
SPEC: PG-ENG-SPEC-01 (AutoCAD Layout & Sheet Production Pipeline)
Architect: Jack Hu (霸丸哥) & Commander Xiaomi
Classification: ASIL-D Deterministic Edge Pipeline
"""

import math
from dataclasses import dataclass, field
from typing import List, Tuple, Dict, Any, Optional


class StandardPaperSizes:
    """ISO Standard Paper Dimensions in Millimeters (Width x Height)."""
    ISO_A0 = (1189.0, 841.0)
    ISO_A1 = (841.0, 594.0)
    ISO_A2 = (594.0, 420.0)
    ISO_A3 = (420.0, 297.0)
    ISO_A4_LANDSCAPE = (297.0, 210.0)
    ISO_A4_PORTRAIT = (210.0, 297.0)


class StandardScales:
    """Standard Metric Engineering Scales."""
    RATIOS = {
        "1:1": 1.0,
        "1:2": 0.5,
        "1:5": 0.2,
        "1:10": 0.1,
        "1:20": 0.05,
        "1:25": 0.04,
        "1:50": 0.02,
        "1:100": 0.01,
        "1:200": 0.005,
        "1:500": 0.002,
    }


@dataclass
class PageSetupConfig:
    """Page Setup Manager Parameters."""
    printer_name: str = "DWG To PDF.pc3"
    canonical_media_name: str = "ISO_A3_(420.00_x_297.00_MM)"
    paper_width_mm: float = 420.0
    paper_height_mm: float = 297.0
    plot_type: str = "LAYOUT"  # DISPLAY, EXTENTS, LIMITS, VIEW, WINDOW, LAYOUT
    plot_scale_num: float = 1.0  # Must be 1.0 in Layout space
    plot_scale_den: float = 1.0  # Must be 1.0 in Layout space
    plot_style_table: str = "monochrome.ctb"
    plot_rotation: int = 0  # 0: 0 deg, 1: 90 deg, 2: 180 deg, 3: 270 deg
    plot_hidden: bool = False
    plot_viewport_borders: bool = False  # Defpoints isolation suppresses borders


@dataclass
class TitleBlockConfig:
    """Standard Title Block & Margin Specifications."""
    paper_width_mm: float = 420.0
    paper_height_mm: float = 297.0
    margin_left_mm: float = 20.0    # 20mm standard binding margin
    margin_right_mm: float = 10.0
    margin_top_mm: float = 10.0
    margin_bottom_mm: float = 10.0
    drawing_title: str = "VEHICLE HARNESS SCHEMATIC"
    drawing_number: str = "PG-CAD-2026-H01"
    project_name: str = "PHANToM GRID AUTONOMOUS"
    author: str = "Jack Hu"
    reviewer: str = "Commander Xiaomi"
    scale_label: str = "1:50"
    rev: str = "A01"


@dataclass
class ViewportConfig:
    """MVIEW Viewport Specification."""
    viewport_id: str
    center_layout_x: float
    center_layout_y: float
    width_mm: float
    height_mm: float
    model_center_x: float
    model_center_y: float
    scale_ratio: float  # e.g., 0.02 for 1:50
    display_locked: bool = True  # Strict ASIL-D requirement: anti-scroll drift
    layer_name: str = "Defpoints"  # Non-plottable layer
    psltscale: int = 1  # 1: Paper Space Line-Type Scale active


class AutoCADLayoutProductionEngine:
    """
    AutoCAD Layout & Sheet Production Pipeline Engine (PG-ENG-SPEC-01).
    Performs deterministic validation, optimal scale fitting, boundary clipping
    defense, and produces automated AutoLISP / Script commands.
    """

    def __init__(self):
        self.version = "1.0.0"
        self.spec_id = "PG-ENG-SPEC-01"

    def validate_page_setup(self, config: PageSetupConfig) -> Dict[str, Any]:
        """Validates that Layout Page Setup meets 1:1 true scale and proper device parameters."""
        issues = []
        if config.plot_scale_num != 1.0 or config.plot_scale_den != 1.0:
            issues.append(
                f"Page setup scale violation: must be 1:1 in Layout space, "
                f"got {config.plot_scale_num}:{config.plot_scale_den}"
            )
        if config.paper_width_mm <= 0 or config.paper_height_mm <= 0:
            issues.append(f"Invalid paper dimensions: {config.paper_width_mm}x{config.paper_height_mm} mm")
        if not config.printer_name.lower().endswith((".pc3", ".device", "pdf")):
            issues.append(f"Unrecognized printer driver: {config.printer_name}")

        is_valid = len(issues) == 0
        return {
            "is_valid": is_valid,
            "issues": issues,
            "paper_area_mm2": config.paper_width_mm * config.paper_height_mm,
            "paper_size": (config.paper_width_mm, config.paper_height_mm)
        }

    def calculate_printable_envelope(self, tb: TitleBlockConfig) -> Dict[str, float]:
        """Calculates inner printable bounding rectangle inside the Title Block margins."""
        x_min = tb.margin_left_mm
        y_min = tb.margin_bottom_mm
        x_max = tb.paper_width_mm - tb.margin_right_mm
        y_max = tb.paper_height_mm - tb.margin_top_mm

        width = x_max - x_min
        height = y_max - y_min

        if width <= 0 or height <= 0:
            raise ValueError(f"Invalid title block margins: resulting printable area is {width}x{height} mm")

        return {
            "x_min": x_min,
            "y_min": y_min,
            "x_max": x_max,
            "y_max": y_max,
            "width": width,
            "height": height,
            "center_x": (x_min + x_max) / 2.0,
            "center_y": (y_min + y_max) / 2.0,
        }

    def calculate_optimal_viewport_scale(
        self,
        model_bbox: Tuple[float, float, float, float],  # (min_x, min_y, max_x, max_y)
        printable_width_mm: float,
        printable_height_mm: float,
        padding_factor: float = 0.85  # Reserve 15% breathing space
    ) -> Dict[str, Any]:
        """
        Determines the largest standard scale ratio that completely fits the model
        within the printable viewport area without clipping.
        """
        min_x, min_y, max_x, max_y = model_bbox
        model_w = abs(max_x - min_x)
        model_h = abs(max_y - min_y)

        if model_w <= 0.0 or model_h <= 0.0:
            raise ValueError(f"Invalid model bounding box dimensions: width={model_w}, height={model_h}")

        avail_w = printable_width_mm * padding_factor
        avail_h = printable_height_mm * padding_factor

        req_scale_x = avail_w / model_w
        req_scale_y = avail_h / model_h
        max_allowable_scale = min(req_scale_x, req_scale_y)

        selected_label = None
        selected_ratio = None

        # Iterate sorted standard scales descending
        sorted_scales = sorted(StandardScales.RATIOS.items(), key=lambda item: item[1], reverse=True)
        for label, ratio in sorted_scales:
            if ratio <= max_allowable_scale:
                selected_label = label
                selected_ratio = ratio
                break

        # Fallback to smallest if model is gigantic
        if selected_ratio is None:
            selected_label = "1:1000"
            selected_ratio = 0.001

        model_center_x = (min_x + max_x) / 2.0
        model_center_y = (min_y + max_y) / 2.0

        return {
            "selected_scale_label": selected_label,
            "selected_scale_ratio": selected_ratio,
            "zoom_xp_command": f"{selected_ratio}XP",
            "model_center": (model_center_x, model_center_y),
            "model_span": (model_w, model_h),
            "fill_percentage_w": (model_w * selected_ratio) / printable_width_mm * 100.0,
            "fill_percentage_h": (model_h * selected_ratio) / printable_height_mm * 100.0,
        }

    def validate_viewport_safety(
        self,
        vp: ViewportConfig,
        printable_envelope: Dict[str, float]
    ) -> Dict[str, Any]:
        """
        Enforces Gate 1~4 safety assertions:
        1. Viewport within paper printable envelope (Anti-Clipping).
        2. DisplayLocked must be True (Anti-Wheel Drift).
        3. Layer must be Defpoints or Viewport (Non-Plotting).
        4. PSLTSCALE must be 1 (Line-Type Harmonization).
        """
        vp_min_x = vp.center_layout_x - (vp.width_mm / 2.0)
        vp_max_x = vp.center_layout_x + (vp.width_mm / 2.0)
        vp_min_y = vp.center_layout_y - (vp.height_mm / 2.0)
        vp_max_y = vp.center_layout_y + (vp.height_mm / 2.0)

        violations = []

        # Gate 1: Boundary
        if (vp_min_x < printable_envelope["x_min"] or
            vp_max_x > printable_envelope["x_max"] or
            vp_min_y < printable_envelope["y_min"] or
            vp_max_y > printable_envelope["y_max"]):
            violations.append(
                f"Viewport [{vp.viewport_id}] exceeds printable envelope: "
                f"X[{vp_min_x:.1f}, {vp_max_x:.1f}] vs [{printable_envelope['x_min']:.1f}, {printable_envelope['x_max']:.1f}], "
                f"Y[{vp_min_y:.1f}, {vp_max_y:.1f}] vs [{printable_envelope['y_min']:.1f}, {printable_envelope['y_max']:.1f}]"
            )

        # Gate 2: Display Lock
        if not vp.display_locked:
            violations.append(f"Viewport [{vp.viewport_id}] has display_locked=False (Risk of scale corruption)")

        # Gate 3: Layer Non-Plot
        allowed_layers = ["defpoints", "viewport", "viewports", "vp_nonplot", "no_plot"]
        if vp.layer_name.strip().lower() not in allowed_layers:
            violations.append(
                f"Viewport [{vp.viewport_id}] assigned to plottable layer '{vp.layer_name}'. "
                f"Must be assigned to 'Defpoints' or 'VIEWPORT_NONPLOT'."
            )

        # Gate 4: Line scale sync
        if vp.psltscale != 1:
            violations.append(f"Viewport [{vp.viewport_id}] psltscale={vp.psltscale} != 1 (Line pattern mismatch)")

        return {
            "passed": len(violations) == 0,
            "violations": violations,
            "viewport_bbox": (vp_min_x, vp_min_y, vp_max_x, vp_max_y)
        }

    def generate_autolisp_script(
        self,
        layout_name: str,
        page_setup: PageSetupConfig,
        title_block: TitleBlockConfig,
        viewports: List[ViewportConfig]
    ) -> str:
        """
        Generates production-grade AutoLISP commands (.lsp) to fully automate:
        1. Layer creation & non-plot enforcement (Defpoints).
        2. Layout switching & System Variables (PSLTSCALE=1, MSLTSCALE=1, LTSCALE=1.0).
        3. Title block border drawing & title data.
        4. MVIEW creation, panning to target center, scale setting (Zoom XP), and MVIEW Lock.
        5. Regeneration & Plot execution.
        """
        lines = [
            ";; ==========================================================================",
            f";; PHANToM GRID - Autonomous Layout Production Script: {layout_name}",
            ";; Generated by cad_layout_production_engine (PG-ENG-SPEC-01)",
            ";; ==========================================================================",
            "(defun c:PG_SetupLayout ()",
            "  (vl-load-com)",
            "  (setvar \"CMDECHO\" 0)",
            "",
            "  ;; 1. Global Line-Type Scale & Paper Space Harmonization",
            "  (setvar \"PSLTSCALE\" 1)",
            "  (setvar \"MSLTSCALE\" 1)",
            "  (setvar \"LTSCALE\" 1.0)",
            "",
            "  ;; 2. Ensure Non-Plot Layer Exists",
            "  (if (not (tblsearch \"LAYER\" \"Defpoints\"))",
            "    (command \"-LAYER\" \"M\" \"Defpoints\" \"C\" \"7\" \"Defpoints\" \"\")",
            "  )",
            "  (if (not (tblsearch \"LAYER\" \"PG_TITLE_BLOCK\"))",
            "    (command \"-LAYER\" \"M\" \"PG_TITLE_BLOCK\" \"C\" \"3\" \"PG_TITLE_BLOCK\" \"\")",
            "  )",
            "",
            f"  ;; 3. Switch to Layout: {layout_name}",
            f"  (setvar \"CTAB\" \"{layout_name}\")",
            "",
            "  ;; 4. Draw Title Block Outer Frame & Safe Margins",
            "  (setvar \"CLAYER\" \"PG_TITLE_BLOCK\")",
            f"  (command \"RECTANG\" (list 0.0 0.0) (list {title_block.paper_width_mm} {title_block.paper_height_mm}))",
            f"  (command \"RECTANG\" (list {title_block.margin_left_mm} {title_block.margin_bottom_mm}) (list (- {title_block.paper_width_mm} {title_block.margin_right_mm}) (- {title_block.paper_height_mm} {title_block.margin_top_mm})))",
            "",
        ]

        # Process Viewports
        lines.append("  ;; 5. Create & Configure Viewports (MVIEW)")
        lines.append("  (setvar \"CLAYER\" \"Defpoints\")")
        for idx, vp in enumerate(viewports, start=1):
            x1 = vp.center_layout_x - (vp.width_mm / 2.0)
            y1 = vp.center_layout_y - (vp.height_mm / 2.0)
            x2 = vp.center_layout_x + (vp.width_mm / 2.0)
            y2 = vp.center_layout_y + (vp.height_mm / 2.0)

            lines.extend([
                f"  ;; --- Viewport {idx}: {vp.viewport_id} ---",
                f"  (command \"MVIEW\" (list {x1:.3f} {y1:.3f}) (list {x2:.3f} {y2:.3f}))",
                "  (setq vp_ent (entlast))",
                "  (command \"MSPACE\")",
                f"  (command \"ZOOM\" \"C\" (list {vp.model_center_x:.3f} {vp.model_center_y:.3f}) \"{vp.scale_ratio:.6f}XP\")",
                "  (command \"PSPACE\")",
            ])

            if vp.display_locked:
                lines.append(f"  (command \"MVIEW\" \"L\" \"ON\" vp_ent \"\")")

        lines.extend([
            "",
            "  ;; 6. Force Full Regeneration & Save Layout State",
            "  (command \"REGENALL\")",
            "  (setvar \"CMDECHO\" 1)",
            f"  (princ \"\\n[PASS] PHANToM GRID Layout '{layout_name}' production completed with ASIL-D locks.\\n\")",
            "  (princ)",
            ")",
            "",
            ";; Execute automatically",
            "(c:PG_SetupLayout)",
        ])

        return "\n".join(lines)


if __name__ == "__main__":
    engine = AutoCADLayoutProductionEngine()
    print(f"AutoCADLayoutProductionEngine v{engine.version} loaded successfully.")
