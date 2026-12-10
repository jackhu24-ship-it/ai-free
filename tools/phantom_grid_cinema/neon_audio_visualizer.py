#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANTOM GRID™ :: NEON AUDIO SPECTRUM VISUALIZER & HUD WAVEFORM ENGINE
Standard: PG-ARCH-CINEMA-MANIFESTO-2026 / WORLD-CLASS-EDITION
Commanded by Jack Hu  ✕  Offline Zero-Dependency Architecture

Features:
  - 32-Band / 48-Band Dynamic Neon Cyberpunk Equalizer & Waveform HUD
  - Pure-Vector SVG with Glowing Gradients & Peak-Hold Indicator Caps
  - Speech-Synchronized Energy & Harmonic Resonance Simulation
  - Embeddable into Glassmorphic Subtitle Bar [40, 940, 1880, 1050]
"""

from __future__ import annotations

import io
import math
import sys
from typing import NamedTuple

# ── UTF-8 for Windows terminal ───────────────────────────────────────────────
def _patch_windows_utf8() -> None:
    if "pytest" in sys.modules:
        return
    try:
        buf = getattr(sys.stdout, "buffer", None)
        if buf is not None:
            sys.stdout = io.TextIOWrapper(buf, encoding="utf-8", errors="replace")
        ebuf = getattr(sys.stderr, "buffer", None)
        if ebuf is not None:
            sys.stderr = io.TextIOWrapper(ebuf, encoding="utf-8", errors="replace")
    except Exception:
        pass

_patch_windows_utf8()


class BandState(NamedTuple):
    index: int
    frequency_hz: float
    amplitude: float      # Normalized 0.0 ~ 1.0
    peak: float           # Peak-hold value 0.0 ~ 1.0
    x: float
    width: float
    height: float


class NeonAudioVisualizer:
    """
    World-class 32-Band Neon Audio Spectrum Visualizer for Hackathon Demo Videos.
    Pure-vector mathematics, 0 dependencies, broadcast studio broadcast standard.
    """

    def __init__(
        self,
        num_bands: int = 32,
        x: float = 40.0,
        y: float = 932.0,
        width: float = 1840.0,
        max_height: float = 28.0,
        bar_gap: float = 4.0,
        primary_color: str = "#00f0ff",     # Cyber Cyan
        secondary_color: str = "#ffd700",   # Golden Yellow
        glow_color: str = "rgba(0, 240, 255, 0.4)",
    ):
        self.num_bands = max(8, min(64, num_bands))
        self.x = x
        self.y = y
        self.width = width
        self.max_height = max_height
        self.bar_gap = bar_gap
        self.primary_color = primary_color
        self.secondary_color = secondary_color
        self.glow_color = glow_color

        # Calculate bar geometry
        total_gaps = (self.num_bands - 1) * self.bar_gap
        self.bar_width = max(2.0, (self.width - total_gaps) / self.num_bands)

    def compute_spectrum(
        self,
        t: float,
        is_speaking: bool = True,
        speech_energy: float = 1.0,
    ) -> list[BandState]:
        """
        Compute spectrum amplitudes for each frequency band at time t (seconds).
        Uses pseudo-harmonic synthesis with bass-mid-treble resonance curves.
        """
        bands: list[BandState] = []
        speech_gain = max(0.0, min(1.0, speech_energy)) if is_speaking else 0.05

        for i in range(self.num_bands):
            # Frequency distribution from 60 Hz (sub-bass) to 16,000 Hz (treble)
            freq = 60.0 * math.pow(16000.0 / 60.0, i / (self.num_bands - 1))

            # Voice resonance peaks typically around 200~800 Hz (fundamentals) and 2~4 kHz (formants)
            vocal_envelope = (
                0.8 * math.exp(-math.pow((math.log10(freq) - math.log10(300.0)), 2) / 0.3) +
                0.9 * math.exp(-math.pow((math.log10(freq) - math.log10(2800.0)), 2) / 0.4) +
                0.25
            )

            # Dynamic modulation waves (harmonics + micro-jitter)
            wave1 = math.sin(t * 8.5 + i * 0.42)
            wave2 = math.cos(t * 14.2 - i * 0.65)
            wave3 = math.sin(t * 22.0 + i * 1.1)

            raw_amp = (0.5 + 0.28 * wave1 + 0.15 * wave2 + 0.07 * wave3) * vocal_envelope
            amp = max(0.04, min(1.0, raw_amp * speech_gain))

            # Peak hold with slow decay
            peak = max(amp, min(1.0, amp * 1.08 + 0.04 * math.sin(t * 4.0 + i)))

            bx = self.x + i * (self.bar_width + self.bar_gap)
            bh = amp * self.max_height

            bands.append(
                BandState(
                    index=i,
                    frequency_hz=freq,
                    amplitude=amp,
                    peak=peak,
                    x=bx,
                    width=self.bar_width,
                    height=bh,
                )
            )

        return bands

    def render_svg_group(
        self,
        t: float = 0.0,
        is_speaking: bool = True,
        speech_energy: float = 1.0,
    ) -> str:
        """
        Render the visualizer as an SVG group element <g> ready for composition.
        """
        bands = self.compute_spectrum(t, is_speaking=is_speaking, speech_energy=speech_energy)
        svg_parts = [
            f'<g id="neon-audio-spectrum-visualizer" opacity="{"0.95" if is_speaking else "0.35"}">',
            '  <!-- Visualizer Defs -->',
            '  <defs>',
            '    <linearGradient id="eq-bar-gradient" x1="0%" y1="100%" x2="0%" y2="0%">',
            f'      <stop offset="0%" stop-color="{self.primary_color}" stop-opacity="0.85"/>',
            f'      <stop offset="70%" stop-color="{self.primary_color}" stop-opacity="1.0"/>',
            f'      <stop offset="100%" stop-color="{self.secondary_color}" stop-opacity="1.0"/>',
            '    </linearGradient>',
            '    <filter id="neon-eq-glow" x="-20%" y="-20%" width="140%" height="140%">',
            '      <feGaussianBlur stdDeviation="2.5" result="blur" />',
            '      <feMerge>',
            '        <feMergeNode in="blur" />',
            '        <feMergeNode in="SourceGraphic" />',
            '      </feMerge>',
            '    </filter>',
            '  </defs>',
            f'  <!-- Baseline Glow Rail -->',
            f'  <line x1="{self.x}" y1="{self.y}" x2="{self.x + self.width}" y2="{self.y}" '
            f'stroke="{self.primary_color}" stroke-opacity="0.45" stroke-width="1.2" />',
        ]

        # Draw equalizer bars
        for b in bands:
            bar_y = self.y - b.height
            peak_y = self.y - (b.peak * self.max_height) - 2.0

            # Vertical EQ bar
            svg_parts.append(
                f'  <rect x="{b.x:.1f}" y="{bar_y:.1f}" width="{b.width:.1f}" height="{b.height:.1f}" '
                f'rx="1.5" fill="url(#eq-bar-gradient)" filter="url(#neon-eq-glow)" />'
            )
            # Floating peak-hold cap dot
            svg_parts.append(
                f'  <rect x="{b.x:.1f}" y="{peak_y:.1f}" width="{b.width:.1f}" height="2.0" '
                f'rx="1.0" fill="{self.secondary_color}" opacity="0.9" />'
            )

        svg_parts.append('</g>')
        return "\n".join(svg_parts)

    def render_standalone_svg(
        self,
        t: float = 1.25,
        canvas_width: int = 1920,
        canvas_height: int = 1080,
    ) -> str:
        """
        Render a full 1080p preview canvas demonstrating the world-class visualizer
        integrated with the official Glassmorphic Subtitle Banner [40, 940, 1880, 1050].
        """
        group_svg = self.render_svg_group(t=t, is_speaking=True, speech_energy=0.92)

        return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {canvas_width} {canvas_height}" width="{canvas_width}" height="{canvas_height}">
  <!-- Dark Graphite Studio Canvas -->
  <rect width="{canvas_width}" height="{canvas_height}" fill="#0d1117" />
  
  <!-- Studio Grid Lines -->
  <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">
    <path d="M 40 0 L 0 0 0 40" fill="none" stroke="rgba(255,255,255,0.03)" stroke-width="1" />
  </pattern>
  <rect width="{canvas_width}" height="{canvas_height}" fill="url(#grid)" />

  <!-- Center Presentation Showcase Area -->
  <rect x="160" y="120" width="1600" height="740" rx="16" fill="rgba(22,27,34,0.85)" stroke="rgba(0,240,255,0.25)" stroke-width="1.5" />
  <text x="220" y="200" fill="#00f0ff" font-family="'JetBrains Mono', Consolas, monospace" font-size="28" font-weight="bold">
    PHANTOM GRID™ :: STUDIO CINEMA FORGE v2.0.0-WORLD-CLASS
  </text>
  <text x="220" y="245" fill="#8b949e" font-family="'JetBrains Mono', Consolas, monospace" font-size="18">
    World-Class Video Standard: 32-Band Dynamic Neon Audio Spectrum HUD ✕ Glassmorphic Subtitle Bar
  </text>

  <!-- Code/Terminal Visual Simulation Block -->
  <rect x="220" y="290" width="1480" height="510" rx="10" fill="#07090d" stroke="#30363d" stroke-width="1.2" />
  <text x="250" y="340" fill="#00f0ff" font-family="'JetBrains Mono', Consolas, monospace" font-size="20">
    ▶ [ACTIVE: ISO 26262 ASIL-D FAIL-SAFE WATCHDOG &amp; E2E PROFILE 4 TELEMETRY]
  </text>
  <text x="250" y="380" fill="#7ee787" font-family="'JetBrains Mono', Consolas, monospace" font-size="16">
    [0.0018s] Fault injection triggered on CAN-FD channel 0: Bus-off simulation active
  </text>
  <text x="250" y="415" fill="#ffd700" font-family="'JetBrains Mono', Consolas, monospace" font-size="16">
    [0.0036s] Hardware watchdog trip confirmed: Latency 1.8ms &lt; 5.0ms ISO standard threshold
  </text>
  <text x="250" y="450" fill="#e6edf3" font-family="'JetBrains Mono', Consolas, monospace" font-size="16">
    [0.0042s] Safe state achieved. Telemetry locked into court-admissible Merkle tree root: 0xf4acfb13
  </text>

  <!-- ========================================================================= -->
  <!-- WORLD-CLASS ELEMENT: 32-Band Neon Audio Spectrum Visualizer               -->
  <!-- ========================================================================= -->
  {group_svg}

  <!-- ========================================================================= -->
  <!-- Official Standard Glassmorphic Subtitle Bar [40, 940, 1880, 1050]         -->
  <!-- ========================================================================= -->
  <rect x="40" y="940" width="1840" height="110" rx="14"
        fill="rgba(10, 25, 47, 0.88)"
        stroke="rgba(0, 240, 255, 0.45)"
        stroke-width="1.8" />
  
  <!-- AI Narrator Badge -->
  <rect x="70" y="965" width="160" height="34" rx="6" fill="rgba(0, 240, 255, 0.15)" stroke="#00f0ff" stroke-width="1.2" />
  <text x="95" y="988" fill="#ffd700" font-family="'JetBrains Mono', Consolas, monospace" font-size="15" font-weight="bold">
    [AI NARRATOR]
  </text>

  <!-- Synchronized Subtitle Text -->
  <text x="250" y="990" fill="#ffffff" font-family="'Inter', -apple-system, sans-serif" font-size="22" font-weight="500">
    "Notice how the autonomous hardware watchdog trips within 1.8 milliseconds, locking the vehicle into an ASIL-D safe state."
  </text>
  <text x="250" y="1025" fill="#00f0ff" font-family="'JetBrains Mono', Consolas, monospace" font-size="15" opacity="0.85">
    PHANTOM GRID™ Broadcast Subtitle Standard  •  32-Band Real-Time Audio Resonance Active  •  60 FPS Sync
  </text>
</svg>
"""


# ── Standalone CLI Entry Point ───────────────────────────────────────────────
def main() -> None:
    import argparse
    parser = argparse.ArgumentParser(description="PHANTOM GRID Neon Audio Spectrum Visualizer")
    parser.add_argument("--out", default="tools/phantom_grid_cinema/audio_spectrum_demo.svg", help="Output SVG path")
    parser.add_argument("--time", type=float, default=1.25, help="Simulation time in seconds")
    parser.add_argument("--bands", type=int, default=32, help="Number of equalizer bands")
    args = parser.parse_args()

    vis = NeonAudioVisualizer(num_bands=args.bands)
    svg_content = vis.render_standalone_svg(t=args.time)

    with open(args.out, "w", encoding="utf-8") as f:
        f.write(svg_content)

    print(f"✅ [SUCCESS] Neon Audio Spectrum Visualizer SVG generated: {args.out}")
    print(f"   Bands: {args.bands} | Canvas: 1920x1080 | Standard: PG-ARCH-CINEMA-MANIFESTO-2026")


if __name__ == "__main__":
    main()
