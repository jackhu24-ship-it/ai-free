# -*- coding: utf-8 -*-
"""
PHANToM GRID // PG-MOD-09-VIS :: Track B - Hollywood Visualizer Engine
Renders 2560x1440 broadcast-grade frames with Pillow and 3D manifold projection.
"""

from typing import Tuple, List, Dict, Any
from PIL import Image, ImageDraw, ImageFont

class VisualizerEngine:
    def __init__(self, width: int = 2560, height: int = 1440):
        self.width = width
        self.height = height
        self.bg_color = (11, 18, 32)
        self.cyan = (0, 255, 204)
        self.amber = (255, 184, 0)
        self.white = (248, 250, 252)

    def create_base_canvas(self) -> Image.Image:
        img = Image.new("RGB", (self.width, self.height), color=self.bg_color)
        draw = ImageDraw.Draw(img)
        for y in range(0, self.height, 80):
            draw.line([(0, y), (self.width, y)], fill=(16, 26, 44), width=1)
        for x in range(0, self.width, 80):
            draw.line([(x, 0), (x, self.height)], fill=(16, 26, 44), width=1)
        return img

    def draw_teleprompter_subtitle(
        self,
        img: Image.Image,
        lines: List[str],
        font_size: int = 38,
        origin_x: int = 75,
        box_y: int = 1200
    ) -> None:
        draw = ImageDraw.Draw(img)
        draw.rounded_rectangle([(80, box_y), (2480, box_y + 180)], radius=12, fill=(15, 23, 42), outline=self.cyan, width=2)
        try:
            font = ImageFont.truetype("arialbd.ttf", font_size)
        except Exception:
            font = ImageFont.load_default()

        y_offset = box_y + (30 if len(lines) == 2 else 55)
        for line in lines:
            draw.text((origin_x, y_offset), line, font=font, fill=self.white)
            y_offset += font_size + 12

    def render_demo_frame(self, text_lines: List[str]) -> Image.Image:
        canvas = self.create_base_canvas()
        self.draw_teleprompter_subtitle(canvas, text_lines)
        return canvas

if __name__ == "__main__":
    engine = VisualizerEngine()
    test_lines = ["PHANToM GRID Engine Self-Test Frame"]
    frame = engine.render_demo_frame(test_lines)
    print(f"[ENGINE SELF-TEST] Frame: {frame.size[0]}x{frame.size[1]} | Mode: {frame.mode}")