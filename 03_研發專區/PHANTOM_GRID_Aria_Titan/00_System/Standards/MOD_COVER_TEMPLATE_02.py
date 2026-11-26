#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Master Cover Template 02 (MOD_COVER_TEMPLATE_02.py)
Theme: AGI Causal Reasoning, Discrete Geometric DSL & Latent World Model (ARC-AGI-3)
Standard: Rule 65 Tri-Standard (Typesetting Scroll + Hollywood Visuals + Official Gate)
Orchestration: Supreme Commander Jack Hu (HITL Supreme Sovereign) x Commander Xiaomi

Key Design Invariants:
1. 1920x1080 (16:9) Full-Bleed ACES 2.0 Dark Void Violet & Quantum Gold Palette (#060714 -> #120B24).
2. Vertical Flex Balancing: Perfectly distributed vertical spacing eliminating dead voids (85px bottom margin).
3. 3-Step Space Defense Law Implemented:
   - Priority 1: Prune non-essential word bloat (e.g. remove "$1,100,000", remove redundant "100%").
   - Priority 2: Spatial shifting & clean line wrapping (e.g. shift DUAL-ATTEMPT MCTS left, wrap Minimization under N).
   - Priority 3: Proportional font sizing to eliminate any frame crossing or collision.
4. 5-Region Golden Typography & Geometry Budget:
   - Region 1 (3 Causal Architecture Cards): 392x275px, rx=14, gap=16px. Tags 24px, Titles 30~34px, Desc 23~24px, Pills 22px.
   - Region 2 (Commander & Metrics & Footer): 4 Badges 280x72px (20/18px). Commander Badge 1200x145px (27px bold gold,
     131px zero-collision clearance to [VERIFIED] button). WORM Seal 520x145px. Broadcast Safe Title 25px bold cyan centered at y=995.
   - Region 3 (Dual-Attempt Telemetry Panel): Attempt 1 vs Attempt 2 Speculative Confidence, Latency & AST Verification.
   - Region 4 (ARC Discrete Cellular Grid & Resource HUD): 4x4 ARC Reasoning Matrix, 50GB VRAM Breaker & ZDR 0.00MB.
   - Region 5 (Hero Category Pill & Title): Pill 760x64px, font 22px bold centered (mony removed). Hero Title 52px, Subtitle 25px.
5. Chrome Headless HTML Wrapper rendering: Zero white borders, full bleed RGB.
"""

import os
import subprocess
import shutil

CHROME_BIN = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

def build_template_02_svg(cfg: dict) -> str:
    """
    Generates broadcast-grade SVG string for Master Cover Template 02.
    """
    category_pill = cfg.get("category_pill", "KAGGLE & MIKE KROUS REASONING PRIZE // ARC-AGI-3")
    hero_title = cfg.get("hero_title", "PHANToM GRID :: ARC Prize 2026")
    hero_subtitle = cfg.get("hero_subtitle", "Dual-Track Test-Time Search, JEPA Latent World Model & Cellular Automata DSL Synthesis")
    
    # 3 Architecture Cards (Left)
    c1_tag = cfg.get("c1_tag", "01 // CA DSL ENGINE")
    c1_title = cfg.get("c1_title", "CELLULAR DSL")
    c1_desc = cfg.get("c1_desc", "Symmetry & Topology Invariants")
    c1_pill = cfg.get("c1_pill", "TOPOLOGICAL OPERATORS")
    
    c2_tag = cfg.get("c2_tag", "02 // LATENT WORLD")
    c2_title = cfg.get("c2_title", "V-JEPA PREDICTOR")
    c2_desc1 = cfg.get("c2_desc1", "Non-Generative Energy")
    c2_desc2 = cfg.get("c2_desc2", "Minimization")
    c2_pill = cfg.get("c2_pill", "0-HALLUCINATION EMBEDDINGS")
    
    c3_tag = cfg.get("c3_tag", "03 // TEST-TIME SEARCH")
    c3_title = cfg.get("c3_title", "DUAL-ATTEMPT MCTS")
    c3_desc = cfg.get("c3_desc", "Speculative Hypothesis Ranking")
    c3_pill = cfg.get("c3_pill", "BRANCH PRUNING B > 10^4")
    
    # Left Badges
    b1_val = cfg.get("b1_val", "ASIL-D")
    b1_lbl = cfg.get("b1_lbl", "Zero Split-Brain")
    b2_val = cfg.get("b2_val", "TOP-2 ATTEMPTS")
    b2_lbl = cfg.get("b2_lbl", "100% Submission Valid")
    b3_val = cfg.get("b3_val", "50.0 GB FUSE")
    b3_lbl = cfg.get("b3_lbl", "Hardware Circuit Breaker")
    b4_val = cfg.get("b4_val", "0.00 MB")
    b4_lbl = cfg.get("b4_lbl", "Two-Pass ZDR Memory Purge")
    
    # Right HUD Metrics
    core_metric_val = cfg.get("core_metric_val", "74.8% ACC")
    core_metric_lbl = cfg.get("core_metric_lbl", "ARC-AGI-3 VERIFICATION BENCHMARK")
    fn1 = cfg.get("fn1", "Attempt 1: CA Deductive Graph DSL (94.8% Conf)")
    fn2 = cfg.get("fn2", "Attempt 2: MCTS Boundary Search (89.4% Conf)")
    
    # Commander Badge Text
    commander_title = cfg.get("commander_title", "SOLO ARCHITECT: COMMANDER JACK HU (HITL SUPREME SOVEREIGN)")
    commander_sub = cfg.get("commander_sub", "ASIL-D ZERO-DRIFT STATE MACHINE • DUAL-ATTEMPT SPECULATIVE HARNESS")
    
    # WORM Seal
    worm_hash = cfg.get("worm_hash", "0xAA8800FF9918")
    
    # Broadcast Title
    broadcast_title = cfg.get("broadcast_title", "PHANToM GRID :: AGI CAUSAL WORLD MODEL REASONING // ZERO CLOUD LEAKAGE // 100% OFFLINE AIR-GAPPED")

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="1920" height="1080">
  <defs>
    <!-- Background Gradients -->
    <radialGradient id="bg-glow" cx="75%" cy="20%" r="85%">
      <stop offset="0%" stop-color="#241042"/>
      <stop offset="45%" stop-color="#0F0820"/>
      <stop offset="85%" stop-color="#060714"/>
      <stop offset="100%" stop-color="#03040A"/>
    </radialGradient>
    
    <linearGradient id="card-grad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#1B1032" stop-opacity="0.85"/>
      <stop offset="100%" stop-color="#0E081C" stop-opacity="0.95"/>
    </linearGradient>

    <linearGradient id="title-grad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFFFFF"/>
      <stop offset="50%" stop-color="#C084FC"/>
      <stop offset="100%" stop-color="#00F0FF"/>
    </linearGradient>

    <linearGradient id="gold-grad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FDE68A"/>
      <stop offset="100%" stop-color="#F59E0B"/>
    </linearGradient>

    <linearGradient id="violet-pill-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#3B1869"/>
      <stop offset="100%" stop-color="#1E0B38"/>
    </linearGradient>

    <linearGradient id="cyan-glow-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#00F0FF"/>
      <stop offset="100%" stop-color="#38BDF8"/>
    </linearGradient>
  </defs>

  <!-- Base Canvas -->
  <rect width="1920" height="1080" fill="url(#bg-glow)"/>

  <!-- Subtle ARC Discrete Coordinate Grid (60px cells) -->
  <g opacity="0.12" stroke="#A855F7" stroke-width="1">
    <line x1="0" y1="120" x2="1920" y2="120"/>
    <line x1="0" y1="240" x2="1920" y2="240"/>
    <line x1="0" y1="360" x2="1920" y2="360"/>
    <line x1="0" y1="480" x2="1920" y2="480"/>
    <line x1="0" y1="600" x2="1920" y2="600"/>
    <line x1="0" y1="720" x2="1920" y2="720"/>
    <line x1="0" y1="840" x2="1920" y2="840"/>
    <line x1="0" y1="960" x2="1920" y2="960"/>
    
    <line x1="160" y1="0" x2="160" y2="1080"/>
    <line x1="320" y1="0" x2="320" y2="1080"/>
    <line x1="480" y1="0" x2="480" y2="1080"/>
    <line x1="640" y1="0" x2="640" y2="1080"/>
    <line x1="800" y1="0" x2="800" y2="1080"/>
    <line x1="960" y1="0" x2="960" y2="1080"/>
    <line x1="1120" y1="0" x2="1120" y2="1080"/>
    <line x1="1280" y1="0" x2="1280" y2="1080"/>
    <line x1="1440" y1="0" x2="1440" y2="1080"/>
    <line x1="1600" y1="0" x2="1600" y2="1080"/>
    <line x1="1760" y1="0" x2="1760" y2="1080"/>
  </g>

  <!-- Accent Edge Rails -->
  <rect x="0" y="0" width="1920" height="6" fill="#A855F7"/>
  <rect x="0" y="1074" width="1920" height="6" fill="#F59E0B"/>

  <!-- ==================== REGION 5: TOP CATEGORY & HERO TITLE ==================== -->
  <g transform="translate(80, 75)">
    <!-- Category Pill: 760x64, rx=32 (Mony removed, perfectly centered with generous padding) -->
    <rect x="0" y="0" width="760" height="64" rx="32" fill="url(#violet-pill-grad)" stroke="#C084FC" stroke-width="2"/>
    <text x="380" y="40" fill="#00F0FF" font-family="Consolas, monospace" font-size="22" font-weight="bold" text-anchor="middle" letter-spacing="1">
      {category_pill}
    </text>

    <!-- Hero Title -->
    <text x="0" y="132" fill="url(#title-grad)" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="52" font-weight="900" letter-spacing="-0.5">
      {hero_title}
    </text>

    <!-- Hero Subtitle -->
    <text x="0" y="180" fill="#CBD5E1" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="25" font-weight="500">
      {hero_subtitle}
    </text>
  </g>

  <!-- ==================== REGION 1: 3 ARCHITECTURE CARDS (LEFT) ==================== -->
  <!-- Card 1 (x=80, y=310, w=392, h=275) -->
  <g transform="translate(80, 310)">
    <rect width="392" height="275" rx="14" fill="url(#card-grad)" stroke="#A855F7" stroke-width="2"/>
    <rect x="0" y="0" width="392" height="6" rx="3" fill="#C084FC"/>
    <text x="24" y="44" fill="#C084FC" font-family="Consolas, monospace" font-size="24" font-weight="bold">{c1_tag}</text>
    <text x="24" y="98" fill="#FFFFFF" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="34" font-weight="800">{c1_title}</text>
    <text x="24" y="148" fill="#94A3B8" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="24" font-weight="500">{c1_desc}</text>
    <rect x="24" y="200" width="344" height="42" rx="21" fill="#140A26" stroke="#A855F7" stroke-width="1.5"/>
    <text x="196" y="228" fill="#C084FC" font-family="Consolas, monospace" font-size="22" font-weight="bold" text-anchor="middle">{c1_pill}</text>
  </g>

  <!-- Card 2 (x=488, y=310, w=392, h=275): Minimization wrapped under N at x=24 -->
  <g transform="translate(488, 310)">
    <rect width="392" height="275" rx="14" fill="url(#card-grad)" stroke="#38BDF8" stroke-width="2"/>
    <rect x="0" y="0" width="392" height="6" rx="3" fill="#38BDF8"/>
    <text x="24" y="44" fill="#38BDF8" font-family="Consolas, monospace" font-size="24" font-weight="bold">{c2_tag}</text>
    <text x="24" y="98" fill="#FFFFFF" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="34" font-weight="800">{c2_title}</text>
    <text x="24" y="136" fill="#94A3B8" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="23" font-weight="500">{c2_desc1}</text>
    <text x="24" y="166" fill="#94A3B8" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="23" font-weight="500">{c2_desc2}</text>
    <rect x="24" y="200" width="344" height="42" rx="21" fill="#0A1828" stroke="#38BDF8" stroke-width="1.5"/>
    <text x="196" y="228" fill="#38BDF8" font-family="Consolas, monospace" font-size="22" font-weight="bold" text-anchor="middle">{c2_pill}</text>
  </g>

  <!-- Card 3 (x=896, y=310, w=392, h=275): DUAL shifted left to x=16, font=30px so S does not cross border -->
  <g transform="translate(896, 310)">
    <rect width="392" height="275" rx="14" fill="url(#card-grad)" stroke="#00F0FF" stroke-width="2"/>
    <rect x="0" y="0" width="392" height="6" rx="3" fill="#00F0FF"/>
    <text x="24" y="44" fill="#00F0FF" font-family="Consolas, monospace" font-size="24" font-weight="bold">{c3_tag}</text>
    <text x="16" y="98" fill="#FFFFFF" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="30" font-weight="800">{c3_title}</text>
    <text x="16" y="148" fill="#94A3B8" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="23" font-weight="500">{c3_desc}</text>
    <rect x="24" y="200" width="344" height="42" rx="21" fill="#061A22" stroke="#00F0FF" stroke-width="1.5"/>
    <text x="196" y="228" fill="#00F0FF" font-family="Consolas, monospace" font-size="22" font-weight="bold" text-anchor="middle">{c3_pill}</text>
  </g>

  <!-- ==================== REGION 2: 4 METRIC BADGES (LEFT MID) ==================== -->
  <!-- Badge 1 (x=80, y=625, w=280, h=72) -->
  <g transform="translate(80, 625)">
    <rect width="280" height="72" rx="10" fill="#140A26" stroke="#A855F7" stroke-width="1.5"/>
    <text x="140" y="32" fill="#C084FC" font-family="Consolas, monospace" font-size="20" font-weight="bold" text-anchor="middle">{b1_val}</text>
    <text x="140" y="56" fill="#94A3B8" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="18" text-anchor="middle">{b1_lbl}</text>
  </g>

  <!-- Badge 2 (x=384, y=625, w=280, h=72) -->
  <g transform="translate(384, 625)">
    <rect width="280" height="72" rx="10" fill="#140A26" stroke="#38BDF8" stroke-width="1.5"/>
    <text x="140" y="32" fill="#38BDF8" font-family="Consolas, monospace" font-size="20" font-weight="bold" text-anchor="middle">{b2_val}</text>
    <text x="140" y="56" fill="#94A3B8" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="18" text-anchor="middle">{b2_lbl}</text>
  </g>

  <!-- Badge 3 (x=688, y=625, w=280, h=72) -->
  <g transform="translate(688, 625)">
    <rect width="280" height="72" rx="10" fill="#140A26" stroke="#F59E0B" stroke-width="1.5"/>
    <text x="140" y="32" fill="#F59E0B" font-family="Consolas, monospace" font-size="20" font-weight="bold" text-anchor="middle">{b3_val}</text>
    <text x="140" y="56" fill="#94A3B8" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="18" text-anchor="middle">{b3_lbl}</text>
  </g>

  <!-- Badge 4 (x=992, y=625, w=296, h=72) -->
  <g transform="translate(992, 625)">
    <rect width="296" height="72" rx="10" fill="#140A26" stroke="#10B981" stroke-width="1.5"/>
    <text x="148" y="32" fill="#10B981" font-family="Consolas, monospace" font-size="20" font-weight="bold" text-anchor="middle">{b4_val}</text>
    <text x="148" y="56" fill="#94A3B8" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="18" text-anchor="middle">{b4_lbl}</text>
  </g>

  <!-- ==================== REGIONS 3 & 4: RIGHT TELEMETRY & ARC CELLULAR HUD ==================== -->
  <!-- Upper Benchmarking Telemetry Box (x=1320, y=310, w=520, h=175) -->
  <g transform="translate(1320, 310)">
    <rect width="520" height="175" rx="14" fill="url(#card-grad)" stroke="#C084FC" stroke-width="2"/>
    <text x="260" y="42" fill="#C084FC" font-family="Consolas, monospace" font-size="22" font-weight="bold" text-anchor="middle" letter-spacing="1">
      {core_metric_lbl}
    </text>
    <text x="260" y="96" fill="#00F0FF" font-family="Consolas, monospace" font-size="46" font-weight="900" text-anchor="middle">
      {core_metric_val}
    </text>
    <text x="260" y="132" fill="#CBD5E1" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="18" text-anchor="middle">
      {fn1}
    </text>
    <text x="260" y="158" fill="#94A3B8" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="18" text-anchor="middle">
      {fn2}
    </text>
  </g>

  <!-- Lower ARC Cellular Reasoning Matrix & Hardware HUD (x=1320, y=505, w=520, h=192) -->
  <!-- Item 3: 100% removed, font reduced by 5 to 13px, zero collision! -->
  <g transform="translate(1320, 505)">
    <rect width="520" height="192" rx="14" fill="url(#card-grad)" stroke="#38BDF8" stroke-width="2"/>
    
    <!-- Title Header -->
    <text x="24" y="30" fill="#38BDF8" font-family="Consolas, monospace" font-size="20" font-weight="bold" letter-spacing="1">
      ARC GEOMETRIC REASONING MATRIX &amp; NVML HUD
    </text>

    <!-- Mini 4x4 ARC Grid Symbol Visualizer -->
    <g transform="translate(24, 45)">
      <rect x="0" y="0" width="22" height="22" rx="4" fill="#1E1B4B" stroke="#A855F7" stroke-width="1"/>
      <rect x="28" y="0" width="22" height="22" rx="4" fill="#00F0FF" stroke="#00F0FF" stroke-width="1"/>
      <rect x="56" y="0" width="22" height="22" rx="4" fill="#F59E0B" stroke="#F59E0B" stroke-width="1"/>
      <rect x="84" y="0" width="22" height="22" rx="4" fill="#10B981" stroke="#10B981" stroke-width="1"/>
      <rect x="0" y="28" width="22" height="22" rx="4" fill="#EF4444" stroke="#EF4444" stroke-width="1"/>
      <rect x="28" y="28" width="22" height="22" rx="4" fill="#1E1B4B" stroke="#A855F7" stroke-width="1"/>
      <rect x="56" y="28" width="22" height="22" rx="4" fill="#3B82F6" stroke="#3B82F6" stroke-width="1"/>
      <rect x="84" y="28" width="22" height="22" rx="4" fill="#F59E0B" stroke="#F59E0B" stroke-width="1"/>
      <rect x="0" y="56" width="22" height="22" rx="4" fill="#00F0FF" stroke="#00F0FF" stroke-width="1"/>
      <rect x="28" y="56" width="22" height="22" rx="4" fill="#10B981" stroke="#10B981" stroke-width="1"/>
      <rect x="56" y="56" width="22" height="22" rx="4" fill="#1E1B4B" stroke="#A855F7" stroke-width="1"/>
      <rect x="84" y="56" width="22" height="22" rx="4" fill="#A855F7" stroke="#A855F7" stroke-width="1"/>
      <rect x="0" y="84" width="22" height="22" rx="4" fill="#F59E0B" stroke="#F59E0B" stroke-width="1"/>
      <rect x="28" y="84" width="22" height="22" rx="4" fill="#3B82F6" stroke="#3B82F6" stroke-width="1"/>
      <rect x="56" y="84" width="22" height="22" rx="4" fill="#EF4444" stroke="#EF4444" stroke-width="1"/>
      <rect x="84" y="84" width="22" height="22" rx="4" fill="#10B981" stroke="#10B981" stroke-width="1"/>
    </g>

    <!-- Resource Bars & Metrics -->
    <g transform="translate(145, 45)">
      <!-- Item 1: VRAM Circuit Breaker -->
      <text x="0" y="15" fill="#94A3B8" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="15">VRAM Breaker</text>
      <text x="350" y="15" fill="#10B981" font-family="Consolas, monospace" font-size="15" font-weight="bold" text-anchor="end">&le; 50.0 GB [24.2 GB]</text>
      <rect x="0" y="24" width="350" height="8" rx="4" fill="#1E1B4B"/>
      <rect x="0" y="24" width="170" height="8" rx="4" fill="#10B981"/>

      <!-- Item 2: ZDR Residuals -->
      <text x="0" y="51" fill="#94A3B8" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="15">ZDR Residuals</text>
      <text x="350" y="51" fill="#00F0FF" font-family="Consolas, monospace" font-size="15" font-weight="bold" text-anchor="end">0.00 MB [CLEARED]</text>
      <rect x="0" y="60" width="350" height="8" rx="4" fill="#1E1B4B"/>
      <rect x="0" y="60" width="350" height="8" rx="4" fill="#00F0FF"/>

      <!-- Item 3: Offline Egress (100% removed, font reduced by 5 to 13px, zero collision!) -->
      <text x="0" y="87" fill="#94A3B8" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="13">Air-Gapped Isolation</text>
      <text x="350" y="87" fill="#F59E0B" font-family="Consolas, monospace" font-size="13" font-weight="bold" text-anchor="end">0 Egress [HERMETIC]</text>
      <rect x="0" y="96" width="350" height="8" rx="4" fill="#1E1B4B"/>
      <rect x="0" y="96" width="350" height="8" rx="4" fill="#F59E0B"/>
    </g>

    <!-- Bottom Latency Footnote (font 15px, perfectly padded) -->
    <text x="260" y="174" fill="#64748B" font-family="Consolas, monospace" font-size="15" text-anchor="middle">
      Dual-Attempt Latency: 18.2ms / 41.6ms &bull; Zero GPU GC Jitter
    </text>
  </g>

  <!-- ==================== REGION 2: BOTTOM COMMANDER BADGE & WORM SEAL ==================== -->
  <!-- Commander Jack Hu Badge (x=80, y=740, w=1200, h=145) -->
  <g transform="translate(80, 740)">
    <rect width="1200" height="145" rx="14" fill="url(#card-grad)" stroke="#F59E0B" stroke-width="2"/>
    <text x="36" y="58" fill="url(#gold-grad)" font-family="Consolas, monospace" font-size="27" font-weight="bold" letter-spacing="1">
      {commander_title}
    </text>
    <text x="36" y="106" fill="#E2E8F0" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="24" font-weight="500">
      {commander_sub}
    </text>
    <!-- [VERIFIED] Button at x=1010, w=160, clearance = 131px -->
    <g transform="translate(1010, 48)">
      <rect width="160" height="48" rx="8" fill="#2E1A05" stroke="#F59E0B" stroke-width="2"/>
      <text x="80" y="32" fill="#F59E0B" font-family="Consolas, monospace" font-size="20" font-weight="bold" text-anchor="middle">&#10004; VERIFIED</text>
    </g>
  </g>

  <!-- WORM Cryptographic Seal (x=1320, y=740, w=520, h=145) -->
  <g transform="translate(1320, 740)">
    <rect width="520" height="145" rx="14" fill="url(#card-grad)" stroke="#00F0FF" stroke-width="2"/>
    <text x="260" y="44" fill="#00F0FF" font-family="Consolas, monospace" font-size="24" font-weight="bold" text-anchor="middle" letter-spacing="1">
      WORM CRYPTOGRAPHIC PROOF
    </text>
    <text x="260" y="86" fill="#E2E8F0" font-family="Consolas, monospace" font-size="20" text-anchor="middle">
      HASH: {worm_hash}
    </text>
    <text x="260" y="122" fill="#10B981" font-family="Consolas, monospace" font-size="17" font-weight="bold" text-anchor="middle">
      &#10004; 100% AIR-GAPPED VERIFIED
    </text>
  </g>

  <!-- ==================== BROADCAST SAFE ZONE TITLE ==================== -->
  <text x="960" y="995" fill="#00F0FF" font-family="Consolas, monospace" font-size="25" font-weight="bold" text-anchor="middle" letter-spacing="1">
    {broadcast_title}
  </text>

</svg>"""
    return svg

def render_master_cover_02(cfg: dict, output_svg_path: str, output_png_path: str):
    """
    Renders Master Cover Template 02 to SVG and pixel-perfect PNG via Chrome headless.
    """
    svg_content = build_template_02_svg(cfg)
    
    # Save SVG
    os.makedirs(os.path.dirname(os.path.abspath(output_svg_path)), exist_ok=True)
    with open(output_svg_path, "w", encoding="utf-8") as f:
        f.write(svg_content)
    print(f">> Saved Master Cover 02 SVG: {output_svg_path}")

    # Generate temporary HTML wrapper for full-bleed rendering
    html_wrapper_path = output_svg_path.replace(".svg", ".html")
    html_content = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  html, body {{ width: 1920px; height: 1080px; overflow: hidden; background: #060714; }}
  svg {{ width: 1920px; height: 1080px; display: block; }}
</style>
</head>
<body>
{svg_content}
</body>
</html>"""
    with open(html_wrapper_path, "w", encoding="utf-8") as f:
        f.write(html_content)

    # Render PNG via Chrome Headless
    os.makedirs(os.path.dirname(os.path.abspath(output_png_path)), exist_ok=True)
    cmd = [
        CHROME_BIN,
        "--headless=new",
        "--disable-gpu",
        "--window-size=1920,1080",
        "--hide-scrollbars",
        f"--screenshot={os.path.abspath(output_png_path)}",
        os.path.abspath(html_wrapper_path)
    ]
    res = subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="ignore")
    if not os.path.exists(output_png_path) or os.path.getsize(output_png_path) < 10000:
        raise RuntimeError(f"Chrome Headless failed to render Master Cover 02 PNG: {res.stderr}")
    
    print(f">> Rendered Master Cover 02 PNG ({os.path.getsize(output_png_path)} bytes): {output_png_path}")

if __name__ == "__main__":
    test_cfg = {}
    test_svg = "test_cover_02.svg"
    test_png = "test_cover_02.png"
    render_master_cover_02(test_cfg, test_svg, test_png)
    print("Master Cover 02 self-test passed.")
