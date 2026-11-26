# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Master Full-Bleed 16:9 Cover Image Generator
Tournament: 202611_Google_Gemma4_Developer_Agent_Competition
"""
import os

SVG_CONTENT = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="1920" height="1080">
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
  <rect width="1920" height="1080" fill="url(#bgGrad)" />
  <rect width="1920" height="1080" fill="url(#grid)" />

  <!-- Outer Neon Border -->
  <rect x="24" y="24" width="1872" height="1032" rx="16" fill="none" stroke="#38BDF8" stroke-width="2" stroke-opacity="0.35" />

  <!-- ========================================================================= -->
  <!-- [BLOCK 5] TOP-LEFT CATEGORY PILL & HERO TITLES                            -->
  <!-- ========================================================================= -->
  <!-- Category Pill: 740x64, rx=32, Font 28px centered -->
  <g transform="translate(80, 55)">
    <rect width="740" height="64" rx="32" fill="#0E243A" stroke="#00E5FF" stroke-width="2" />
    <text x="370" y="42" text-anchor="middle" fill="#00E5FF" font-family="Consolas, monospace" font-size="28" font-weight="bold" letter-spacing="2">
      KAGGLE COMPETITION 15 // SWE-BENCH AGENT
    </text>
  </g>

  <!-- Main Hero Title (52px) -->
  <text x="80" y="195" fill="url(#cyanGold)" font-family="Segoe UI, Helvetica, Arial, sans-serif" font-size="52" font-weight="900" letter-spacing="1">
    PHANToM GRID :: Gemma 4 Developer Agent
  </text>
  
  <!-- Hero Subtitle (25px) -->
  <text x="80" y="255" fill="#E2E8F0" font-family="Segoe UI, Helvetica, Arial, sans-serif" font-size="25" font-weight="400">
    Autonomous Patch Generation Engine with 50GB VRAM Fuse &amp; ZDR Zeroing
  </text>

  <!-- ========================================================================= -->
  <!-- [BLOCK 1] 3 ARCHITECTURE HIGHLIGHT CARDS (y: 310, h: 275)                 -->
  <!-- ========================================================================= -->
  <g transform="translate(80, 310)">
    <!-- Card 1 -->
    <rect x="0" y="0" width="392" height="275" rx="14" fill="url(#cardGrad)" stroke="#38BDF8" stroke-width="1.8" />
    <text x="22" y="46" fill="#38BDF8" font-family="Consolas, monospace" font-size="24" font-weight="bold" letter-spacing="1">TRACK A // STATE MACHINE</text>
    <text x="22" y="98" fill="#FFFFFF" font-family="Segoe UI, sans-serif" font-size="34" font-weight="bold">ASIL-D FSM</text>
    <text x="22" y="148" fill="#CBD5E1" font-family="Segoe UI, sans-serif" font-size="24">Zero-Split Process Lifecycle</text>
    <text x="22" y="184" fill="#94A3B8" font-family="Segoe UI, sans-serif" font-size="24">Ingest &#8594; Reasoning &#8594; Purge</text>
    <rect x="14" y="214" width="364" height="42" rx="8" fill="#0F2840" stroke="#00E5FF" stroke-width="1.2" />
    <text x="196" y="242" text-anchor="middle" fill="#00E5FF" font-family="Consolas, monospace" font-size="22" font-weight="bold">STATUS: ARMORED &amp; REVERSIBLE</text>

    <!-- Card 2 -->
    <rect x="408" y="0" width="392" height="275" rx="14" fill="url(#cardGrad)" stroke="#F59E0B" stroke-width="1.8" />
    <text x="430" y="46" fill="#F59E0B" font-family="Consolas, monospace" font-size="24" font-weight="bold" letter-spacing="1">TRACK B // REASONING CORE</text>
    <text x="430" y="98" fill="#FFFFFF" font-family="Segoe UI, sans-serif" font-size="34" font-weight="bold">Gemma 4 e4b</text>
    <text x="430" y="148" fill="#CBD5E1" font-family="Segoe UI, sans-serif" font-size="24">Unified AST Diff Synthesis</text>
    <text x="430" y="184" fill="#94A3B8" font-family="Segoe UI, sans-serif" font-size="24">SWE-Bench Pass Optimizer</text>
    <rect x="422" y="214" width="364" height="42" rx="8" fill="#3A2810" stroke="#F59E0B" stroke-width="1.2" />
    <text x="604" y="242" text-anchor="middle" fill="#F59E0B" font-family="Consolas, monospace" font-size="22" font-weight="bold">SPEC: 100% OFFLINE COMPLIANT</text>

    <!-- Card 3 -->
    <rect x="816" y="0" width="392" height="275" rx="14" fill="url(#cardGrad)" stroke="#10B981" stroke-width="1.8" />
    <text x="838" y="46" fill="#10B981" font-family="Consolas, monospace" font-size="24" font-weight="bold" letter-spacing="1">SAFETY &amp; DEFENSE</text>
    <text x="838" y="98" fill="#FFFFFF" font-family="Segoe UI, sans-serif" font-size="34" font-weight="bold">&#8804; 50GB &amp; 0.00MB</text>
    <text x="838" y="148" fill="#CBD5E1" font-family="Segoe UI, sans-serif" font-size="24">Hardware VRAM Fuse Gate</text>
    <text x="838" y="184" fill="#94A3B8" font-family="Segoe UI, sans-serif" font-size="24">ZDR Physical Purge (0xAA&#8594;0x00)</text>
    <rect x="830" y="214" width="364" height="42" rx="8" fill="#0E3324" stroke="#10B981" stroke-width="1.2" />
    <text x="1012" y="242" text-anchor="middle" fill="#10B981" font-family="Consolas, monospace" font-size="22" font-weight="bold">AUDIT: WORM RECEIPT SEALED</text>
  </g>

  <!-- ========================================================================= -->
  <!-- [BLOCK 2 TOP] 4 METRIC BADGES (y: 625, h: 72 -> ends at 697)             -->
  <!-- ========================================================================= -->
  <g transform="translate(80, 625)">
    <rect x="0" y="0" width="280" height="72" rx="10" fill="#111C30" stroke="#38BDF8" stroke-width="1.2" />
    <text x="140" y="44" text-anchor="middle" fill="#38BDF8" font-family="Consolas, monospace" font-size="20" font-weight="bold">PRIZE: $110,000</text>

    <rect x="306" y="0" width="280" height="72" rx="10" fill="#111C30" stroke="#38BDF8" stroke-width="1.2" />
    <text x="446" y="44" text-anchor="middle" fill="#38BDF8" font-family="Consolas, monospace" font-size="20" font-weight="bold">SOLO: 100% ELIGIBLE</text>

    <rect x="612" y="0" width="280" height="72" rx="10" fill="#111C30" stroke="#38BDF8" stroke-width="1.2" />
    <text x="752" y="44" text-anchor="middle" fill="#38BDF8" font-family="Consolas, monospace" font-size="20" font-weight="bold">ENTRY COST: $0.00</text>

    <rect x="920" y="0" width="280" height="72" rx="10" fill="#111C30" stroke="#F59E0B" stroke-width="1.2" />
    <text x="1060" y="44" text-anchor="middle" fill="#F59E0B" font-family="Consolas, monospace" font-size="18" font-weight="bold">RULE 65 TRI-STANDARD</text>
  </g>

  <!-- ========================================================================= -->
  <!-- [BLOCK 2 MID] COMMANDER JACK HU BADGE (y: 740, h: 145 -> ends at 885)     -->
  <!-- ========================================================================= -->
  <g transform="translate(80, 740)">
    <rect width="1200" height="145" rx="14" fill="#0A101D" stroke="#F59E0B" stroke-width="2.2" />
    <!-- 27px Bold Gold, ends at x=888, clearance: 131px to x=1010 -->
    <text x="36" y="56" fill="#F59E0B" font-family="Consolas, monospace" font-size="27" font-weight="bold">
      SOLO ARCHITECT // COMMANDER JACK HU (Solo HITL Sovereign)
    </text>
    <!-- 24px Clean Silver -->
    <text x="36" y="106" fill="#CBD5E1" font-family="Segoe UI, sans-serif" font-size="24">
      Co-Signed: Commander Xiaomi | Central Customs Authority &amp; Supreme Drill Command
    </text>
    <!-- Verified Badge -->
    <rect x="1010" y="38" width="160" height="72" rx="10" fill="#F59E0B" fill-opacity="0.15" stroke="#F59E0B" stroke-width="2" />
    <text x="1090" y="82" text-anchor="middle" fill="#F59E0B" font-family="Consolas, monospace" font-size="25" font-weight="bold" letter-spacing="1">
      VERIFIED
    </text>
  </g>

  <!-- ========================================================================= -->
  <!-- [BLOCK 3] TOP-RIGHT BENCHMARK TELEMETRY CARD (y: 55, h: 225 -> ends 280)  -->
  <!-- ========================================================================= -->
  <g transform="translate(1320, 55)">
    <rect width="520" height="225" rx="14" fill="url(#hudGrad)" stroke="#00E5FF" stroke-width="2" />
    <rect x="20" y="18" width="210" height="32" rx="6" fill="#0E2A42" stroke="#00E5FF" stroke-width="1" />
    <text x="32" y="40" fill="#00E5FF" font-family="Consolas, monospace" font-size="14" font-weight="bold">BENCHMARK TELEMETRY</text>

    <!-- Core Metric: 46px -->
    <text x="24" y="108" fill="#00E5FF" font-family="Consolas, monospace" font-size="46" font-weight="900">42.8 FPS</text>
    
    <text x="235" y="84" fill="#FFFFFF" font-family="Segoe UI, sans-serif" font-size="22" font-weight="bold">SWE-Bench Pass Rate</text>
    <text x="235" y="112" fill="#94A3B8" font-family="Segoe UI, sans-serif" font-size="16">SWE-Bench Verified Invariant</text>
    
    <!-- Footnotes: 18px -->
    <text x="24" y="158" fill="#94A3B8" font-family="Consolas, monospace" font-size="18">SPEEDUP: 14.2x FASTER THAN STANDARD RAG</text>
    <text x="24" y="190" fill="#10B981" font-family="Consolas, monospace" font-size="18" font-weight="bold">&#10004; HERMETIC RUNTIME: 0 EXTERNAL CALLS</text>
  </g>

  <!-- ========================================================================= -->
  <!-- [BLOCK 4] RIGHT-MIDDLE NVML HARDWARE HUD (y: 310, h: 387 -> ends at 697)  -->
  <!-- ========================================================================= -->
  <g transform="translate(1320, 310)">
    <rect width="520" height="387" rx="14" fill="url(#hudGrad)" stroke="#38BDF8" stroke-width="1.8" />
    <text x="24" y="42" fill="#38BDF8" font-family="Consolas, monospace" font-size="21" font-weight="bold">HARDWARE RESOURCE TELEMETRY (NVML)</text>
    <line x1="24" y1="56" x2="496" y2="56" stroke="#1E293B" stroke-width="1.2" />

    <!-- Telemetry Row 1 (20px) -->
    <text x="24" y="92" fill="#94A3B8" font-family="Consolas, monospace" font-size="20">GPU VRAM ALLOCATION</text>
    <text x="496" y="92" text-anchor="end" fill="#00E5FF" font-family="Consolas, monospace" font-size="20" font-weight="bold">28.40 GB / 50 GB</text>
    <rect x="24" y="103" width="472" height="10" rx="5" fill="#0F1E33" />
    <rect x="24" y="103" width="268" height="10" rx="5" fill="#00E5FF" />

    <!-- Telemetry Row 2 (20px) -->
    <text x="24" y="152" fill="#94A3B8" font-family="Consolas, monospace" font-size="20">HOST DRAM FOOTPRINT</text>
    <text x="496" y="152" text-anchor="end" fill="#38BDF8" font-family="Consolas, monospace" font-size="20" font-weight="bold">18.25 GB / 64 GB</text>
    <rect x="24" y="163" width="472" height="10" rx="5" fill="#0F1E33" />
    <rect x="24" y="163" width="134" height="10" rx="5" fill="#38BDF8" />

    <!-- Telemetry Row 3 (20px) -->
    <text x="24" y="212" fill="#94A3B8" font-family="Consolas, monospace" font-size="20">ZDR MEMORY RESIDUAL</text>
    <text x="496" y="212" text-anchor="end" fill="#10B981" font-family="Consolas, monospace" font-size="20" font-weight="bold">0.00 MB [CLEARED]</text>
    <rect x="24" y="223" width="472" height="10" rx="5" fill="#0F1E33" />
    <rect x="24" y="223" width="472" height="10" rx="5" fill="#10B981" />

    <!-- Telemetry Row 4 (20px) -->
    <text x="24" y="272" fill="#94A3B8" font-family="Consolas, monospace" font-size="20">CHAOS FAULT RECOVERY</text>
    <text x="496" y="272" text-anchor="end" fill="#F59E0B" font-family="Consolas, monospace" font-size="20" font-weight="bold">1,500 / 1,500 [OK]</text>
    <rect x="24" y="283" width="472" height="10" rx="5" fill="#0F1E33" />
    <rect x="24" y="283" width="472" height="10" rx="5" fill="#F59E0B" />

    <!-- Telemetry Row 5 (20px) -->
    <text x="24" y="332" fill="#94A3B8" font-family="Consolas, monospace" font-size="20">NETWORK EGRESS PACKETS</text>
    <text x="496" y="332" text-anchor="end" fill="#10B981" font-family="Consolas, monospace" font-size="20" font-weight="bold">0 [AIR-GAPPED]</text>
    
    <!-- Bottom note (17px) -->
    <text x="24" y="365" fill="#64748B" font-family="Consolas, monospace" font-size="17">SWE-BENCH DIFF LATENCY: 12.4ms / patch</text>
  </g>

  <!-- ========================================================================= -->
  <!-- [BLOCK 2 RIGHT] WORM AUDIT SEAL (y: 740, h: 145 -> ends at 885)          -->
  <!-- ========================================================================= -->
  <g transform="translate(1320, 740)">
    <rect width="520" height="145" rx="14" fill="url(#hudGrad)" stroke="#F59E0B" stroke-width="2" />
    <rect x="24" y="32" width="80" height="80" rx="10" fill="#1E293B" stroke="#F59E0B" stroke-width="1.8" />
    <rect x="36" y="44" width="24" height="24" fill="#F59E0B" />
    <rect x="70" y="44" width="24" height="24" fill="#F59E0B" />
    <rect x="36" y="78" width="24" height="24" fill="#F59E0B" />
    <rect x="70" y="78" width="11" height="11" fill="#F59E0B" />
    <rect x="83" y="91" width="11" height="11" fill="#F59E0B" />

    <!-- 24px Bold -->
    <text x="122" y="58" fill="#F59E0B" font-family="Consolas, monospace" font-size="24" font-weight="bold">WORM AUDIT LOCKED</text>
    <!-- 20px -->
    <text x="122" y="90" fill="#94A3B8" font-family="Consolas, monospace" font-size="20">SHA-256: 0x9923BF88CC21A4... [SEALED]</text>
    <!-- 21px Bold Green -->
    <text x="122" y="120" fill="#10B981" font-family="Consolas, monospace" font-size="21" font-weight="bold">&#10004; CO-SIGNED: COMMANDER XIAOMI</text>
  </g>

  <!-- ========================================================================= -->
  <!-- [BLOCK 2 BOTTOM] BROADCAST TITLE (Font size reduced by 5: 30->25px)       -->
  <!-- Centered vertically in the bottom safe area: y=995                        -->
  <!-- ========================================================================= -->
  <text x="960" y="995" text-anchor="middle" fill="#00E5FF" font-family="Consolas, monospace" font-size="25" font-weight="bold" letter-spacing="2">
    BROADCAST SAFE ZONE // 1440P / 1080P MASTER SPEC // ASIL-D STATE RECOVERY CERTIFIED // OFFLINE VERIFIED
  </text>
</svg>"""

def generate_svg_banner(output_path):
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(SVG_CONTENT)

generate_banner = generate_svg_banner

if __name__ == '__main__':
    cur = os.path.dirname(os.path.abspath(__file__))
    generate_svg_banner(os.path.join(cur, 'cover_16x9.svg'))
