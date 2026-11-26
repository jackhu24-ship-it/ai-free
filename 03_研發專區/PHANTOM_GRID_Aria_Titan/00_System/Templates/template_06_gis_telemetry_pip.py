"""
PHANToM GRID :: TEMPLATE-06 (Spatial Physics & Live Cam PIP Flagship Video Generator)
Reverse-Engineered from HackFW MADE 3rd Place Winner (Sigilint GIS & Sensor Monitor).
Features:
- Left 62% Viewport: 3D Spatial Manifold, Dynamic Contour Mesh, Joint Raycasting
- Right 38% Drawer: Live Hardware Telemetry, Latency < 8.5ms, VRAM Watermark
- Lower-Right PIP: Presenter Video / Live Cam Badge with Audio Spectrum Waveform
- Bottom 135px Safe Zone: Sentence-Locked 38pt Subtitles with Title Safe Guarantee
- Standard: Rule 65 Tri-Standard, Rule 86 Official Closing, Rule 93 -28dB Ambient Bed
"""

import os, sys, math, json, subprocess
from PIL import Image, ImageDraw, ImageFont

W, H = 2560, 1440

def get_fonts():
    try:
        font_title = ImageFont.truetype("arialbd.ttf", 46)
        font_sub = ImageFont.truetype("arial.ttf", 26)
        font_card_title = ImageFont.truetype("arialbd.ttf", 30)
        font_body = ImageFont.truetype("arial.ttf", 22)
        font_telemetry = ImageFont.truetype("consola.ttf", 22)
        font_badge = ImageFont.truetype("arialbd.ttf", 20)
        font_subtitle = ImageFont.truetype("arialbd.ttf", 36)
    except:
        font_title = font_sub = font_card_title = font_body = font_telemetry = font_badge = font_subtitle = ImageFont.load_default()
    return font_title, font_sub, font_card_title, font_body, font_telemetry, font_badge, font_subtitle

font_title, font_sub, font_card_title, font_body, font_telemetry, font_badge, font_subtitle = get_fonts()

def render_frame_06(act_idx, total_acts, title, subtitle_text, spoken_text, frame_i, total_frames, telemetry_data, pip_speaker="COMMANDER XIAOMI"):
    img = Image.new("RGB", (W, H), (9, 14, 26))
    draw = ImageDraw.Draw(img)
    t = frame_i / 30.0

    # 1. Background Grid & Space Mesh
    for x in range(0, W, 80):
        draw.line([(x, 0), (x, H)], fill=(16, 24, 40), width=1)
    for y in range(0, H, 80):
        draw.line([(0, y), (W, y)], fill=(16, 24, 40), width=1)

    # 2. Top Header & HUD Progress
    draw.rectangle([50, 35, W-50, 140], fill=(15, 23, 42), outline=(0, 229, 255), width=2)
    badge_text = f"ACT {act_idx}/{total_acts} :: SPATIAL PIP"
    draw.rectangle([70, 52, 380, 122], fill=(13, 148, 136), outline=(45, 212, 191), width=2)
    draw.text((90, 72), badge_text, fill=(255, 255, 255), font=font_card_title)
    draw.text((410, 52), title, fill=(255, 255, 255), font=font_title)
    draw.text((410, 104), "3D SPATIAL PHYSICS & LIVE TELEMETRY WORKBENCH", fill=(0, 229, 255), font=font_sub)

    # Progress bar
    prog = frame_i / max(1, total_frames)
    draw.rectangle([50, 140, 50 + int((W-100)*prog), 146], fill=(251, 191, 36))

    # 3. Left Spatial Viewport (62% width: 50 -> 1560)
    vx1, vy1, vx2, vy2 = 50, 165, 1560, 1250
    draw.rectangle([vx1, vy1, vx2, vy2], fill=(12, 19, 36), outline=(56, 189, 248), width=2)
    draw.rectangle([vx1, vy1, vx2, vy1+50], fill=(19, 30, 54))
    draw.text((vx1+25, vy1+12), "3D SPATIAL MANIFOLD & OPTICAL HAND TRACKING VIEWPORT", fill=(255, 255, 255), font=font_card_title)

    # Draw dynamic 3D contours / concentric ripples
    cx, cy = (vx1 + vx2)//2, (vy1 + vy2)//2 + 20
    for r in range(60, 480, 60):
        pulse_r = r + int(12 * math.sin(t * 3.0 + r))
        draw.ellipse([cx - pulse_r, cy - pulse_r * 0.55, cx + pulse_r, cy + pulse_r * 0.55], outline=(30, 58, 95), width=2)
    
    # Dynamic optical hand tracking rays
    hx, hy = cx + int(140 * math.cos(t * 1.5)), cy + int(70 * math.sin(t * 1.8))
    draw.line([(cx, cy), (hx, hy)], fill=(251, 191, 36), width=3)
    draw.ellipse([hx-14, hy-14, hx+14, hy+14], fill=(245, 158, 11), outline=(255, 255, 255), width=2)
    draw.text((hx+25, hy-10), "WebXR Joint Ray [Pinch]", fill=(251, 191, 36), font=font_badge)

    # 4. Right Telemetry Drawer (38% width: 1590 -> 2510)
    dx1, dy1, dx2, dy2 = 1590, 165, 2510, 830
    draw.rectangle([dx1, dy1, dx2, dy2], fill=(15, 23, 42), outline=(139, 92, 246), width=2)
    draw.rectangle([dx1, dy1, dx2, dy1+50], fill=(28, 25, 56))
    draw.text((dx1+25, dy1+12), "LIVE SENSOR & KINEMATIC TELEMETRY", fill=(255, 255, 255), font=font_card_title)

    ty = dy1 + 75
    for k, v in telemetry_data.items():
        draw.text((dx1+25, ty), f"[{k}]", fill=(167, 139, 250), font=font_telemetry)
        draw.text((dx1+300, ty), str(v), fill=(52, 211, 153), font=font_telemetry)
        ty += 38

    # 5. Lower-Right Live PIP Presenter Cam (1590 -> 2510, 855 -> 1250)
    px1, py1, px2, py2 = 1590, 855, 2510, 1250
    draw.rectangle([px1, py1, px2, py2], fill=(8, 12, 20), outline=(52, 211, 153), width=2)
    draw.rectangle([px1, py1, px2, py1+45], fill=(16, 40, 30))
    # Pulsing red recording dot
    rec_pulse = (int(t * 2) % 2 == 0)
    draw.ellipse([px1+20, py1+14, px1+34, py1+28], fill=(239, 68, 68) if rec_pulse else (150, 30, 30))
    draw.text((px1+45, py1+10), f"LIVE CAM PIP // {pip_speaker}", fill=(255, 255, 255), font=font_badge)

    # Audio spectrum bar simulation
    for i in range(24):
        bx = px1 + 30 + i * 36
        bar_h = int(25 + 40 * abs(math.sin(t * 8.0 + i * 0.4)))
        draw.rectangle([bx, py2 - 35 - bar_h, bx + 22, py2 - 35], fill=(52, 211, 153))

    draw.text((px1+35, py1+70), "SPEECH LOCK: 0.00ms JITTER-FREE", fill=(156, 163, 175), font=font_badge)
    draw.text((px1+35, py1+105), "AUDIO SPECTRUM: EBU R128 (-28dB BED)", fill=(156, 163, 175), font=font_badge)

    # 6. Bottom Title Safe Subtitle Area (50 -> 2510, 1270 -> 1410)
    draw.rectangle([50, 1270, W-50, 1405], fill=(12, 18, 30), outline=(251, 191, 36), width=2)
    draw.rectangle([70, 1282, 340, 1320], fill=(217, 119, 6))
    draw.text((85, 1288), "PRESENTER VOICE", fill=(255, 255, 255), font=font_badge)

    # Multi-line subtitle wrap
    words = spoken_text.split()
    lines = []
    curr = []
    for w in words:
        curr.append(w)
        if len(" ".join(curr)) > 85:
            lines.append(" ".join(curr))
            curr = []
    if curr:
        lines.append(" ".join(curr))

    sub_y = 1328
    for l in lines[:2]:
        draw.text((85, sub_y), l, fill=(255, 255, 255), font=font_subtitle)
        sub_y += 38

    return img
