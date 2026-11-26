#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Master Cover Template 03 (MOD_COVER_TEMPLATE_03.py)
Theme: Quantum Computing, ZX-Calculus Graph Rewriting & Formal Z3 Proof (Google Quantum AI)
Standard: Rule 65 Tri-Standard (Typesetting Scroll + Hollywood Visuals + Official Gate)
Orchestration: Supreme Commander Jack Hu (HITL Supreme Sovereign) x Commander Xiaomi

Key Design Invariants:
1. 2560x1440 (16:9 QHD) Full-Bleed ACES 2.0 Superconducting Cryogenic Palette (#03071E -> #0A1128).
2. Quantum Specificity: ZX-Calculus Spider Graph visualizer, Clifford+T Lattice, and Z3 Formal Solver HUD.
3. 3-Step Space Defense Law:
   - Priority 1: Pure punchy technical assertions, zero redundant word bloat.
   - Priority 2: Precise spatial shifting with clean margins.
   - Priority 3: Strictly bounded typography with collision-free button clearances.
4. Rigid Commander Badge Isolation:
   - Width = 1480px (57.8% <= 68.0%), Height = 130px, Transform = translate(120, 1140).
   - Bottom Clearance = 1440 - (1140 + 130) = 170px >= 48px.
   - Id: commander-badge-container with Commander Jack Hu sacred attribution.
5. Chrome Headless HTML Wrapper rendering: Zero white borders, full bleed RGB.
"""

import os
import subprocess
import shutil

CHROME_BIN = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

def build_template_03_svg(cfg: dict) -> str:
    category_pill = cfg.get("category_pill", "GOOGLE QUANTUM AI // FAULT-TOLERANT CLIFFORD+T COMPILATION")
    hero_title = cfg.get("hero_title", "PHANToM GRID :: Google Quantum AI")
    hero_subtitle = cfg.get("hero_subtitle", "Verifiable Quantum Circuit Compilation via ZX-Calculus Graph Rewriting & Formal Z3 Equivalence Proof")

    # 3 Architecture Cards (Left)
    c1_tag = cfg.get("c1_tag", "01 // GRAPH COMPILER")
    c1_title = cfg.get("c1_title", "ZX-CALCULUS ENGINE")
    c1_desc = cfg.get("c1_desc", "Spider Fusion & Phase Teleportation")
    c1_pill = cfg.get("c1_pill", "LOCAL COMPLEMENTATION")

    c2_tag = cfg.get("c2_tag", "02 // GATE REDUCTION")
    c2_title = cfg.get("c2_title", "CLIFFORD+T LATTICE")
    c2_desc = cfg.get("c2_desc", "T-Count Minimization & Commutation")
    c2_pill = cfg.get("c2_pill", "FAULT-TOLERANT SYNTHESIS")

    c3_tag = cfg.get("c3_tag", "03 // FORMAL SOLVER")
    c3_title = cfg.get("c3_title", "Z3 SMT VERIFIER")
    c3_desc = cfg.get("c3_desc", "Unitary Matrix Equivalence Proof")
    c3_pill = cfg.get("c3_pill", "ZERO SEMANTIC DRIFT [100%]")

    # 4 Badges
    b1_val = cfg.get("b1_val", "ASIL-D")
    b1_lbl = cfg.get("b1_lbl", "Zero Split-Brain")
    b2_val = cfg.get("b2_val", "100.0% PROVEN")
    b2_lbl = cfg.get("b2_lbl", "Z3 SMT Invariant Proof")
    b3_val = cfg.get("b3_val", "50.0 GB FUSE")
    b3_lbl = cfg.get("b3_lbl", "Hardware Circuit Breaker")
    b4_val = cfg.get("b4_val", "0.00 MB")
    b4_lbl = cfg.get("b4_lbl", "Two-Pass ZDR Memory Purge")

    # Right HUD
    core_metric_val = cfg.get("core_metric_val", "42.8% OPT")
    core_metric_lbl = cfg.get("core_metric_lbl", "CLIFFORD+T T-COUNT REDUCTION")
    fn1 = cfg.get("fn1", "ZX-Calculus Spider Reduction: 1.68x Depth Optimization")
    fn2 = cfg.get("fn2", "Z3 SMT Equivalence Check: 8.4ms Verification Latency")

    # WORM Seal
    worm_hash = cfg.get("worm_hash", "0xAA8800FF9921")

    # Broadcast Title
    broadcast_title = cfg.get("broadcast_title", "PHANToM GRID :: QUANTUM CIRCUIT COMPILATION // ZERO CLOUD LEAKAGE // 100% OFFLINE AIR-GAPPED")

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2560 1440" width="2560" height="1440">
  <defs>
    <!-- Background Gradients -->
    <radialGradient id="q-bg-glow" cx="75%" cy="20%" r="85%">
      <stop offset="0%" stop-color="#1B0A36"/>
      <stop offset="35%" stop-color="#091438"/>
      <stop offset="70%" stop-color="#04091E"/>
      <stop offset="100%" stop-color="#02040E"/>
    </radialGradient>

    <linearGradient id="q-card-grad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0B1A3D" stop-opacity="0.88"/>
      <stop offset="100%" stop-color="#040C22" stop-opacity="0.96"/>
    </linearGradient>

    <linearGradient id="q-title-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FFFFFF"/>
      <stop offset="45%" stop-color="#38BDF8"/>
      <stop offset="80%" stop-color="#00F5FF"/>
      <stop offset="100%" stop-color="#F43F5E"/>
    </linearGradient>

    <linearGradient id="q-gold-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FDE68A"/>
      <stop offset="100%" stop-color="#F59E0B"/>
    </linearGradient>

    <linearGradient id="q-cyan-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#00F5FF"/>
      <stop offset="100%" stop-color="#38BDF8"/>
    </linearGradient>

    <linearGradient id="q-rose-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FB7185"/>
      <stop offset="100%" stop-color="#F43F5E"/>
    </linearGradient>
  </defs>

  <!-- Base Canvas -->
  <rect width="2560" height="1440" fill="url(#q-bg-glow)"/>

  <!-- Superconducting Waveguide Grid -->
  <g opacity="0.14" stroke="#38BDF8" stroke-width="1.5">
    <line x1="0" y1="160" x2="2560" y2="160"/>
    <line x1="0" y1="320" x2="2560" y2="320"/>
    <line x1="0" y1="480" x2="2560" y2="480"/>
    <line x1="0" y1="640" x2="2560" y2="640"/>
    <line x1="0" y1="800" x2="2560" y2="800"/>
    <line x1="0" y1="960" x2="2560" y2="960"/>
    <line x1="0" y1="1120" x2="2560" y2="1120"/>
    <line x1="0" y1="1280" x2="2560" y2="1280"/>
    
    <line x1="200" y1="0" x2="200" y2="1440"/>
    <line x1="400" y1="0" x2="400" y2="1440"/>
    <line x1="600" y1="0" x2="600" y2="1440"/>
    <line x1="800" y1="0" x2="800" y2="1440"/>
    <line x1="1000" y1="0" x2="1000" y2="1440"/>
    <line x1="1200" y1="0" x2="1200" y2="1440"/>
    <line x1="1400" y1="0" x2="1400" y2="1440"/>
    <line x1="1600" y1="0" x2="1600" y2="1440"/>
    <line x1="1800" y1="0" x2="1800" y2="1440"/>
    <line x1="2000" y1="0" x2="2000" y2="1440"/>
    <line x1="2200" y1="0" x2="2200" y2="1440"/>
    <line x1="2400" y1="0" x2="2400" y2="1440"/>
  </g>

  <!-- Accent Edge Rails -->
  <rect x="0" y="0" width="2560" height="8" fill="url(#q-cyan-grad)"/>
  <rect x="0" y="1432" width="2560" height="8" fill="url(#q-gold-grad)"/>

  <!-- ==================== TOP HERO CATEGORY & TITLES ==================== -->
  <g transform="translate(120, 85)">
    <!-- Category Pill: 880x72, rx=36 -->
    <rect x="0" y="0" width="880" height="72" rx="36" fill="#0C1D42" stroke="#00F5FF" stroke-width="2.5"/>
    <text x="440" y="46" fill="#00F5FF" font-family="Consolas, monospace" font-size="26" font-weight="bold" text-anchor="middle" letter-spacing="2">
      {category_pill}
    </text>

    <!-- Main Title -->
    <text x="0" y="160" fill="url(#q-title-grad)" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="68" font-weight="900" letter-spacing="-1">
      {hero_title}
    </text>

    <!-- Subtitle -->
    <text x="0" y="218" fill="#CBD5E1" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="32" font-weight="500">
      {hero_subtitle}
    </text>
  </g>

  <!-- ==================== 3 ARCHITECTURE CARDS (LEFT) ==================== -->
  <!-- Card 1 (x=120, y=360, w=490, h=340) -->
  <g transform="translate(120, 360)">
    <rect width="490" height="340" rx="16" fill="url(#q-card-grad)" stroke="#38BDF8" stroke-width="2"/>
    <rect x="0" y="0" width="490" height="8" rx="4" fill="#38BDF8"/>
    <text x="32" y="56" fill="#38BDF8" font-family="Consolas, monospace" font-size="28" font-weight="bold">{c1_tag}</text>
    <text x="32" y="122" fill="#FFFFFF" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="38" font-weight="800">{c1_title}</text>
    <text x="32" y="180" fill="#94A3B8" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="26" font-weight="500">{c1_desc}</text>
    <rect x="32" y="246" width="426" height="52" rx="26" fill="#061833" stroke="#38BDF8" stroke-width="1.8"/>
    <text x="245" y="280" fill="#00F5FF" font-family="Consolas, monospace" font-size="24" font-weight="bold" text-anchor="middle">{c1_pill}</text>
  </g>

  <!-- Card 2 (x=640, y=360, w=490, h=340) -->
  <g transform="translate(640, 360)">
    <rect width="490" height="340" rx="16" fill="url(#q-card-grad)" stroke="#F43F5E" stroke-width="2"/>
    <rect x="0" y="0" width="490" height="8" rx="4" fill="#F43F5E"/>
    <text x="32" y="56" fill="#F43F5E" font-family="Consolas, monospace" font-size="28" font-weight="bold">{c2_tag}</text>
    <text x="32" y="122" fill="#FFFFFF" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="38" font-weight="800">{c2_title}</text>
    <text x="32" y="180" fill="#94A3B8" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="26" font-weight="500">{c2_desc}</text>
    <rect x="32" y="246" width="426" height="52" rx="26" fill="#1C0614" stroke="#F43F5E" stroke-width="1.8"/>
    <text x="245" y="280" fill="#FB7185" font-family="Consolas, monospace" font-size="24" font-weight="bold" text-anchor="middle">{c2_pill}</text>
  </g>

  <!-- Card 3 (x=1160, y=360, w=490, h=340) -->
  <g transform="translate(1160, 360)">
    <rect width="490" height="340" rx="16" fill="url(#q-card-grad)" stroke="#10B981" stroke-width="2"/>
    <rect x="0" y="0" width="490" height="8" rx="4" fill="#10B981"/>
    <text x="32" y="56" fill="#10B981" font-family="Consolas, monospace" font-size="28" font-weight="bold">{c3_tag}</text>
    <text x="32" y="122" fill="#FFFFFF" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="38" font-weight="800">{c3_title}</text>
    <text x="32" y="180" fill="#94A3B8" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="26" font-weight="500">{c3_desc}</text>
    <rect x="32" y="246" width="426" height="52" rx="26" fill="#041E15" stroke="#10B981" stroke-width="1.8"/>
    <text x="245" y="280" fill="#10B981" font-family="Consolas, monospace" font-size="24" font-weight="bold" text-anchor="middle">{c3_pill}</text>
  </g>

  <!-- ==================== 4 METRIC BADGES (LEFT MID) ==================== -->
  <!-- Badge 1 (x=120, y=740, w=350, h=95) -->
  <g transform="translate(120, 740)">
    <rect width="350" height="95" rx="12" fill="#09142E" stroke="#38BDF8" stroke-width="2"/>
    <text x="175" y="42" fill="#00F5FF" font-family="Consolas, monospace" font-size="28" font-weight="bold" text-anchor="middle">{b1_val}</text>
    <text x="175" y="74" fill="#94A3B8" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="22" text-anchor="middle">{b1_lbl}</text>
  </g>

  <!-- Badge 2 (x=500, y=740, w=350, h=95) -->
  <g transform="translate(500, 740)">
    <rect width="350" height="95" rx="12" fill="#09142E" stroke="#10B981" stroke-width="2"/>
    <text x="175" y="42" fill="#10B981" font-family="Consolas, monospace" font-size="28" font-weight="bold" text-anchor="middle">{b2_val}</text>
    <text x="175" y="74" fill="#94A3B8" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="22" text-anchor="middle">{b2_lbl}</text>
  </g>

  <!-- Badge 3 (x=880, y=740, w=350, h=95) -->
  <g transform="translate(880, 740)">
    <rect width="350" height="95" rx="12" fill="#09142E" stroke="#F59E0B" stroke-width="2"/>
    <text x="175" y="42" fill="#F59E0B" font-family="Consolas, monospace" font-size="28" font-weight="bold" text-anchor="middle">{b3_val}</text>
    <text x="175" y="74" fill="#94A3B8" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="22" text-anchor="middle">{b3_lbl}</text>
  </g>

  <!-- Badge 4 (x=1260, y=740, w=390, h=95) -->
  <g transform="translate(1260, 740)">
    <rect width="390" height="95" rx="12" fill="#09142E" stroke="#A855F7" stroke-width="2"/>
    <text x="195" y="42" fill="#C084FC" font-family="Consolas, monospace" font-size="28" font-weight="bold" text-anchor="middle">{b4_val}</text>
    <text x="195" y="74" fill="#94A3B8" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="22" text-anchor="middle">{b4_lbl}</text>
  </g>

  <!-- ==================== RIGHT QUANTUM HUD & ZX-SPIDER MATRIX ==================== -->
  <!-- Upper Telemetry Box (x=1680, y=360, w=760, h=220) -->
  <g transform="translate(1680, 360)">
    <rect width="760" height="220" rx="16" fill="url(#q-card-grad)" stroke="#00F5FF" stroke-width="2"/>
    <text x="380" y="52" fill="#00F5FF" font-family="Consolas, monospace" font-size="28" font-weight="bold" text-anchor="middle" letter-spacing="1">
      {core_metric_lbl}
    </text>
    <text x="380" y="122" fill="url(#q-rose-grad)" font-family="Consolas, monospace" font-size="64" font-weight="900" text-anchor="middle">
      {core_metric_val}
    </text>
    <text x="380" y="166" fill="#E2E8F0" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="23" text-anchor="middle">
      {fn1}
    </text>
    <text x="380" y="198" fill="#94A3B8" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="22" text-anchor="middle">
      {fn2}
    </text>
  </g>

  <!-- Lower ZX-Calculus Spider Graph & Hardware Telemetry (x=1680, y=610, w=760, h=225) -->
  <!-- 610 + 225 = 835px, perfectly aligned horizontally with Left Badges bottom! -->
  <g transform="translate(1680, 610)">
    <rect width="760" height="225" rx="16" fill="url(#q-card-grad)" stroke="#F43F5E" stroke-width="2"/>
    
    <text x="32" y="38" fill="#F43F5E" font-family="Consolas, monospace" font-size="24" font-weight="bold" letter-spacing="1">
      ZX-CALCULUS SPIDER GRAPH &amp; NVML FUSE HUD
    </text>

    <!-- Mini ZX-Calculus Spider Graph Visualizer (Left side of lower HUD) -->
    <g transform="translate(32, 58)">
      <!-- Quantum Wires -->
      <line x1="15" y1="35" x2="165" y2="35" stroke="#38BDF8" stroke-width="2.5"/>
      <line x1="15" y1="85" x2="165" y2="85" stroke="#38BDF8" stroke-width="2.5"/>
      <line x1="50" y1="35" x2="130" y2="85" stroke="#F43F5E" stroke-width="2"/>
      <line x1="50" y1="85" x2="130" y2="35" stroke="#10B981" stroke-width="2"/>

      <!-- Z-Spiders (Green nodes) -->
      <circle cx="50" cy="35" r="14" fill="#10B981" stroke="#FFFFFF" stroke-width="2"/>
      <text x="50" y="40" fill="#000000" font-family="Consolas, monospace" font-size="12" font-weight="bold" text-anchor="middle">Z</text>

      <circle cx="130" cy="85" r="14" fill="#10B981" stroke="#FFFFFF" stroke-width="2"/>
      <text x="130" y="90" fill="#000000" font-family="Consolas, monospace" font-size="12" font-weight="bold" text-anchor="middle">Z</text>

      <!-- X-Spiders (Red/Rose nodes) -->
      <circle cx="50" cy="85" r="14" fill="#F43F5E" stroke="#FFFFFF" stroke-width="2"/>
      <text x="50" y="90" fill="#FFFFFF" font-family="Consolas, monospace" font-size="12" font-weight="bold" text-anchor="middle">X</text>

      <circle cx="130" cy="35" r="14" fill="#F43F5E" stroke="#FFFFFF" stroke-width="2"/>
      <text x="130" y="40" fill="#FFFFFF" font-family="Consolas, monospace" font-size="12" font-weight="bold" text-anchor="middle">X</text>
    </g>

    <!-- Hardware Bars & Metrics (Right side of lower HUD) -->
    <g transform="translate(230, 56)">
      <!-- Item 1: VRAM Circuit Breaker -->
      <text x="0" y="18" fill="#94A3B8" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="20">VRAM Breaker</text>
      <text x="490" y="18" fill="#10B981" font-family="Consolas, monospace" font-size="20" font-weight="bold" text-anchor="end">&le; 50.0 GB [18.5 GB]</text>
      <rect x="0" y="28" width="490" height="10" rx="5" fill="#051026"/>
      <rect x="0" y="28" width="180" height="10" rx="5" fill="#10B981"/>

      <!-- Item 2: ZDR Memory Residuals -->
      <text x="0" y="64" fill="#94A3B8" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="20">ZDR Residuals</text>
      <text x="490" y="64" fill="#00F5FF" font-family="Consolas, monospace" font-size="20" font-weight="bold" text-anchor="end">0.00 MB [CLEARED]</text>
      <rect x="0" y="74" width="490" height="10" rx="5" fill="#051026"/>
      <rect x="0" y="74" width="490" height="10" rx="5" fill="#00F5FF"/>

      <!-- Item 3: Air-Gapped Isolation (3-step law: pruned, fits with 90px margin) -->
      <text x="0" y="108" fill="#94A3B8" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="18">Air-Gapped Isolation</text>
      <text x="490" y="108" fill="#F59E0B" font-family="Consolas, monospace" font-size="18" font-weight="bold" text-anchor="end">0 Egress [HERMETIC]</text>
      <rect x="0" y="118" width="490" height="10" rx="5" fill="#051026"/>
      <rect x="0" y="118" width="490" height="10" rx="5" fill="#F59E0B"/>
    </g>

    <!-- Bottom Footnote -->
    <text x="380" y="206" fill="#64748B" font-family="Consolas, monospace" font-size="20" text-anchor="middle">
      Clifford+T Decomposition Latency: 12.8ms &bull; Zero Quantum Leakage
    </text>
  </g>

  <!-- ==================== COMMANDER BADGE (CONTAINER ID ASSERTED) ==================== -->
  <!-- Asserted by test_cover_image.py: id="commander-badge-container", rect width="1480" height="130", translate(120, 1140) -->
  <g id="commander-badge-container" transform="translate(120, 1140)">
    <rect width="1480" height="130" rx="16" fill="url(#q-card-grad)" stroke="#F59E0B" stroke-width="2.5"/>
    <text x="44" y="52" fill="url(#q-gold-grad)" font-family="Consolas, monospace" font-size="34" font-weight="bold" letter-spacing="1">
      SOLO ARCHITECT: Commander Jack Hu (HITL Supreme Sovereign)
    </text>
    <text x="44" y="98" fill="#E2E8F0" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="28" font-weight="500">
      ASIL-D ZERO-DRIFT STATE MACHINE • Z3 FORMAL EQUIVALENCE HARNESS
    </text>
    <!-- [VERIFIED] Button at x=1260, w=180, clearance = 160px -->
    <g transform="translate(1260, 42)">
      <rect width="180" height="52" rx="10" fill="#2E1A05" stroke="#F59E0B" stroke-width="2.5"/>
      <text x="90" y="34" fill="#F59E0B" font-family="Consolas, monospace" font-size="22" font-weight="bold" text-anchor="middle">&#10004; VERIFIED</text>
    </g>
  </g>

  <!-- ==================== WORM CRYPTOGRAPHIC SEAL ==================== -->
  <g transform="translate(1660, 1140)">
    <rect width="780" height="130" rx="16" fill="url(#q-card-grad)" stroke="#00F5FF" stroke-width="2.5"/>
    <text x="390" y="40" fill="#00F5FF" font-family="Consolas, monospace" font-size="28" font-weight="bold" text-anchor="middle" letter-spacing="1">
      WORM CRYPTOGRAPHIC PROOF
    </text>
    <text x="390" y="78" fill="#E2E8F0" font-family="Consolas, monospace" font-size="24" text-anchor="middle">
      HASH: {worm_hash}
    </text>
    <text x="390" y="110" fill="#10B981" font-family="Consolas, monospace" font-size="20" font-weight="bold" text-anchor="middle">
      &#10004; 100% AIR-GAPPED VERIFIED
    </text>
  </g>

  <!-- ==================== BROADCAST SAFE TITLE ==================== -->
  <text x="1280" y="1360" fill="#00F5FF" font-family="Consolas, monospace" font-size="30" font-weight="bold" text-anchor="middle" letter-spacing="1">
    {broadcast_title}
  </text>
</svg>"""
    return svg

def render_master_cover_03(cfg: dict, output_svg_path: str, output_png_path: str):
    svg_content = build_template_03_svg(cfg)

    os.makedirs(os.path.dirname(os.path.abspath(output_svg_path)), exist_ok=True)
    with open(output_svg_path, "w", encoding="utf-8") as f:
        f.write(svg_content)
    print(f">> Saved Master Cover 03 SVG: {output_svg_path}")

    html_wrapper_path = output_svg_path.replace(".svg", ".html")
    html_content = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  html, body {{ width: 2560px; height: 1440px; overflow: hidden; background: #03071E; }}
  svg {{ width: 2560px; height: 1440px; display: block; }}
</style>
</head>
<body>
{svg_content}
</body>
</html>"""
    with open(html_wrapper_path, "w", encoding="utf-8") as f:
        f.write(html_content)

    os.makedirs(os.path.dirname(os.path.abspath(output_png_path)), exist_ok=True)
    cmd = [
        CHROME_BIN,
        "--headless=new",
        "--disable-gpu",
        "--window-size=2560,1440",
        "--hide-scrollbars",
        f"--screenshot={os.path.abspath(output_png_path)}",
        os.path.abspath(html_wrapper_path)
    ]
    res = subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="ignore")
    if not os.path.exists(output_png_path) or os.path.getsize(output_png_path) < 10000:
        raise RuntimeError(f"Chrome Headless failed to render Master Cover 03 PNG: {res.stderr}")

    print(f">> Rendered Master Cover 03 PNG ({os.path.getsize(output_png_path)} bytes): {output_png_path}")

if __name__ == "__main__":
    test_cfg = {}
    test_svg = "test_cover_03.svg"
    test_png = "test_cover_03.png"
    render_master_cover_03(test_cfg, test_svg, test_png)
    print("Master Cover 03 self-test passed.")
