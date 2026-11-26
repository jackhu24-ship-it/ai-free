"""
PHANToM GRID :: TEMPLATE-05 (Nordic Minimalist Industrial CAD & Audit Chain Video Generator)
Reverse-Engineered from HackFW MADE 2nd Place Winner (Forgepath SRM).
Features:
- Nordic Minimalist Deep Forest Green & Matte Charcoal Theme
- Vector Geometric CAD Wireframe with Pulsing Hotspots
- Real-Time Version Audit State Machine (Rev A -> Rev B Immutable Chain)
"""

import os, sys, math, json
from PIL import Image, ImageDraw, ImageFont

W, H = 2560, 1440

def render_frame_05(act_idx, total_acts, title, subtitle_text, spoken_text, frame_i, total_frames):
    img = Image.new("RGB", (W, H), (12, 20, 18))
    draw = ImageDraw.Draw(img)
    t = frame_i / 30.0

    # Grid
    for x in range(0, W, 80):
        draw.line([(x, 0), (x, H)], fill=(20, 36, 30), width=1)
    for y in range(0, H, 80):
        draw.line([(0, y), (W, y)], fill=(20, 36, 30), width=1)

    # Header
    draw.rectangle([80, 50, W-80, 130], fill=(16, 32, 26), outline=(52, 211, 153), width=2)
    draw.text((120, 72), f"ACT {act_idx}/{total_acts} :: FORGEPATH CAD HOTSPOT", fill=(110, 231, 183))
    draw.text((600, 72), title, fill=(255, 255, 255))

    # Center CAD Blueprint Area
    draw.rectangle([100, 160, W-100, 1230], fill=(10, 24, 20), outline=(16, 185, 129), width=2)

    # Pulsing Hotspots
    for i, (hx, hy) in enumerate([(600, 500), (1200, 700), (1800, 550)]):
        hr = int(20 + 8 * math.sin(t * 4.0 + i))
        draw.ellipse([hx-hr, hy-hr, hx+hr, hy+hr], fill=(16, 185, 129), outline=(255, 255, 255), width=2)
        draw.text((hx+30, hy-10), f"CAD-HOTSPOT-0{i+1}: AUDITED", fill=(52, 211, 153))

    # Bottom Subtitle
    draw.rectangle([100, 1260, W-100, 1390], fill=(16, 32, 26), outline=(52, 211, 153), width=2)
    draw.text((130, 1300), spoken_text, fill=(255, 255, 255))
    return img
