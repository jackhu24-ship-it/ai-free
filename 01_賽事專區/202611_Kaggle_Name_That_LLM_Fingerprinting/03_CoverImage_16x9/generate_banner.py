#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Drawer 03 Cover Image Generator (16:9 Cinema Banner)
Conforms to Rule 65 Tri-Standard (Typesetting Scroll ✕ Hollywood ✕ Official Mandate).
Outputs: cover_banner.svg (2560x1440, 16:9) with Commander Badge isolation (>= 48px margin).
"""

import os

SVG_TEMPLATE = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2560 1440" width="2560" height="1440">
    <defs>
        <linearGradient id="bg-grad" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stop-color="#060910" />
            <stop offset="50%" stop-color="#0B1220" />
            <stop offset="100%" stop-color="#04060A" />
        </linearGradient>
        <linearGradient id="gold-grad" x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%" stop-color="#FACC15" />
            <stop offset="100%" stop-color="#F59E0B" />
        </linearGradient>
        <linearGradient id="cyan-grad" x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%" stop-color="#38BDF8" />
            <stop offset="100%" stop-color="#00E5FF" />
        </linearGradient>
        <filter id="glow" x="-20%" y="-20%" width="140%" height="140%">
            <feGaussianBlur stdDeviation="12" result="blur" />
            <feComposite in="SourceGraphic" in2="blur" operator="over" />
        </filter>
    </defs>

    <!-- Deep Cyber Background -->
    <rect width="2560" height="1440" fill="url(#bg-grad)" />

    <!-- Tech Grid Lines -->
    <g stroke="#1E293B" stroke-width="1" opacity="0.35">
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

    <!-- Outer Decorative Frame (Broadcast Title Safe Boundary) -->
    <rect x="80" y="80" width="2400" height="1280" rx="16" fill="none" stroke="#38BDF8" stroke-width="2" opacity="0.6" />
    <circle cx="80" cy="80" r="6" fill="#38BDF8" />
    <circle cx="2480" cy="80" r="6" fill="#38BDF8" />
    <circle cx="80" cy="1360" r="6" fill="#38BDF8" />
    <circle cx="2480" cy="1360" r="6" fill="#38BDF8" />

    <!-- Top Badge Header -->
    <rect x="140" y="140" width="560" height="48" rx="8" fill="#102037" stroke="#38BDF8" stroke-width="1.5" />
    <text x="160" y="172" fill="#38BDF8" font-family="'Consolas', 'JetBrains Mono', monospace" font-size="22" font-weight="bold">
        KAGGLE COMPETITION 18 // $50,000 USD
    </text>

    <!-- Main Title: PHANToM GRID -->
    <text x="140" y="320" fill="url(#cyan-grad)" font-family="'Inter', 'Segoe UI', sans-serif" font-size="64" font-weight="900" letter-spacing="4" filter="url(#glow)">
        PHANToM GRID
    </text>

    <!-- Competition Title -->
    <text x="140" y="420" fill="#FFFFFF" font-family="'Inter', 'Segoe UI', sans-serif" font-size="52" font-weight="800">
        Name That LLM: Language Model Output Fingerprinting
    </text>

    <!-- Subtitle / Architecture Pitch -->
    <text x="140" y="500" fill="#94A3B8" font-family="'Inter', 'Segoe UI', sans-serif" font-size="32" font-weight="400">
        Stylometric &amp; Perplexity Signatures across 18 Candidate Frontier LLMs
    </text>

    <!-- 18 Candidate LLM Pill Matrix -->
    <g transform="translate(140, 580)">
        <rect x="0" y="0" width="1120" height="260" rx="12" fill="#0B1220" stroke="#334155" stroke-width="1.5" />
        <text x="30" y="45" fill="#FACC15" font-family="'Consolas', monospace" font-size="24" font-weight="bold">
            18 CANDIDATE FRONTIER MODELS TARGET MATRIX
        </text>
        <text x="30" y="95" fill="#E2E8F0" font-family="'Consolas', monospace" font-size="20">
            OpenAI:   gpt-5.5 | gpt-5.6-luna | gpt-5.6-sol | gpt-5.6-terra | gpt-6-astra
        </text>
        <text x="30" y="140" fill="#E2E8F0" font-family="'Consolas', monospace" font-size="20">
            Google:   gemini-3.1-pro-preview | gemini-3.6-flash | gemini-3.7-flash | gemini-3.8-flash
        </text>
        <text x="30" y="185" fill="#E2E8F0" font-family="'Consolas', monospace" font-size="20">
            Anthropic: claude-fable-5 | claude-opus-4-6 | claude-opus-4-8 | claude-opus-5 | claude-sonnet-5
        </text>
        <text x="30" y="230" fill="#E2E8F0" font-family="'Consolas', monospace" font-size="20">
            Qwen / ZAI / Moonshot: qwen3.8-max | glm-5.3 | glm-5.3-flash | kimi-k3
        </text>
    </g>

    <!-- Telemetry Badges Right Side -->
    <g transform="translate(1360, 580)">
        <rect x="0" y="0" width="1040" height="260" rx="12" fill="#0B1220" stroke="#334155" stroke-width="1.5" />
        <text x="40" y="55" fill="#00E5FF" font-family="'Consolas', monospace" font-size="28" font-weight="bold">
            ARCHITECTURAL DEFENSE SPECIFICATIONS
        </text>
        <text x="40" y="110" fill="#E2E8F0" font-family="'Consolas', monospace" font-size="22">
            • VRAM Hard Invariant: &lt;= 50.0 GB Physical Circuit Breaker
        </text>
        <text x="40" y="155" fill="#E2E8F0" font-family="'Consolas', monospace" font-size="22">
            • ZDR Dual Destruction: 0xAA -&gt; 0x00 Wiping (0.00 MB Residual)
        </text>
        <text x="40" y="200" fill="#E2E8F0" font-family="'Consolas', monospace" font-size="22">
            • Evaluation Metric: Balanced Accuracy across 18 Classes
        </text>
        <text x="40" y="240" fill="#10B981" font-family="'Consolas', monospace" font-size="20" font-weight="bold">
            [PASS] ASIL-D Zero-Split State Machine Active
        </text>
    </g>

    <!-- Commander Holy Isolation Badge (Rule 65 & commander_badge_isolator.py) -->
    <!-- Max width <= 68% of 2560 = 1740px. Here width = 1600px (62.5%). Safety margin >= 48px all sides. -->
    <g transform="translate(140, 960)">
        <rect x="0" y="0" width="1580" height="110" rx="16" fill="#0F172A" stroke="#FACC15" stroke-width="2" />
        <circle cx="50" cy="55" r="22" fill="#FACC15" />
        <text x="43" y="62" fill="#060910" font-family="'Inter', sans-serif" font-size="22" font-weight="900">JH</text>
        <text x="95" y="48" fill="#FACC15" font-family="'Inter', sans-serif" font-size="26" font-weight="bold">
            SOLO ARCHITECT: COMMANDER JACK HU (Solo HITL Sovereign)
        </text>
        <text x="95" y="85" fill="#94A3B8" font-family="'Consolas', monospace" font-size="20">
            Task Orchestrators: Commander Xiaomi ✕ Pioneer Xiaokai | PHANToM Grid Sovereign Fleet
        </text>
    </g>

    <!-- Bottom Footer Title Safe Zone (1440 - 1320 = 120px safe area) -->
    <text x="140" y="1310" fill="#64748B" font-family="'Consolas', monospace" font-size="18">
        VERIFIED REPRODUCIBLE PIPELINE // KAGGLE KERNEL OFFLINE READY // WORM AUDIT LOCKED
    </text>
</svg>
"""

def generate_banner():
    banner_dir = os.path.dirname(os.path.abspath(__file__))
    output_path = os.path.join(banner_dir, "cover_banner.svg")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(SVG_TEMPLATE)
    print(f"[SUCCESS] Cover banner generated at: {output_path}")

if __name__ == "__main__":
    generate_banner()
