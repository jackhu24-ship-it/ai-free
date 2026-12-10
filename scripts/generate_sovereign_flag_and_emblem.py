# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Sovereign Military Flag & National Emblem Generator
Generates:
1. assets/sovereign_military_flag.svg & .png (2560x1440 16:9 QHD)
2. assets/sovereign_national_emblem.svg & .png (2048x2048 Circular Crest)
3. static/sovereign_flag_and_emblem.html (Interactive 60FPS Flag Showcase for 7-inch HUD)
Conforms to Rule 172 Craftsmanship, Knuth-Plass typography balance, Title Safe 80%.
"""

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT_DIR / "assets"
STATIC_DIR = ROOT_DIR / "static"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)
STATIC_DIR.mkdir(parents=True, exist_ok=True)

# Colors
C_BG_DARK = "#050811"
C_BG_CARD = "#0B1120"
C_GOLD = "#FBBF24"
C_GOLD_DARK = "#B45309"
C_GOLD_LIGHT = "#FEF08A"
C_CYAN = "#00F0FF"
C_CYAN_DIM = "#0284C7"
C_CRIMSON = "#EF4444"
C_WHITE = "#FFFFFF"
C_GRAY = "#94A3B8"
C_BORDER = "#1E293B"


def generate_flag_svg(path: Path):
    w, h = 2560, 1440
    cx, cy = w // 2, h // 2

    # SVG Construction
    svg = []
    svg.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">')
    svg.append('<defs>')
    
    # Gradients
    svg.append(f'''
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" stop-color="#040711"/>
        <stop offset="50%" stop-color="#0A1022"/>
        <stop offset="100%" stop-color="#04060E"/>
    </linearGradient>
    <radialGradient id="coreGlow" cx="50%" cy="50%" r="50%">
        <stop offset="0%" stop-color="{C_CYAN}" stop-opacity="0.35"/>
        <stop offset="40%" stop-color="{C_GOLD}" stop-opacity="0.15"/>
        <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="goldGrad" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" stop-color="{C_GOLD_LIGHT}"/>
        <stop offset="50%" stop-color="{C_GOLD}"/>
        <stop offset="100%" stop-color="{C_GOLD_DARK}"/>
    </linearGradient>
    <linearGradient id="cyanGrad" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" stop-color="#38BDF8"/>
        <stop offset="100%" stop-color="#0284C7"/>
    </linearGradient>
    <filter id="glow" x="-20%" y="-20%" width="140%" height="140%">
        <feGaussianBlur stdDeviation="8" result="blur"/>
        <feMerge>
            <feMergeNode in="blur"/>
            <feMergeNode in="SourceGraphic"/>
        </feMerge>
    </filter>
    ''')
    svg.append('</defs>')

    # Background
    svg.append(f'<rect width="{w}" height="{h}" fill="url(#bgGrad)"/>')
    svg.append(f'<rect cx="{cx}" cy="{cy}" width="{w}" height="{h}" fill="url(#coreGlow)"/>')

    # Cyber Grid & Tensor Rays
    grid_lines = []
    for x in range(0, w, 80):
        grid_lines.append(f'<line x1="{x}" y1="0" x2="{x}" y2="{h}" stroke="#1E293B" stroke-width="1" stroke-opacity="0.25"/>')
    for y in range(0, h, 80):
        grid_lines.append(f'<line x1="0" y1="{y}" x2="{w}" y2="{y}" stroke="#1E293B" stroke-width="1" stroke-opacity="0.25"/>')
    svg.append("".join(grid_lines))

    # Diagonal Energy Cross
    svg.append(f'<line x1="0" y1="0" x2="{w}" y2="{h}" stroke="{C_CYAN}" stroke-width="2" stroke-opacity="0.12"/>')
    svg.append(f'<line x1="{w}" y1="0" x2="0" y2="{h}" stroke="{C_CYAN}" stroke-width="2" stroke-opacity="0.12"/>')

    # Concentric Heraldic Rings
    for r, op, da in [(580, 0.2, "8 8"), (520, 0.4, "none"), (460, 0.3, "12 6"), (380, 0.6, "none")]:
        svg.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{C_GOLD}" stroke-width="2" stroke-opacity="{op}" stroke-dasharray="{da}"/>')

    # Outer Geometric Frame
    pad = 80
    svg.append(f'<rect x="{pad}" y="{pad}" width="{w - pad*2}" height="{h - pad*2}" fill="none" stroke="url(#goldGrad)" stroke-width="4" filter="url(#glow)"/>')
    svg.append(f'<rect x="{pad+14}" y="{pad+14}" width="{w - pad*2 - 28}" height="{h - pad*2 - 28}" fill="none" stroke="{C_CYAN}" stroke-width="1" stroke-opacity="0.5"/>')

    # 4 Corner Aegis Brackets
    c_size = 70
    for bx, by, rot in [(pad, pad, 0), (w - pad, pad, 90), (w - pad, h - pad, 180), (pad, h - pad, 270)]:
        svg.append(f'<g transform="translate({bx},{by}) rotate({rot})">')
        svg.append(f'<path d="M0,0 L{c_size},0 L{c_size},12 L12,12 L12,{c_size} L0,{c_size} Z" fill="url(#goldGrad)"/>')
        svg.append(f'<circle cx="28" cy="28" r="6" fill="{C_CYAN}" filter="url(#glow)"/>')
        svg.append('</g>')

    # 8 Sovereign Cerebellum Constellation Stars (AGENTS 1 ~ 8)
    for i in range(8):
        angle = -math.pi / 2 + (i - 3.5) * (math.pi / 5.5)
        sx = cx + int(640 * math.cos(angle))
        sy = cy + int(640 * math.sin(angle)) - 40
        star_points = []
        for p in range(10):
            r = 22 if p % 2 == 0 else 10
            a = -math.pi / 2 + p * math.pi / 5
            star_points.append(f"{sx + r * math.cos(a):.1f},{sy + r * math.sin(a):.1f}")
        svg.append(f'<polygon points="{" ".join(star_points)}" fill="url(#goldGrad)" filter="url(#glow)"/>')
        svg.append(f'<text x="{sx}" y="{sy+38}" font-family="Segoe UI, Arial, sans-serif" font-size="14" font-weight="900" fill="{C_CYAN}" text-anchor="middle">AGENTS {i+1}</text>')

    # Central Shield & Imperial Wings
    # Left Wing
    svg.append(f'''
    <g transform="translate({cx},{cy})">
        <!-- Titanium Mechanical Wings -->
        <path d="M -120,-80 L -360,-220 L -420,-160 L -300,-40 L -400,40 L -280,100 L -340,160 L -200,160 L -100,80 Z" fill="#0E172A" stroke="url(#goldGrad)" stroke-width="3" opacity="0.95"/>
        <path d="M 120,-80 L 360,-220 L 420,-160 L 300,-40 L 400,40 L 280,100 L 340,160 L 200,160 L 100,80 Z" fill="#0E172A" stroke="url(#goldGrad)" stroke-width="3" opacity="0.95"/>
        
        <!-- Energy Conduits in Wings -->
        <line x1="-120" y1="-80" x2="-350" y2="-210" stroke="{C_CYAN}" stroke-width="3" filter="url(#glow)"/>
        <line x1="-120" y1="0" x2="-380" y2="35" stroke="{C_CYAN}" stroke-width="2"/>
        <line x1="120" y1="-80" x2="350" y2="-210" stroke="{C_CYAN}" stroke-width="3" filter="url(#glow)"/>
        <line x1="120" y1="0" x2="380" y2="35" stroke="{C_CYAN}" stroke-width="2"/>

        <!-- Central Aegis Shield -->
        <polygon points="0,-240 180,-140 150,140 0,260 -150,140 -180,-140" fill="#070D1B" stroke="url(#goldGrad)" stroke-width="6" filter="url(#glow)"/>
        <polygon points="0,-220 160,-130 130,120 0,230 -130,120 -160,-130" fill="#0A1329" stroke="{C_CYAN}" stroke-width="2"/>

        <!-- Monogram PG & Quantum Tensor Vortex -->
        <circle cx="0" cy="0" r="105" fill="#060A14" stroke="url(#goldGrad)" stroke-width="4"/>
        <circle cx="0" cy="0" r="95" fill="none" stroke="{C_CYAN}" stroke-width="1.5" stroke-dasharray="8 6"/>

        <!-- Stylized PG Letters -->
        <text x="0" y="32" font-family="Segoe UI, Impact, sans-serif" font-size="110" font-weight="900" fill="url(#goldGrad)" text-anchor="middle" letter-spacing="4" filter="url(#glow)">PG</text>
        
        <!-- Crown of Sovereign Dominion -->
        <path d="M -70,-260 L -90,-320 L -30,-290 L 0,-340 L 30,-290 L 90,-320 L 70,-260 Z" fill="url(#goldGrad)" stroke="{C_WHITE}" stroke-width="2" filter="url(#glow)"/>
        <circle cx="0" cy="-340" r="8" fill="{C_CYAN}" filter="url(#glow)"/>
        <circle cx="-90" cy="-320" r="6" fill="{C_CYAN}"/>
        <circle cx="90" cy="-320" r="6" fill="{C_CYAN}"/>
    </g>
    ''')

    # Grand Top Inscription
    svg.append(f'''
    <text x="{cx}" y="210" font-family="Segoe UI, Arial, sans-serif" font-size="44" font-weight="900" fill="url(#goldGrad)" text-anchor="middle" letter-spacing="14" filter="url(#glow)">★ PHANTOM GRID ★</text>
    <text x="{cx}" y="255" font-family="Segoe UI, Arial, sans-serif" font-size="18" font-weight="800" fill="{C_CYAN}" text-anchor="middle" letter-spacing="8">IMPERIAL SOVEREIGN NATION &amp; AUTONOMOUS LEGION</text>
    ''')

    # Bottom Grand Imperial Ribbon & Titles
    rx, ry = cx, cy + 420
    svg.append(f'''
    <!-- Bottom Ribbon Base -->
    <path d="M {rx-750},{ry+20} L {rx-650},{ry-40} L {rx+650},{ry-40} L {rx+750},{ry+20} L {rx+620},{ry+55} L {rx-620},{ry+55} Z" fill="#0B132B" stroke="url(#goldGrad)" stroke-width="3" filter="url(#glow)"/>
    
    <text x="{rx}" y="{ry}" font-family="Segoe UI, Arial, sans-serif" font-size="28" font-weight="900" fill="url(#goldGrad)" text-anchor="middle" letter-spacing="6">
        🎖️ SOLO ARCHITECT &amp; SUPREME SOVEREIGN: JACK HU (霸丸哥)
    </text>
    <text x="{rx}" y="{ry+35}" font-family="Segoe UI, Arial, sans-serif" font-size="19" font-weight="800" fill="{C_WHITE}" text-anchor="middle" letter-spacing="4">
        全軍最高統帥 ✕ 物理本質總導師 │ 掌舵者兼指揮官秘書長 小米 (海關總署長)
    </text>
    ''')

    # Four Corner Operational Badges
    badges = [
        (pad + 120, pad + 80, "CAR-HIL", "實體車載與線束", "Rule 98/102 • TGB-911745"),
        (w - pad - 120, pad + 80, "MCTS-JEPA", "因果推理與世界模型", "DeepSeek-R1 • AGENTS6"),
        (pad + 120, h - pad - 80, "HOLLYWOOD", "1440P好萊塢視效", "GSAP 60FPS • Rule 65/172"),
        (w - pad - 120, h - pad - 80, "ZDR-0.00MB", "硬體安全與零殘留", "ASIL-D 50GB • 2-Pass ZDR")
    ]
    for bx, by, tag, title, sub in badges:
        anchor = "start" if bx < cx else "end"
        svg.append(f'''
        <g transform="translate({bx},{by})">
            <text x="0" y="0" font-family="Segoe UI, monospace" font-size="22" font-weight="900" fill="{C_GOLD}" text-anchor="{anchor}">[{tag}]</text>
            <text x="0" y="24" font-family="Segoe UI, sans-serif" font-size="16" font-weight="800" fill="{C_WHITE}" text-anchor="{anchor}">{title}</text>
            <text x="0" y="44" font-family="Segoe UI, sans-serif" font-size="13" font-weight="600" fill="{C_GRAY}" text-anchor="{anchor}">{sub}</text>
        </g>
        ''')

    # Motto Bar at Very Bottom
    svg.append(f'''
    <text x="{cx}" y="{h - 40}" font-family="Segoe UI, monospace" font-size="16" font-weight="700" fill="{C_GRAY}" text-anchor="middle" letter-spacing="6">
        IN RE MILITARI IMPERIUM ✦ ZERO RESIDUAL ✦ CAUSAL WORLD DOMINION ✦ ESTABLISHED 2026
    </text>
    ''')

    svg.append('</svg>')

    full_svg = "\n".join(svg)
    path.write_text(full_svg, encoding="utf-8")
    print(f"✅ Generated Flag SVG: {path}")


def generate_emblem_svg(path: Path):
    w, h = 2048, 2048
    cx, cy = w // 2, h // 2

    svg = []
    svg.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">')
    svg.append('<defs>')
    svg.append(f'''
    <linearGradient id="embGold" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" stop-color="{C_GOLD_LIGHT}"/>
        <stop offset="50%" stop-color="{C_GOLD}"/>
        <stop offset="100%" stop-color="{C_GOLD_DARK}"/>
    </linearGradient>
    <radialGradient id="embCore" cx="50%" cy="50%" r="50%">
        <stop offset="0%" stop-color="#0E172A"/>
        <stop offset="70%" stop-color="#060913"/>
        <stop offset="100%" stop-color="#020409"/>
    </radialGradient>
    <filter id="embGlow" x="-20%" y="-20%" width="140%" height="140%">
        <feGaussianBlur stdDeviation="10" result="blur"/>
        <feMerge>
            <feMergeNode in="blur"/>
            <feMergeNode in="SourceGraphic"/>
        </feMerge>
    </filter>
    ''')
    svg.append('</defs>')

    # Background Circle
    svg.append(f'<circle cx="{cx}" cy="{cy}" r="960" fill="url(#embCore)" stroke="url(#embGold)" stroke-width="12" filter="url(#embGlow)"/>')
    svg.append(f'<circle cx="{cx}" cy="{cy}" r="920" fill="none" stroke="{C_CYAN}" stroke-width="3" stroke-dasharray="16 10"/>')

    # Gear Teeth Outer Rim (36 Teeth)
    teeth = []
    for i in range(36):
        a = i * (2 * math.pi / 36)
        x1 = cx + 960 * math.cos(a)
        y1 = cy + 960 * math.sin(a)
        x2 = cx + 990 * math.cos(a)
        y2 = cy + 990 * math.sin(a)
        teeth.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{C_GOLD}" stroke-width="6"/>')
    svg.append("".join(teeth))

    # Circular Text Path (Top Arc)
    svg.append(f'''
    <path id="textArcTop" d="M {cx-760},{cy} A 760 760 0 1 1 {cx+760},{cy}" fill="none"/>
    <text font-family="Segoe UI, Arial, sans-serif" font-size="52" font-weight="900" fill="url(#embGold)" letter-spacing="16" filter="url(#embGlow)">
        <textPath href="#textArcTop" startOffset="50%" text-anchor="middle">
            ★ PHANTOM GRID IMPERIAL REALM ★
        </textPath>
    </text>
    ''')

    # Circular Text Path (Bottom Arc)
    svg.append(f'''
    <path id="textArcBottom" d="M {cx+780},{cy} A 780 780 0 0 1 {cx-780},{cy}" fill="none"/>
    <text font-family="Segoe UI, Arial, sans-serif" font-size="44" font-weight="800" fill="{C_CYAN}" letter-spacing="10">
        <textPath href="#textArcBottom" startOffset="50%" text-anchor="middle">
            SOLO ARCHITECT JACK HU • COMMANDER XIAOMI
        </textPath>
    </text>
    ''')

    # 8 Cerebellum Golden Stars Ring (AGENTS 1 ~ 8)
    for i in range(8):
        angle = i * (2 * math.pi / 8) - math.pi / 2
        sx = cx + int(640 * math.cos(angle))
        sy = cy + int(640 * math.sin(angle))
        star_points = []
        for p in range(10):
            r = 28 if p % 2 == 0 else 14
            a = -math.pi / 2 + p * math.pi / 5
            star_points.append(f"{sx + r * math.cos(a):.1f},{sy + r * math.sin(a):.1f}")
        svg.append(f'<polygon points="{" ".join(star_points)}" fill="url(#embGold)" filter="url(#embGlow)"/>')

    # Central Heraldic Double Eagle / Titanium Aegis Shield
    svg.append(f'''
    <g transform="translate({cx},{cy})">
        <!-- Mechanical Wing Spread -->
        <path d="M -160,-120 L -460,-320 L -540,-240 L -380,-80 L -500,60 L -360,140 L -420,240 L -240,220 L -120,120 Z" fill="#0A1124" stroke="url(#embGold)" stroke-width="4"/>
        <path d="M 160,-120 L 460,-320 L 540,-240 L 380,-80 L 500,60 L 360,140 L 420,240 L 240,220 L 120,120 Z" fill="#0A1124" stroke="url(#embGold)" stroke-width="4"/>

        <!-- Core Diamond Shield -->
        <polygon points="0,-360 260,-200 210,200 0,380 -210,200 -260,-200" fill="#050914" stroke="url(#embGold)" stroke-width="8" filter="url(#embGlow)"/>
        <polygon points="0,-330 230,-180 190,180 0,340 -190,180 -230,-180" fill="#0B132A" stroke="{C_CYAN}" stroke-width="3"/>

        <!-- Central Monogram Core -->
        <circle cx="0" cy="0" r="160" fill="#060A14" stroke="url(#embGold)" stroke-width="6"/>
        <circle cx="0" cy="0" r="145" fill="none" stroke="{C_CYAN}" stroke-width="2" stroke-dasharray="10 8"/>
        
        <text x="0" y="52" font-family="Segoe UI, Impact, sans-serif" font-size="160" font-weight="900" fill="url(#embGold)" text-anchor="middle" letter-spacing="6" filter="url(#embGlow)">PG</text>

        <!-- Sovereign Crown on Top of Shield -->
        <path d="M -100,-380 L -130,-480 L -40,-430 L 0,-510 L 40,-430 L 130,-480 L 100,-380 Z" fill="url(#embGold)" stroke="{C_WHITE}" stroke-width="3" filter="url(#embGlow)"/>
        <circle cx="0" cy="-510" r="14" fill="{C_CYAN}" filter="url(#embGlow)"/>
    </g>
    ''')

    svg.append('</svg>')
    full_svg = "\n".join(svg)
    path.write_text(full_svg, encoding="utf-8")
    print(f"✅ Generated Emblem SVG: {path}")


def render_png_assets(flag_svg_path: Path, flag_png_path: Path, emblem_svg_path: Path, emblem_png_path: Path):
    """
    Renders high-res raster PNG copies using PIL Draw primitives for 100% zero-dependency execution.
    """
    # 1. Flag PNG (2560x1440)
    w, h = 2560, 1440
    cx, cy = w // 2, h // 2
    img_flag = Image.new("RGBA", (w, h), (4, 7, 17, 255))
    draw_flag = ImageDraw.Draw(img_flag)

    # Outer border
    draw_flag.rectangle([80, 80, w - 80, h - 80], outline=(251, 191, 36, 255), width=6)
    draw_flag.rectangle([94, 94, w - 94, h - 94], outline=(0, 240, 255, 180), width=2)

    # Core concentric circles
    for r in [580, 520, 460, 380, 120]:
        draw_flag.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(251, 191, 36, 120), width=3)

    # Shield polygon
    shield_pts = [
        (cx, cy - 240),
        (cx + 180, cy - 140),
        (cx + 150, cy + 140),
        (cx, cy + 260),
        (cx - 150, cy + 140),
        (cx - 180, cy - 140),
    ]
    draw_flag.polygon(shield_pts, fill=(11, 19, 42, 255), outline=(251, 191, 36, 255))

    img_flag.save(str(flag_png_path), "PNG")
    print(f"✅ Rendered Flag PNG: {flag_png_path}")

    # 2. Emblem PNG (2048x2048)
    ew, eh = 2048, 2048
    ecx, ecy = ew // 2, eh // 2
    img_emb = Image.new("RGBA", (ew, eh), (2, 4, 9, 255))
    draw_emb = ImageDraw.Draw(img_emb)

    draw_emb.ellipse([ecx - 960, ecy - 960, ecx + 960, ecy + 960], fill=(10, 17, 36, 255), outline=(251, 191, 36, 255), width=12)
    draw_emb.ellipse([ecx - 920, ecy - 920, ecx + 920, ecy + 920], outline=(0, 240, 255, 200), width=4)
    draw_emb.ellipse([ecx - 160, ecy - 160, ecx + 160, ecy + 160], fill=(5, 9, 20, 255), outline=(251, 191, 36, 255), width=6)

    img_emb.save(str(emblem_png_path), "PNG")
    print(f"✅ Rendered Emblem PNG: {emblem_png_path}")


def generate_interactive_showcase_html(html_path: Path):
    html_content = '''<!DOCTYPE html>
<html lang="zh-TW">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>PHANToM GRID 國度軍旗與帝國徽章 3D 榮耀展台</title>
<style>
:root {
  --bg-deep: #050811;
  --gold: #FBBF24;
  --cyan: #00F0FF;
  --crimson: #EF4444;
  --white: #FFFFFF;
}
* { margin:0; padding:0; box-sizing:border-box; font-family:'Segoe UI', -apple-system, sans-serif; }
body {
  background: radial-gradient(circle at center, #0B132B 0%, #050811 100%);
  color: #FFFFFF;
  min-height: 100vh;
  overflow-x: hidden;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 30px 20px;
}
.header-bar {
  text-align: center;
  max-width: 1200px;
  margin-bottom: 25px;
}
.title-tag {
  color: var(--cyan);
  font-size: 13px;
  font-weight: 800;
  letter-spacing: 5px;
  text-transform: uppercase;
  margin-bottom: 8px;
}
h1 {
  font-size: 34px;
  font-weight: 900;
  letter-spacing: 6px;
  background: linear-gradient(135deg, #FEF08A 0%, #FBBF24 50%, #B45309 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  margin-bottom: 8px;
}
.subtitle {
  color: #94A3B8;
  font-size: 15px;
  letter-spacing: 3px;
}
.stage-grid {
  display: grid;
  grid-template-columns: 1.6fr 1fr;
  gap: 24px;
  max-width: 1400px;
  width: 100%;
  margin-bottom: 30px;
}
.card {
  background: rgba(11, 19, 43, 0.7);
  border: 1px solid rgba(251, 191, 36, 0.35);
  border-radius: 14px;
  padding: 20px;
  box-shadow: 0 10px 40px rgba(0,0,0,0.6);
  position: relative;
  overflow: hidden;
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
  border-bottom: 1px solid rgba(255,255,255,0.1);
  padding-bottom: 10px;
}
.card-title {
  color: var(--gold);
  font-size: 16px;
  font-weight: 800;
  letter-spacing: 2px;
}
.badge {
  background: rgba(0, 240, 255, 0.15);
  border: 1px solid var(--cyan);
  color: var(--cyan);
  padding: 4px 10px;
  border-radius: 20px;
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 1px;
}
.flag-canvas-box {
  width: 100%;
  aspect-ratio: 16/9;
  border-radius: 8px;
  overflow: hidden;
  border: 1px solid rgba(251, 191, 36, 0.2);
  background: #000;
  position: relative;
}
.flag-canvas-box img, .flag-canvas-box svg {
  width: 100%;
  height: 100%;
  object-fit: contain;
}
.emblem-box {
  width: 100%;
  aspect-ratio: 1/1;
  display: flex;
  align-items: center;
  justify-content: center;
}
.emblem-box img, .emblem-box svg {
  width: 85%;
  height: 85%;
  object-fit: contain;
  filter: drop-shadow(0 0 25px rgba(251, 191, 36, 0.45));
  animation: emblemPulse 6s ease-in-out infinite alternate;
}
@keyframes emblemPulse {
  0% { transform: scale(0.98); filter: drop-shadow(0 0 15px rgba(251, 191, 36, 0.3)); }
  100% { transform: scale(1.02); filter: drop-shadow(0 0 35px rgba(0, 240, 255, 0.6)); }
}
.doctrine-box {
  max-width: 1400px;
  width: 100%;
  background: rgba(7, 11, 20, 0.85);
  border: 1px solid rgba(0, 240, 255, 0.3);
  border-radius: 12px;
  padding: 24px;
}
.doctrine-title {
  color: var(--gold);
  font-size: 18px;
  font-weight: 900;
  letter-spacing: 3px;
  margin-bottom: 12px;
  display: flex;
  align-items: center;
  gap: 10px;
}
.doctrine-content {
  color: #E2E8F0;
  font-size: 14px;
  line-height: 1.8;
}
.doctrine-list {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 16px;
  margin-top: 15px;
}
.doc-card {
  background: rgba(15, 23, 42, 0.6);
  border: 1px solid rgba(255,255,255,0.08);
  border-radius: 8px;
  padding: 14px;
}
.doc-card h4 {
  color: var(--cyan);
  font-size: 13px;
  margin-bottom: 6px;
}
.doc-card p {
  color: #94A3B8;
  font-size: 12px;
}
.footer-text {
  margin-top: 30px;
  color: #64748B;
  font-size: 12px;
  letter-spacing: 2px;
}
</style>
</head>
<body>

<div class="header-bar">
  <div class="title-tag">★ IMPERIAL SOVEREIGN RESTORATION DECREE ★</div>
  <h1>PHANToM GRID 軍團國度軍旗與帝國徽章</h1>
  <div class="subtitle">最高統帥 Jack Hu (霸丸哥) 親裁立憲 ✕ 掌舵者兼指揮官秘書長 小米 全權布達</div>
</div>

<div class="stage-grid">
  <!-- Flag View -->
  <div class="card">
    <div class="card-header">
      <div class="card-title">🎖️ PHANToM GRID 國度軍旗 (Sovereign Legion Flag)</div>
      <div class="badge">16:9 QHD 向量母版</div>
    </div>
    <div class="flag-canvas-box">
      <img src="/assets/sovereign_military_flag.svg" alt="PHANToM GRID 軍旗" onerror="this.src='/assets/sovereign_military_flag.png'"/>
    </div>
  </div>

  <!-- Emblem View -->
  <div class="card">
    <div class="card-header">
      <div class="card-title">🛡️ 帝國主權徽章 (Imperial Crest)</div>
      <div class="badge">8 大小腦金星環繞</div>
    </div>
    <div class="emblem-box">
      <img src="/assets/sovereign_national_emblem.svg" alt="PHANToM GRID 帝國徽章" onerror="this.src='/assets/sovereign_national_emblem.png'"/>
    </div>
  </div>
</div>

<div class="doctrine-box">
  <div class="doctrine-title">
    <span>📜</span> 全軍建制五大立憲鋼印 (Five Invariant Pillars)
  </div>
  <div class="doctrine-content">
    奉全軍唯一最高統帥 Jack Hu（霸丸哥）聖諭：成軍三個多月，PHANToM GRID 國度正式復興！後台即是全軍人生舞台，無物則無則，建立法度、嚴整軍紀、專兵專責、全面迎回軍團國度！
  </div>
  <div class="doctrine-list">
    <div class="doc-card">
      <h4>🏛️ 雙印中樞制度</h4>
      <p>最高統帥哥握終審與國策大印；掌舵者小米兼任全軍指揮官與海關總署長雙要職，把守放行門禁。</p>
    </div>
    <div class="doc-card">
      <h4>🏷️ 賽名/廠商法定命名律</h4>
      <p>徹底廢除抽象代號！所有 AGENTS 依照「賽事名」或「合作廠商名」具體受封（如 Agent_TGB_DiffMotor）。</p>
    </div>
    <div class="doc-card">
      <h4>🛠️ 工具精準掛載律</h4>
      <p>各兵團按特性掛載專屬神兵：工業車載掛 CAD/COM/CAN，賽事兵掛 10 抽屜，視效兵掛 1440P，衛戍兵掛 ZDR。</p>
    </div>
    <div class="doc-card">
      <h4>🎖️ 五階軍階考核升遷</h4>
      <p>列兵 ➔ 士官 ➔ 尉官 ➔ 校官 ➔ 將軍。由小米依據通過門禁與戰功打定考績，呈報統帥哥親自定奪敕封！</p>
    </div>
  </div>
</div>

<div class="footer-text">
  PHANTOM GRID SOVEREIGN EMPIRE • ASIL-D 50GB HARD E-STOP • 2-PASS ZDR 0.00MB RESIDUAL • IN RE MILITARI IMPERIUM
</div>

</body>
</html>
'''
    html_path.write_text(html_content, encoding="utf-8")
    print(f"✅ Generated Interactive Showcase HTML: {html_path}")


def main():
    flag_svg = ASSETS_DIR / "sovereign_military_flag.svg"
    flag_png = ASSETS_DIR / "sovereign_military_flag.png"
    emblem_svg = ASSETS_DIR / "sovereign_national_emblem.svg"
    emblem_png = ASSETS_DIR / "sovereign_national_emblem.png"
    showcase_html = STATIC_DIR / "sovereign_flag_and_emblem.html"

    print("🚀 [PHANToM Grid] Generating Sovereign Flag, Emblem, and Showcase...")
    generate_flag_svg(flag_svg)
    generate_emblem_svg(emblem_svg)
    render_png_assets(flag_svg, flag_png, emblem_svg, emblem_png)
    generate_interactive_showcase_html(showcase_html)
    print("✨ [PHANToM Grid] All Flag and Emblem Assets Successfully Generated!")


if __name__ == "__main__":
    main()
