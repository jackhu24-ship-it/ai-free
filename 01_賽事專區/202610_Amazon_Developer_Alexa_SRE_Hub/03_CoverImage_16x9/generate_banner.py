#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Amazon Developer Hackathon 2026 :: Cover Banner Generator
"""

import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

def generate_banner():
    width, height = 1920, 1080
    img = Image.new("RGB", (width, height), color=(10, 15, 29))
    draw = ImageDraw.Draw(img)

    for x in range(0, width, 80):
        draw.line([(x, 0), (x, height)], fill=(16, 26, 48), width=1)
    for y in range(0, height, 80):
        draw.line([(0, y), (width, y)], fill=(16, 26, 48), width=1)

    draw.line([(0, 0), (width, 0)], fill=(56, 189, 248), width=8)
    draw.line([(0, height - 6), (width, height - 6)], fill=(245, 158, 11), width=8)

    out_path = Path(__file__).parent / "cover_banner_16x9.png"
    img.save(out_path, "PNG")
    print(f"[OK] Banner saved to {out_path}")

if __name__ == "__main__":
    generate_banner()
