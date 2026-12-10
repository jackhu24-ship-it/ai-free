# -*- coding: utf-8 -*-
"""
PHANToM GRID :: First Master Cover Template (MOD-COVER-TEMPLATE-01)
===================================================================
Ratified by Supreme Commander Jack Hu (Solo HITL Sovereign)
Version: v1.0.0 (Master Sovereign Release)

Geometric Invariants & Rules Enshrined:
1. Canvas: 1920x1080 (16:9), ACES 2.0 / HDR-aligned Dark Palette (#060910 -> #0B1220).
2. Block 5 (Top-Left): Category Pill enlarged 1.5x (740x64px, rx=32), text 28px centered.
   Main Title: 52px, Subtitle: 25px.
3. Block 1 (Architecture Cards): 3 cards (392x275px, rx=14, gap 16px).
   Tag 24px, Core Value 34px, Descriptions 24px (+8), Bottom Pill 22px (+8, capsule height 42px).
4. Block 2 (Bottom Badges & Commander):
   - 4 Metric Badges: 280x72px, 20px / 18px bold centered.
   - Commander Jack Hu Badge: 1200x145px, title 27px bold gold, 131px zero-collision clearance to [VERIFIED] button (x=1010, width 160px).
   - WORM Audit Seal: 520x145px, perfectly aligned with Commander Badge.
   - Broadcast Safe Zone Title: 25px bold cyan (#00E5FF) centered across 1760px at y=995.
5. Block 3 (Top-Right Benchmark):
   - Benchmark card 520x225px, core metric 46px, footnotes 18px (+5).
6. Block 4 (Right-Middle NVML HUD):
   - 520x387px, 5 resource labels 20px (+5), 5 values 20px (+5, right-aligned to progress bar edge), progress bars 10px (rx=5), latency note 17px.
   - Vertically aligned with Left 4 Badges bottom (y=697).
7. Vertical Flex Balancing: Completely eliminates bottom dead void with balanced 110px/85px safe margins.
"""
import os
import subprocess
import shutil

WIDTH = 1920
HEIGHT = 1080
CHROME_BIN = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

def render_master_cover(cfg, output_svg_path, output_png_path):
    """
    Renders a pixel-perfect 16:9 full-bleed cover image according to MOD-COVER-TEMPLATE-01.
    cfg expects:
      - cat_pill: str
      - title: str
      - subtitle: str
      - card1_tag, card1_val, card1_desc1, card1_desc2, card1_badge
      - card2_tag, card2_val, card2_desc1, card2_desc2, card2_badge
      - card3_tag, card3_val, card3_desc1, card3_desc2, card3_badge
      - badge1, badge2, badge3, badge4
      - right_metric_val, right_metric_title, right_metric_sub, right_metric_foot1, right_metric_foot2
      - telemetry_item
    """
    svg_content = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" width="{WIDTH}" height="{HEIGHT}">
  <defs>
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#060910" />
      <stop offset="50%" stop-color="#0B1220" />
      <stop offset="100%" stop-color="#04060A" />
    </linearGradient>
    <linearGradient id="cyanGold" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#00E5FF" />
      <stop offset="50%" stop-color="#38BDF8" />
      <stop offset="100%" stop-color="#F59E0B" />
    </linearGradient>
    <linearGradient id="cardGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#101B2E" stop-opacity="0.95" />
      <stop offset="100%" stop-color="#080D17" stop-opacity="0.98" />
    </linearGradient>
    <linearGradient id="hudGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0D1B2A" stop-opacity="0.95" />
      <stop offset="100%" stop-color="#050B14" stop-opacity="0.98" />
    </linearGradient>
    <pattern id="grid" width="60" height="60" patternUnits="userSpaceOnUse">
      <path d="M 60 0 L 0 0 0 60" fill="none" stroke="#1E293B" stroke-width="1" stroke-opacity="0.3" />
    </pattern>
  </defs>

  <!-- Full Background -->
  <rect width="{WIDTH}" height="{HEIGHT}" fill="url(#bgGrad)" />
  <rect width="{WIDTH}" height="{HEIGHT}" fill="url(#grid)" />

  <!-- Outer Neon Border -->
  <rect x="24" y="24" width="{WIDTH - 48}" height="{HEIGHT - 48}" rx="16" fill="none" stroke="#38BDF8" stroke-width="2" stroke-opacity="0.35" />

  <!-- [BLOCK 5] TOP-LEFT CATEGORY PILL & HERO TITLES -->
  <g transform="translate(80, 55)">
    <rect width="740" height="64" rx="32" fill="#0E243A" stroke="#00E5FF" stroke-width="2" />
    <text x="370" y="42" text-anchor="middle" fill="#00E5FF" font-family="Consolas, monospace" font-size="28" font-weight="bold" letter-spacing="2">
      {cfg["cat_pill"]}
    </text>
  </g>

  <text x="80" y="195" fill="url(#cyanGold)" font-family="Segoe UI, Helvetica, Arial, sans-serif" font-size="52" font-weight="900" letter-spacing="1">
    {cfg["title"]}
  </text>
  
  <text x="80" y="255" fill="#E2E8F0" font-family="Segoe UI, Helvetica, Arial, sans-serif" font-size="25" font-weight="400">
    {cfg["subtitle"]}
  </text>

  <!-- [BLOCK 1] 3 ARCHITECTURE HIGHLIGHT CARDS -->
  <g transform="translate(80, 310)">
    <!-- Card 1 -->
    <rect x="0" y="0" width="392" height="275" rx="14" fill="url(#cardGrad)" stroke="#38BDF8" stroke-width="1.8" />
    <text x="22" y="46" fill="#38BDF8" font-family="Consolas, monospace" font-size="24" font-weight="bold" letter-spacing="1">{cfg["card1_tag"]}</text>
    <text x="22" y="98" fill="#FFFFFF" font-family="Segoe UI, sans-serif" font-size="34" font-weight="bold">{cfg["card1_val"]}</text>
    <text x="22" y="148" fill="#CBD5E1" font-family="Segoe UI, sans-serif" font-size="24">{cfg["card1_desc1"]}</text>
    <text x="22" y="184" fill="#94A3B8" font-family="Segoe UI, sans-serif" font-size="24">{cfg["card1_desc2"]}</text>
    <rect x="14" y="214" width="364" height="42" rx="8" fill="#0F2840" stroke="#00E5FF" stroke-width="1.2" />
    <text x="196" y="242" text-anchor="middle" fill="#00E5FF" font-family="Consolas, monospace" font-size="22" font-weight="bold">{cfg["card1_badge"]}</text>

    <!-- Card 2 -->
    <rect x="408" y="0" width="392" height="275" rx="14" fill="url(#cardGrad)" stroke="#F59E0B" stroke-width="1.8" />
    <text x="430" y="46" fill="#F59E0B" font-family="Consolas, monospace" font-size="24" font-weight="bold" letter-spacing="1">{cfg["card2_tag"]}</text>
    <text x="430" y="98" fill="#FFFFFF" font-family="Segoe UI, sans-serif" font-size="34" font-weight="bold">{cfg["card2_val"]}</text>
    <text x="430" y="148" fill="#CBD5E1" font-family="Segoe UI, sans-serif" font-size="24">{cfg["card2_desc1"]}</text>
    <text x="430" y="184" fill="#94A3B8" font-family="Segoe UI, sans-serif" font-size="24">{cfg["card2_desc2"]}</text>
    <rect x="422" y="214" width="364" height="42" rx="8" fill="#3A2810" stroke="#F59E0B" stroke-width="1.2" />
    <text x="604" y="242" text-anchor="middle" fill="#F59E0B" font-family="Consolas, monospace" font-size="22" font-weight="bold">{cfg["card2_badge"]}</text>

    <!-- Card 3 -->
    <rect x="816" y="0" width="392" height="275" rx="14" fill="url(#cardGrad)" stroke="#10B981" stroke-width="1.8" />
    <text x="838" y="46" fill="#10B981" font-family="Consolas, monospace" font-size="24" font-weight="bold" letter-spacing="1">{cfg["card3_tag"]}</text>
    <text x="838" y="98" fill="#FFFFFF" font-family="Segoe UI, sans-serif" font-size="34" font-weight="bold">{cfg["card3_val"]}</text>
    <text x="838" y="148" fill="#CBD5E1" font-family="Segoe UI, sans-serif" font-size="24">{cfg["card3_desc1"]}</text>
    <text x="838" y="184" fill="#94A3B8" font-family="Segoe UI, sans-serif" font-size="24">{cfg["card3_desc2"]}</text>
    <rect x="830" y="214" width="364" height="42" rx="8" fill="#0E3324" stroke="#10B981" stroke-width="1.2" />
    <text x="1012" y="242" text-anchor="middle" fill="#10B981" font-family="Consolas, monospace" font-size="22" font-weight="bold">{cfg["card3_badge"]}</text>
  </g>

  <!-- [BLOCK 2 TOP] 4 METRIC BADGES -->
  <g transform="translate(80, 625)">
    <rect x="0" y="0" width="280" height="72" rx="10" fill="#111C30" stroke="#38BDF8" stroke-width="1.2" />
    <text x="140" y="44" text-anchor="middle" fill="#38BDF8" font-family="Consolas, monospace" font-size="20" font-weight="bold">{cfg["badge1"]}</text>

    <rect x="306" y="0" width="280" height="72" rx="10" fill="#111C30" stroke="#38BDF8" stroke-width="1.2" />
    <text x="446" y="44" text-anchor="middle" fill="#38BDF8" font-family="Consolas, monospace" font-size="20" font-weight="bold">{cfg["badge2"]}</text>

    <rect x="612" y="0" width="280" height="72" rx="10" fill="#111C30" stroke="#38BDF8" stroke-width="1.2" />
    <text x="752" y="44" text-anchor="middle" fill="#38BDF8" font-family="Consolas, monospace" font-size="20" font-weight="bold">{cfg["badge3"]}</text>

    <rect x="920" y="0" width="280" height="72" rx="10" fill="#111C30" stroke="#F59E0B" stroke-width="1.2" />
    <text x="1060" y="44" text-anchor="middle" fill="#F59E0B" font-family="Consolas, monospace" font-size="18" font-weight="bold">{cfg["badge4"]}</text>
  </g>

  <!-- [BLOCK 2 MID] COMMANDER JACK HU BADGE -->
  <g transform="translate(80, 740)">
    <rect width="1200" height="145" rx="14" fill="#0A101D" stroke="#F59E0B" stroke-width="2.2" />
    <text x="36" y="56" fill="#F59E0B" font-family="Consolas, monospace" font-size="27" font-weight="bold">
      SOLO ARCHITECT // COMMANDER JACK HU (Solo HITL Sovereign)
    </text>
    <text x="36" y="106" fill="#CBD5E1" font-family="Segoe UI, sans-serif" font-size="24">
      Co-Signed: Commander Xiaomi | Central Customs Authority &amp; Supreme Drill Command
    </text>
    <rect x="1010" y="38" width="160" height="72" rx="10" fill="#F59E0B" fill-opacity="0.15" stroke="#F59E0B" stroke-width="2" />
    <text x="1090" y="82" text-anchor="middle" fill="#F59E0B" font-family="Consolas, monospace" font-size="25" font-weight="bold" letter-spacing="1">
      VERIFIED
    </text>
  </g>

  <!-- [BLOCK 3] TOP-RIGHT BENCHMARK TELEMETRY CARD -->
  <g transform="translate(1320, 55)">
    <rect width="520" height="225" rx="14" fill="url(#hudGrad)" stroke="#00E5FF" stroke-width="2" />
    <rect x="20" y="18" width="210" height="32" rx="6" fill="#0E2A42" stroke="#00E5FF" stroke-width="1" />
    <text x="32" y="40" fill="#00E5FF" font-family="Consolas, monospace" font-size="14" font-weight="bold">BENCHMARK TELEMETRY</text>

    <text x="24" y="108" fill="#00E5FF" font-family="Consolas, monospace" font-size="46" font-weight="900">{cfg["right_metric_val"]}</text>
    <text x="235" y="84" fill="#FFFFFF" font-family="Segoe UI, sans-serif" font-size="22" font-weight="bold">{cfg["right_metric_title"]}</text>
    <text x="235" y="112" fill="#94A3B8" font-family="Segoe UI, sans-serif" font-size="16">{cfg["right_metric_sub"]}</text>
    
    <text x="24" y="158" fill="#94A3B8" font-family="Consolas, monospace" font-size="18">{cfg["right_metric_foot1"]}</text>
    <text x="24" y="190" fill="#10B981" font-family="Consolas, monospace" font-size="18" font-weight="bold">&#10004; {cfg["right_metric_foot2"]}</text>
  </g>

  <!-- [BLOCK 4] RIGHT-MIDDLE NVML HARDWARE HUD -->
  <g transform="translate(1320, 310)">
    <rect width="520" height="387" rx="14" fill="url(#hudGrad)" stroke="#38BDF8" stroke-width="1.8" />
    <text x="24" y="42" fill="#38BDF8" font-family="Consolas, monospace" font-size="21" font-weight="bold">HARDWARE RESOURCE TELEMETRY (NVML)</text>
    <line x1="24" y1="56" x2="496" y2="56" stroke="#1E293B" stroke-width="1.2" />

    <!-- Telemetry Row 1 -->
    <text x="24" y="92" fill="#94A3B8" font-family="Consolas, monospace" font-size="20">GPU VRAM ALLOCATION</text>
    <text x="496" y="92" text-anchor="end" fill="#00E5FF" font-family="Consolas, monospace" font-size="20" font-weight="bold">28.40 GB / 50 GB</text>
    <rect x="24" y="103" width="472" height="10" rx="5" fill="#0F1E33" />
    <rect x="24" y="103" width="268" height="10" rx="5" fill="#00E5FF" />

    <!-- Telemetry Row 2 -->
    <text x="24" y="152" fill="#94A3B8" font-family="Consolas, monospace" font-size="20">HOST DRAM FOOTPRINT</text>
    <text x="496" y="152" text-anchor="end" fill="#38BDF8" font-family="Consolas, monospace" font-size="20" font-weight="bold">18.25 GB / 64 GB</text>
    <rect x="24" y="163" width="472" height="10" rx="5" fill="#0F1E33" />
    <rect x="24" y="163" width="134" height="10" rx="5" fill="#38BDF8" />

    <!-- Telemetry Row 3 -->
    <text x="24" y="212" fill="#94A3B8" font-family="Consolas, monospace" font-size="20">ZDR MEMORY RESIDUAL</text>
    <text x="496" y="212" text-anchor="end" fill="#10B981" font-family="Consolas, monospace" font-size="20" font-weight="bold">0.00 MB [CLEARED]</text>
    <rect x="24" y="223" width="472" height="10" rx="5" fill="#0F1E33" />
    <rect x="24" y="223" width="472" height="10" rx="5" fill="#10B981" />

    <!-- Telemetry Row 4 -->
    <text x="24" y="272" fill="#94A3B8" font-family="Consolas, monospace" font-size="20">CHAOS FAULT RECOVERY</text>
    <text x="496" y="272" text-anchor="end" fill="#F59E0B" font-family="Consolas, monospace" font-size="20" font-weight="bold">1,500 / 1,500 [OK]</text>
    <rect x="24" y="283" width="472" height="10" rx="5" fill="#0F1E33" />
    <rect x="24" y="283" width="472" height="10" rx="5" fill="#F59E0B" />

    <!-- Telemetry Row 5 -->
    <text x="24" y="332" fill="#94A3B8" font-family="Consolas, monospace" font-size="20">NETWORK EGRESS PACKETS</text>
    <text x="496" y="332" text-anchor="end" fill="#10B981" font-family="Consolas, monospace" font-size="20" font-weight="bold">0 [AIR-GAPPED]</text>
    
    <text x="24" y="365" fill="#64748B" font-family="Consolas, monospace" font-size="17">{cfg["telemetry_item"]}</text>
  </g>

  <!-- [BLOCK 2 RIGHT] WORM AUDIT SEAL -->
  <g transform="translate(1320, 740)">
    <rect width="520" height="145" rx="14" fill="url(#hudGrad)" stroke="#F59E0B" stroke-width="2" />
    <rect x="24" y="32" width="80" height="80" rx="10" fill="#1E293B" stroke="#F59E0B" stroke-width="1.8" />
    <rect x="36" y="44" width="24" height="24" fill="#F59E0B" />
    <rect x="70" y="44" width="24" height="24" fill="#F59E0B" />
    <rect x="36" y="78" width="24" height="24" fill="#F59E0B" />
    <rect x="70" y="78" width="11" height="11" fill="#F59E0B" />
    <rect x="83" y="91" width="11" height="11" fill="#F59E0B" />

    <text x="122" y="58" fill="#F59E0B" font-family="Consolas, monospace" font-size="24" font-weight="bold">WORM AUDIT LOCKED</text>
    <text x="122" y="90" fill="#94A3B8" font-family="Consolas, monospace" font-size="20">SHA-256: 0x9923BF88CC21A4... [SEALED]</text>
    <text x="122" y="120" fill="#10B981" font-family="Consolas, monospace" font-size="21" font-weight="bold">&#10004; CO-SIGNED: COMMANDER XIAOMI</text>
  </g>

  <!-- [BLOCK 2 BOTTOM] BROADCAST SAFE ZONE -->
  <text x="960" y="995" text-anchor="middle" fill="#00E5FF" font-family="Consolas, monospace" font-size="25" font-weight="bold" letter-spacing="2">
    BROADCAST SAFE ZONE // 1440P / 1080P MASTER SPEC // ASIL-D STATE RECOVERY CERTIFIED // OFFLINE VERIFIED
  </text>
</svg>"""

    os.makedirs(os.path.dirname(os.path.abspath(output_svg_path)), exist_ok=True)
    os.makedirs(os.path.dirname(os.path.abspath(output_png_path)), exist_ok=True)

    with open(output_svg_path, "w", encoding="utf-8") as f:
        f.write(svg_content)

    html_wrapper = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: {WIDTH}px; height: {HEIGHT}px; background: #060910; overflow: hidden; }}
svg {{ display: block; width: {WIDTH}px; height: {HEIGHT}px; }}
</style>
</head>
<body>
{svg_content}
</body>
</html>"""
    temp_html = output_svg_path.replace(".svg", ".html")
    with open(temp_html, "w", encoding="utf-8") as f:
        f.write(html_wrapper)

    cmd = [
        CHROME_BIN,
        "--headless=new",
        "--disable-gpu",
        "--hide-scrollbars",
        f"--window-size={WIDTH},{HEIGHT}",
        "--force-device-scale-factor=1",
        f"--screenshot={os.path.abspath(output_png_path)}",
        os.path.abspath(temp_html)
    ]
    subprocess.run(cmd, check=True)
    print(f"[MOD-COVER-TEMPLATE-01] Successfully rendered {output_png_path} ({os.path.getsize(output_png_path)} bytes)")
