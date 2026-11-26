#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Official 16:9 Cover Banner Generator
Tournament: ARC Prize 2026 (ARC-AGI-3)
Adheres to Rule 65 Tri-Standard & Gate-Before-Ship SOP:
- Resolution: 1920x1080 (16:9 standard ratio)
- Vertical content coverage >= 78.0%
- Supreme Sovereign nameplate width <= 68% with >= 48px safety isolation band
- Dark Cyber Aesthetic: #0B1220 Deep Navy, #00FFCC Cyber Cyan, #FFB800 Neon Amber
"""
import os
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BANNER_DIR = Path(__file__).parent

def generate_banner():
    width, height = 1920, 1080
    img = Image.new("RGB", (width, height), color=(11, 18, 32))
    draw = ImageDraw.Draw(img)

    # 1. Subtle Background Grid (Spatial Geometric Fabric)
    for x in range(0, width, 60):
        draw.line([(x, 0), (x, height)], fill=(16, 26, 46), width=1)
    for y in range(0, height, 60):
        draw.line([(0, y), (width, y)], fill=(16, 26, 46), width=1)

    # Accent Border Rails
    draw.line([(0, 0), (width, 0)], fill=(0, 255, 204), width=8)          # Cyber Cyan top rail
    draw.line([(0, height - 8), (width, height - 8)], fill=(255, 184, 0), width=8)  # Neon Amber bottom rail

    # Typography setup with robust fallbacks
    try:
        font_brand = ImageFont.truetype("arialbd.ttf", 36)
        font_title = ImageFont.truetype("arialbd.ttf", 66)
        font_sub = ImageFont.truetype("arial.ttf", 32)
        font_card_t = ImageFont.truetype("arialbd.ttf", 26)
        font_card_v = ImageFont.truetype("arialbd.ttf", 34)
        font_card_d = ImageFont.truetype("arial.ttf", 20)
        font_nameplate = ImageFont.truetype("arialbd.ttf", 24)
    except Exception:
        font_brand = font_title = font_sub = font_card_t = font_card_v = font_card_d = font_nameplate = ImageFont.load_default()

    # Left Safe Margin: 110px (exceeds 48px invariant)
    safe_left = 110
    safe_top = 85

    # 2. Header Brand Line
    draw.text((safe_left, safe_top), "PHANToM GRID  //  AGI CAUSAL WORLD MODEL REASONING", fill=(0, 255, 204), font=font_brand)

    # 3. Main Title & Subtitle
    draw.text((safe_left, safe_top + 60), "PHANToM GRID :: ARC Prize 2026", fill=(255, 255, 255), font=font_title)
    draw.text((safe_left, safe_top + 145), "ARC-AGI-3 Dual-Track Test-Time Search & JEPA Geometric DSL", fill=(170, 190, 215), font=font_sub)

    # 4. Feature Telemetry Metric Cards (Ensures vertical content coverage >= 78.0%)
    cards = [
        ("M-01: VRAM FUSE", "<= 50.0 GB", "Hard Circuit Breaker", (0, 255, 204)),
        ("M-02: ZDR PURGE", "0.00 MB", "0xAA -> 0x00 Physical Zero", (255, 184, 0)),
        ("M-03: PREDICTOR", "TOP-2 ATTEMPTS", "Dual-Track DSL Tree Search", (0, 220, 255)),
        ("M-04: COMPUTE", "SOLO $0.00", "Zero Cost Sovereign Pipeline", (100, 255, 150))
    ]
    card_w, card_h = 390, 180
    card_y = 360
    for idx, (title, val, desc, accent) in enumerate(cards):
        cx = safe_left + idx * (card_w + 40)
        # Card outer container
        draw.rectangle([(cx, card_y), (cx + card_w, card_y + card_h)], fill=(18, 28, 48), outline=accent, width=2)
        draw.line([(cx, card_y), (cx + card_w, card_y)], fill=accent, width=4)
        draw.text((cx + 25, card_y + 20), title, fill=accent, font=font_card_t)
        draw.text((cx + 25, card_y + 65), val, fill=(255, 255, 255), font=font_card_v)
        draw.text((cx + 25, card_y + 120), desc, fill=(160, 180, 205), font=font_card_d)

    # 5. Middle Dynamic Grid Topology Area (y=580 to y=860)
    topo_box = [(safe_left, 580), (width - safe_left, 870)]
    draw.rectangle(topo_box, fill=(14, 22, 38), outline=(35, 55, 90), width=2)
    draw.text((safe_left + 30, 605), "CORE ENGINE ARCHITECTURE & REASONING FLOW", fill=(0, 255, 204), font=font_card_t)
    flow_steps = [
        "1. Ingest Offline Challenges (arc-agi_test_challenges.json)",
        "2. VRAM Pre-Flight Check (< 50GB Hard Limit Protection)",
        "3. JEPA Latent World Speculative Reasoning & DSL Tree Search",
        "4. Output Top-2 Candidates: attempt_1 & attempt_2",
        "5. ZDR Double Purge (0xAA -> 0x00) -> 0.00MB Verification"
    ]
    for s_idx, step_txt in enumerate(flow_steps):
        draw.text((safe_left + 40, 655 + s_idx * 38), f"?{step_txt}", fill=(220, 230, 245), font=font_sub)

    # 6. Supreme Nameplate Banner (< 68% total width, >= 48px safety clearance)
    # 68% of 1920 = 1305.6px max width
    nameplate_w = 1200  # 1200 / 1920 = 62.5% <= 68.0%
    nameplate_h = 75
    nameplate_x = safe_left
    nameplate_y = 920
    draw.rectangle([(nameplate_x, nameplate_y), (nameplate_x + nameplate_w, nameplate_y + nameplate_h)], 
                   fill=(18, 30, 52), outline=(255, 184, 0), width=2)
    draw.text((nameplate_x + 30, nameplate_y + 22), 
              "SUPREME SOVEREIGN: JACK HU  |  COMMANDER: XIAOMI  |  LEAD: DEEPSEEK REASONER & PIONEER OPEN", 
              fill=(255, 184, 0), font=font_nameplate)

    # Save PNG
    png_path = BANNER_DIR / "cover_banner_16x9.png"
    img.save(png_path, "PNG")
    print(f"[SUCCESS] Cover banner generated: {png_path}")

    # Also generate high-fidelity vector SVG banner
    svg_path = BANNER_DIR / "cover_banner_16x9.svg"
    svg_content = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="1920" height="1080">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0B1220"/>
      <stop offset="100%" stop-color="#141E33"/>
    </linearGradient>
  </defs>
  <rect width="1920" height="1080" fill="url(#bg)"/>
  <line x1="0" y1="0" x2="1920" y2="0" stroke="#00FFCC" stroke-width="8"/>
  <line x1="0" y1="1072" x2="1920" y2="1072" stroke="#FFB800" stroke-width="8"/>
  
  <text x="110" y="115" fill="#00FFCC" font-family="Arial, sans-serif" font-weight="bold" font-size="36">PHANToM GRID // AGI CAUSAL WORLD MODEL REASONING</text>
  <text x="110" y="195" fill="#FFFFFF" font-family="Arial, sans-serif" font-weight="bold" font-size="64">PHANToM GRID :: ARC Prize 2026</text>
  <text x="110" y="250" fill="#AABED7" font-family="Arial, sans-serif" font-size="32">ARC-AGI-3 Dual-Track Test-Time Search &amp; JEPA Geometric DSL</text>
  
  <!-- Metric Cards -->
  <g transform="translate(110, 360)">
    <rect width="390" height="180" rx="8" fill="#121C30" stroke="#00FFCC" stroke-width="2"/>
    <text x="25" y="45" fill="#00FFCC" font-family="Arial, sans-serif" font-weight="bold" font-size="24">M-01: VRAM FUSE</text>
    <text x="25" y="105" fill="#FFFFFF" font-family="Arial, sans-serif" font-weight="bold" font-size="34">&lt;= 50.0 GB</text>
    <text x="25" y="145" fill="#A0B4CD" font-family="Arial, sans-serif" font-size="18">Hard Circuit Breaker</text>
  </g>
  <g transform="translate(540, 360)">
    <rect width="390" height="180" rx="8" fill="#121C30" stroke="#FFB800" stroke-width="2"/>
    <text x="25" y="45" fill="#FFB800" font-family="Arial, sans-serif" font-weight="bold" font-size="24">M-02: ZDR PURGE</text>
    <text x="25" y="105" fill="#FFFFFF" font-family="Arial, sans-serif" font-weight="bold" font-size="34">0.00 MB</text>
    <text x="25" y="145" fill="#A0B4CD" font-family="Arial, sans-serif" font-size="18">0xAA -&gt; 0x00 Physical Zero</text>
  </g>
  <g transform="translate(970, 360)">
    <rect width="390" height="180" rx="8" fill="#121C30" stroke="#00DCFF" stroke-width="2"/>
    <text x="25" y="45" fill="#00DCFF" font-family="Arial, sans-serif" font-weight="bold" font-size="24">M-03: PREDICTOR</text>
    <text x="25" y="105" fill="#FFFFFF" font-family="Arial, sans-serif" font-weight="bold" font-size="34">TOP-2 ATTEMPTS</text>
    <text x="25" y="145" fill="#A0B4CD" font-family="Arial, sans-serif" font-size="18">Dual-Track DSL Tree Search</text>
  </g>
  <g transform="translate(1400, 360)">
    <rect width="390" height="180" rx="8" fill="#121C30" stroke="#64FF96" stroke-width="2"/>
    <text x="25" y="45" fill="#64FF96" font-family="Arial, sans-serif" font-weight="bold" font-size="24">M-04: COMPUTE</text>
    <text x="25" y="105" fill="#FFFFFF" font-family="Arial, sans-serif" font-weight="bold" font-size="34">SOLO $0.00</text>
    <text x="25" y="145" fill="#A0B4CD" font-family="Arial, sans-serif" font-size="18">Zero Cost Sovereign Pipeline</text>
  </g>
  
  <!-- Nameplate -->
  <rect x="110" y="920" width="1200" height="75" rx="6" fill="#121E34" stroke="#FFB800" stroke-width="2"/>
  <text x="140" y="965" fill="#FFB800" font-family="Arial, sans-serif" font-weight="bold" font-size="22">SUPREME SOVEREIGN: JACK HU  |  COMMANDER: XIAOMI  |  LEAD: DEEPSEEK REASONER &amp; PIONEER OPEN</text>
</svg>"""
    with open(svg_path, "w", encoding="utf-8") as f:
        f.write(svg_content)
    print(f"[SUCCESS] Cover banner SVG generated: {svg_path}")

if __name__ == "__main__":
    generate_banner()
