"""
PHANToM GRID :: TEMPLATE-04 (Micro-Action Flow & Sovereign Theater Flagship Video Generator)
Reverse-Engineered from SummitSphere 1st Place Champion.
Features:
- 4-Act Sovereign Theater Full Canvas
- Smooth Bezier Cursor Auto-Clicking Flow (Auto-Click Approve / Connect)
- Instant Ledger State Transition & Dynamic Action Capsules
- Bottom Floating Title Safe Pill (110px Safe Zone)
"""

import os, sys, math, json
from PIL import Image, ImageDraw, ImageFont

W, H = 2560, 1440

def render_frame_04(act_idx, total_acts, title, subtitle_text, spoken_text, frame_i, total_frames):
    img = Image.new("RGB", (W, H), (10, 14, 23))
    draw = ImageDraw.Draw(img)
    t = frame_i / 30.0

    # Grid
    for x in range(0, W, 80):
        draw.line([(x, 0), (x, H)], fill=(20, 28, 45), width=1)
    for y in range(0, H, 80):
        draw.line([(0, y), (W, y)], fill=(20, 28, 45), width=1)

    # Top Header Pill
    draw.rectangle([80, 50, W-80, 130], fill=(16, 24, 40), outline=(147, 51, 234), width=2)
    draw.text((120, 72), f"ACT {act_idx}/{total_acts} :: 1ST PLACE SUMMIT THEATER", fill=(216, 180, 254))
    draw.text((600, 72), title, fill=(255, 255, 255))

    # Center Mockup / Action Area
    cx1, cy1, cx2, cy2 = 120, 160, W-120, 1230
    draw.rectangle([cx1, cy1, cx2, cy2], fill=(15, 23, 42), outline=(56, 189, 248), width=2)

    # Smooth Cursor Simulation
    cur_x = int(cx1 + 400 + 300 * math.sin(t * 1.5))
    cur_y = int(cy1 + 300 + 150 * math.cos(t * 1.2))
    draw.polygon([(cur_x, cur_y), (cur_x+25, cur_y+15), (cur_x+15, cur_y+25)], fill=(255, 255, 255))
    draw.ellipse([cur_x-20, cur_y-20, cur_x+20, cur_y+20], outline=(251, 191, 36), width=2)

    # Bottom Pill Subtitle
    draw.rectangle([120, 1260, W-120, 1390], fill=(16, 24, 40), outline=(251, 191, 36), width=2)
    draw.text((150, 1300), spoken_text, fill=(255, 255, 255))
    return img
