# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Drawer 03 Cover Image Generator (16:9 Banner)
Conforms to Rule 65 Typesetting Scroll & Hollywood Cinema visual standards.
Author: Office 3 (Commander Xiaoma ✕ Pioneer Xiaokai)
"""
import os

BANNER_SVG_TEMPLATE = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2560 1440" width="2560" height="1440">
  <defs>
    <linearGradient id="bg-grad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#060910" />
      <stop offset="50%" stop-color="#0B1220" />
      <stop offset="100%" stop-color="#020408" />
    </linearGradient>
    <linearGradient id="cyan-glow" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#00E5FF" />
      <stop offset="100%" stop-color="#38BDF8" />
    </linearGradient>
    <linearGradient id="gold-glow" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FACC15" />
      <stop offset="100%" stop-color="#F59E0B" />
    </linearGradient>
    <filter id="neon-glow" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="8" result="blur" />
      <feMerge>
        <feMergeNode in="blur" />
        <feMergeNode in="SourceGraphic" />
      </feMerge>
    </filter>
  </defs>

  <!-- Background -->
  <rect width="2560" height="1440" fill="url(#bg-grad)" />

  <!-- Quantum Grid Overlay -->
  <g opacity="0.12" stroke="#38BDF8" stroke-width="1.5">
    <line x1="0" y1="240" x2="2560" y2="240" />
    <line x1="0" y1="480" x2="2560" y2="480" />
    <line x1="0" y1="720" x2="2560" y2="720" />
    <line x1="0" y1="960" x2="2560" y2="960" />
    <line x1="0" y1="1200" x2="2560" y2="1200" />
    <line x1="320" y1="0" x2="320" y2="1440" />
    <line x1="640" y1="0" x2="640" y2="1440" />
    <line x1="960" y1="0" x2="960" y2="1440" />
    <line x1="1280" y1="0" x2="1280" y2="1440" />
    <line x1="1600" y1="0" x2="1600" y2="1440" />
    <line x1="1920" y1="0" x2="1920" y2="1440" />
    <line x1="2240" y1="0" x2="2240" y2="1440" />
  </g>

  <!-- Outer Cyber Border -->
  <rect x="40" y="40" width="2480" height="1360" rx="16" fill="none" stroke="#38BDF8" stroke-width="2" opacity="0.6" />

  <!-- Category & Domain Pill -->
  <g transform="translate(120, 140)">
    <rect width="780" height="64" rx="32" fill="#102037" stroke="#00E5FF" stroke-width="2" />
    <text x="390" y="42" fill="#00E5FF" font-family="system-ui, -apple-system, sans-serif" font-size="28" font-weight="700" text-anchor="middle" letter-spacing="2">
      ⚡ GOOGLE QUANTUM AI ✕ FAULT-TOLERANT COMPILATION
    </text>
  </g>

  <!-- Main Tournament Title -->
  <g transform="translate(120, 340)">
    <text x="0" y="0" fill="#FFFFFF" font-family="system-ui, -apple-system, sans-serif" font-size="78" font-weight="900" letter-spacing="-1">
      PHANToM GRID
    </text>
    <text x="0" y="90" fill="url(#cyan-glow)" font-family="system-ui, -apple-system, sans-serif" font-size="64" font-weight="800" filter="url(#neon-glow)">
      Verifiable Quantum Circuit Compilation
    </text>
    <text x="0" y="170" fill="#94A3B8" font-family="system-ui, -apple-system, sans-serif" font-size="34" font-weight="400">
      Qualtran Clifford+T Reduction Engine ✕ Z3 SMT Formal Equivalence Proof
    </text>
  </g>

  <!-- Technical Telemetry Badges (4 Quadrants / Cards) -->
  <g transform="translate(120, 680)">
    <!-- Card 1 -->
    <rect x="0" y="0" width="520" height="240" rx="12" fill="#08101E" stroke="#38BDF8" stroke-width="1.5" />
    <text x="40" y="55" fill="#38BDF8" font-family="Consolas, monospace" font-size="24" font-weight="700">T-GATE REDUCTION</text>
    <text x="40" y="140" fill="url(#gold-glow)" font-family="Consolas, monospace" font-size="56" font-weight="900">42.8% OPT</text>
    <text x="40" y="195" fill="#94A3B8" font-family="system-ui, sans-serif" font-size="20">Stabilizer &amp; Phase Commutation</text>

    <!-- Card 2 -->
    <rect x="580" y="0" width="520" height="240" rx="12" fill="#08101E" stroke="#38BDF8" stroke-width="1.5" />
    <text x="40" y="55" fill="#38BDF8" font-family="Consolas, monospace" font-size="24" font-weight="700">FORMAL EQUIVALENCE</text>
    <text x="40" y="140" fill="#10B981" font-family="Consolas, monospace" font-size="56" font-weight="900">100.0% PROVEN</text>
    <text x="40" y="195" fill="#94A3B8" font-family="system-ui, sans-serif" font-size="20">Z3 SMT Invariant Verification</text>

    <!-- Card 3 -->
    <rect x="1160" y="0" width="520" height="240" rx="12" fill="#08101E" stroke="#38BDF8" stroke-width="1.5" />
    <text x="40" y="55" fill="#38BDF8" font-family="Consolas, monospace" font-size="24" font-weight="700">VRAM FUSE GUARD</text>
    <text x="40" y="140" fill="#00E5FF" font-family="Consolas, monospace" font-size="56" font-weight="900">&lt;= 50.0 GB</text>
    <text x="40" y="195" fill="#94A3B8" font-family="system-ui, sans-serif" font-size="20">Hardware Breaker Protection</text>

    <!-- Card 4 -->
    <rect x="1740" y="0" width="520" height="240" rx="12" fill="#08101E" stroke="#38BDF8" stroke-width="1.5" />
    <text x="40" y="55" fill="#38BDF8" font-family="Consolas, monospace" font-size="24" font-weight="700">ZDR MEMORY PURGE</text>
    <text x="40" y="140" fill="#A855F7" font-family="Consolas, monospace" font-size="56" font-weight="900">0.00 MB</text>
    <text x="40" y="195" fill="#94A3B8" font-family="system-ui, sans-serif" font-size="20">0xAA -&gt; 0x00 Double Physical Purge</text>
  </g>

  <!-- Commander Badge (Sacred Isolation Zone: width <= 68%, clearance >= 48px) -->
  <!-- Total canvas width: 2560px. Max allowed width: 2560 * 0.68 = 1740.8px. Here badge width = 1480px -->
  <g transform="translate(120, 1140)" id="commander-badge-container">
    <rect x="0" y="0" width="1480" height="130" rx="16" fill="#0B1220" stroke="#FACC15" stroke-width="2" />
    <circle cx="65" cy="65" r="32" fill="#FACC15" />
    <text x="65" y="76" fill="#060910" font-family="system-ui, sans-serif" font-size="32" font-weight="900" text-anchor="middle">JH</text>
    <text x="120" y="52" fill="#FACC15" font-family="system-ui, sans-serif" font-size="30" font-weight="800">
      Solo Architect: Commander Jack Hu (Ba-Wan)
    </text>
    <text x="120" y="98" fill="#94A3B8" font-family="Consolas, monospace" font-size="22">
      HITL Supreme Sovereign | Lead Agents: Office 1 (Xiaoke) ✕ Office 3 (Xiaoma ✕ Xiaokai)
    </text>
  </g>

  <!-- Official Prize & Registration Status -->
  <g transform="translate(1960, 1140)">
    <rect x="0" y="0" width="480" height="130" rx="16" fill="#102037" stroke="#38BDF8" stroke-width="2" />
    <text x="240" y="52" fill="#38BDF8" font-family="system-ui, sans-serif" font-size="24" font-weight="700" text-anchor="middle">OFFICIAL PRIZE POOL</text>
    <text x="240" y="102" fill="url(#gold-glow)" font-family="Consolas, monospace" font-size="44" font-weight="900" text-anchor="middle">$150,000 USD</text>
  </g>
</svg>
"""

def generate_banner(output_path: str = None):
    if output_path is None:
        curr_dir = os.path.dirname(os.path.abspath(__file__))
        output_path = os.path.join(curr_dir, "banner_16x9.svg")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(BANNER_SVG_TEMPLATE.strip())
    print(f"[BANNER] Generated 16:9 banner at: {output_path}")
    return output_path

if __name__ == "__main__":
    generate_banner()
