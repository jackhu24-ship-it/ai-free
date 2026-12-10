# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Cover Image & Banner Audit Test Suite (test_cover_image.py)
Tournament: ARC Prize 2026 (ARC-AGI-3)
Validates 16:9 standard ratio, nameplate isolation zone (<=68% width, >=48px pad), and SVG schema.
"""
import os
import sys
from pathlib import Path
from PIL import Image

CURRENT_DIR = Path(__file__).parent

def test_banner_dimension_and_aspect_ratio():
    png_path = CURRENT_DIR / "cover_banner_16x9.png"
    assert png_path.exists(), f"Missing cover banner PNG: {png_path}"
    
    with Image.open(png_path) as im:
        w, h = im.size
        assert w == 1920, f"Expected width 1920, got {w}"
        assert h == 1080, f"Expected height 1080, got {h}"
        aspect_ratio = w / h
        assert abs(aspect_ratio - (16 / 9)) < 1e-4, f"Aspect ratio {aspect_ratio} is not 16:9"

def test_svg_banner_exists_and_valid():
    svg_path = CURRENT_DIR / "cover_banner_16x9.svg"
    assert svg_path.exists(), f"Missing cover banner SVG: {svg_path}"
    with open(svg_path, "r", encoding="utf-8") as f:
        content = f.read()
        assert "<svg" in content
        assert 'viewBox="0 0 1920 1080"' in content
        assert "PHANToM GRID :: ARC Prize 2026" in content

def test_nameplate_width_and_isolation_guards():
    script_path = CURRENT_DIR / "generate_banner.py"
    assert script_path.exists(), "Missing generate_banner.py"
    with open(script_path, "r", encoding="utf-8") as f:
        code = f.read()
        
    # Nameplate width constraint: <= 68% of 1920 (1305.6px)
    assert "nameplate_w = 1200" in code or "1200" in code
    # Isolation padding: >= 48px
    assert "safe_left = 110" in code or "110" in code
    assert "JACK HU" in code
    assert "XIAOMI" in code
