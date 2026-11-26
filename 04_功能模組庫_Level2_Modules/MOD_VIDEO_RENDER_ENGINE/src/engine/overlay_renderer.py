from dataclasses import dataclass
from typing import Dict, Any

@dataclass
class DualTemplateLayout:
    width: int = 2560
    height: int = 1440
    left_column_ratio: float = 0.55
    right_column_ratio: float = 0.45
    active_card_title_px: int = 32
    active_card_body_px: int = 26
    active_card_padding_px: int = 48
    inactive_card_opacity: float = 0.55
    hud_lbl_px: int = 26
    hud_val_px: int = 32
    oscilloscope_size: tuple = (800, 48)
    subtitle_caption_px: int = 38
    inner_inset_px: int = 8
    banner_has_inner_box: bool = False

class OverlayRenderer:
    def __init__(self, layout: DualTemplateLayout, palette_config: Dict[str, Any]):
        self.layout = layout
        self.palette_config = palette_config

    def verify_visual_invariants(self) -> None:
        if round(self.layout.left_column_ratio + self.layout.right_column_ratio, 2) != 1.00:
            raise AssertionError("STD-VIDEO-v4 Violation: Column ratios must sum to 1.00 (0.55 / 0.45)")
        if self.layout.left_column_ratio != 0.55 or self.layout.right_column_ratio != 0.45:
            raise AssertionError("STD-VIDEO-v4 Violation: TEMPLATE-02 requires exact 0.55 / 0.45 split")
        if self.layout.inner_inset_px < 6:
            raise AssertionError("PITFALL-29 Violation: inner_inset_px must be >= 6px")
        if self.layout.banner_has_inner_box:
            raise AssertionError("PITFALL-30 Violation: Top banner cannot contain nested inner box")
        if self.layout.active_card_title_px <= self.layout.active_card_body_px:
            raise AssertionError("PITFALL-38 Violation: Active card title must exceed body text size")
        if self.layout.active_card_padding_px < 48:
            raise AssertionError("STD-VIDEO-v4 Violation: Active card padding must be >= 48px")

    def build_render_passes(self, scene_id: str, template_id: str, skin_id: str = "SKIN_SPATIAL_EMERALD") -> list:
        self.verify_visual_invariants()
        skin = self.palette_config["skeleton_palettes"][skin_id]
        return [
            {
                "pass": 1,
                "layer": "2k_qhd_canvas",
                "resolution": [self.layout.width, self.layout.height],
                "skin_id": skin_id,
                "color": skin["canvas_background"]
            },
            {
                "pass": 2,
                "layer": "left_column",
                "ratio": self.layout.left_column_ratio,
                "template": template_id,
                "card_surface": skin["card_surface"],
                "active_accent": skin["warning_gate"],
                "padding_px": self.layout.active_card_padding_px
            },
            {
                "pass": 3,
                "layer": "right_telemetry_hud",
                "ratio": self.layout.right_column_ratio,
                "oscilloscope": list(self.layout.oscilloscope_size),
                "telemetry_color": skin["success_telemetry"],
                "inset_px": self.layout.inner_inset_px
            },
            {
                "pass": 4,
                "layer": "bottom_subtitle_streamer",
                "border": f"2px solid {skin.get('subtitle_border', skin['primary_accent'])}",
                "text_color": skin["primary_text"],
                "caption_px": self.layout.subtitle_caption_px
            },
            {
                "pass": 5,
                "layer": "outer_master_border_cap",
                "border_color": skin["primary_accent"],
                "top_cap_seal": True
            }
        ]
