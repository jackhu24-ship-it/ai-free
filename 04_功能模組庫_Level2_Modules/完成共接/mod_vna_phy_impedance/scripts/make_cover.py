# -*- coding: ascii -*-
"""Generate Rule 65 1920x1080 16:9 cover PNG for PG-MOD-84-VNA-PHY-ORACLE."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "cover_image.png"

W, H = 1920, 1080
BG = (11, 15, 25)          # obsidian
FG = (235, 240, 255)
ACC = (245, 184, 64)       # technical gold
ACC2 = (56, 189, 248)      # cyan
PANEL = (18, 24, 38)


def _font(size: int):
    try:
        return ImageFont.truetype("DejaVuSans-Bold.ttf", size)
    except Exception:
        try:
            return ImageFont.truetype("arialbd.ttf", size)
        except Exception:
            return ImageFont.load_default()


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # border + HUD panels
    d.rectangle([24, 24, W - 24, H - 24], outline=ACC, width=4)
    d.rectangle([60, 620, W - 60, H - 60], fill=PANEL, outline=ACC2, width=2)

    title_f = _font(72)
    sub_f = _font(40)
    hud_f = _font(30)

    d.text((80, 80), "PG-MOD-84-VNA-PHY-ORACLE", font=title_f, fill=ACC)
    d.text((80, 170), "VNA PHYSICAL-LAYER IMPEDANCE ORACLE", font=sub_f, fill=FG)
    d.text((80, 235), "DUAL-TOPOLOGY ROUTING + SELF-RESONANCE (SRF) DEFENSE", font=sub_f, fill=ACC2)

    # smith-chart-ish rings (decorative, pure vector)
    cx, cy, r0 = 1500, 360, 150
    for k in (0.4, 0.7, 1.0):
        d.ellipse([cx - r0 * k, cy - r0 * k, cx + r0 * k, cy + r0 * k], outline=ACC2, width=2)
    d.line([cx - r0, cy, cx + r0, cy], fill=ACC2, width=2)
    d.line([cx, cy - r0, cx, cy + r0], fill=ACC2, width=2)

    hud = [
        "SPEC-FIRST 4-DIAGRAM-1-TABLE",
        "PHASE1 INGRESS  PHASE2 STAGING  PHASE3 COMPUTE  PHASE4 GOVERNANCE",
        "1-PORT S11   Z = Z0*(1+S11)/(1-S11)",
        "2-PORT SHUNT-THRU   Z = 25 * S21 / (1 - S21)   (|Z| < 1 OHM)",
        "SOL CAL KIT C0-C3 / L0-L3   PORT-EXTENSION DE-EMBED",
        "SRF POLARITY FLIP  ->  1.35x RIGID DAMPING",
        "50.0 GB VRAM HARD BREAKER   ASIL-D-STYLE GUARD",
        "3-PASS DoD ZDR  0xAA -> 0x55 -> 0x00   RESIDUAL 0.00 MB",
        "WORM SHA-256 RECEIPT",
        "HONEST SCOPE: pure-Python v1.0; Rust<=1.85us NOT claimed;",
        "HIL_PHYSICAL reserved; no TMR/FMEDA; no instrument claimed",
    ]
    y = 650
    for line in hud:
        d.text((90, y), line, font=hud_f, fill=FG)
        y += 38

    img.save(OUT, format="PNG")
    print(f"cover written: {OUT} ({W}x{H})")


if __name__ == "__main__":
    main()
