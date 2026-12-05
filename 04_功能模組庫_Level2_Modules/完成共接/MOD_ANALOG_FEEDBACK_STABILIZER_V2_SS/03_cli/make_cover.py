# -*- coding: utf-8 -*-
"""
PHANToM Grid :: module cover generator (1920x1080 PNG).

Deterministic: same inputs -> byte-identical layout. Pure PIL, no network.

Usage:
    python make_cover.py --module MOD_X --title "LINE ONE|LINE TWO" \
        --sub "SUBTITLE" --domain CAD_DIGITAL_TWIN --accent 38BDF8 \
        --accent2 FBBF24 --kpi "47/47|GATE 1+2 PASS" --kpi "2|ZDR PASSES" \
        --kpi "0.00|MB RESIDUAL" --kpi "REAL|DXF 43546 B" \
        --out ../assets/cover_image_16x9.png
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
MARGIN = 120
def _font_root() -> Path:
    for key in ("SystemRoot", "WINDIR"):
        value = os.environ.get(key)
        if value and (Path(value) / "Fonts").is_dir():
            return Path(value) / "Fonts"
    return Path("/usr/share/fonts")


FONT_DIR = _font_root()
F_BOLD = FONT_DIR / "arialbd.ttf"
F_REG = FONT_DIR / "arial.ttf"
F_MONO = FONT_DIR / "consola.ttf"
F_MONOB = FONT_DIR / "consolab.ttf"


def hex_rgb(value: str):
    value = value.lstrip("#")
    return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4))


def load(path: Path, size: int) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype(str(path), size)
    except Exception:
        return ImageFont.load_default()


def fit(draw, text, path: Path, size: int, max_w: int) -> ImageFont.FreeTypeFont:
    while size > 12:
        font = load(path, size)
        box = draw.textbbox((0, 0), text, font=font)
        if box[2] - box[0] <= max_w:
            return font
        size -= 4
    return load(path, 12)


def vgrad(top, bottom):
    img = Image.new("RGB", (1, H))
    px = img.load()
    for y in range(H):
        t = y / (H - 1)
        px[0, y] = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
    return img.resize((W, H))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--module", required=True)
    ap.add_argument("--title", required=True, help="use | to split lines")
    ap.add_argument("--sub", default="")
    ap.add_argument("--domain", default="ORCHESTRATOR")
    ap.add_argument("--accent", default="38BDF8")
    ap.add_argument("--accent2", default="FBBF24")
    ap.add_argument("--base", default="0B0F19")
    ap.add_argument("--kpi", action="append", default=[])
    ap.add_argument("--tag", default="SS-TIER")
    ap.add_argument("--note", default="")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    base = hex_rgb(args.base)
    acc = hex_rgb(args.accent)
    acc2 = hex_rgb(args.accent2)
    top = tuple(min(255, c + 10) for c in base)
    bottom = tuple(max(0, c - 6) for c in base)

    img = vgrad(top, bottom)
    draw = ImageDraw.Draw(img, "RGBA")

    # engineering grid
    for x in range(0, W + 1, 60):
        draw.line([(x, 0), (x, H)], fill=(*acc, 16), width=1)
    for y in range(0, H + 1, 60):
        draw.line([(0, y), (W, y)], fill=(*acc, 12), width=1)

    # accent rails
    draw.rectangle([0, 0, W, 10], fill=(*acc, 255))
    draw.rectangle([0, H - 6, W, H], fill=(*acc2, 235))

    # corner brackets (kept clear of the title block and the footer)
    s, t = 56, 7
    for cx, cy, dx, dy in (
        (MARGIN, 64, 1, 1),
        (W - MARGIN, 64, -1, 1),
        (MARGIN, H - 88, 1, -1),
        (W - MARGIN, H - 88, -1, -1),
    ):
        draw.line([(cx, cy), (cx + dx * s, cy)], fill=(*acc2, 220), width=t)
        draw.line([(cx, cy), (cx, cy + dy * s)], fill=(*acc2, 220), width=t)

    max_w = W - 2 * MARGIN

    # module id
    draw.text((MARGIN, 132), args.module, font=fit(draw, args.module, F_MONOB, 40, max_w), fill=(*acc, 255))

    # title
    y = 236
    for line in args.title.split("|"):
        font = fit(draw, line, F_BOLD, 104, max_w)
        draw.text((MARGIN, y), line, font=font, fill=(255, 255, 255))
        y += 118

    # subtitle
    if args.sub:
        font = fit(draw, args.sub, F_REG, 40, max_w)
        draw.text((MARGIN, y + 24), args.sub, font=font, fill=(150, 170, 190))

    # measurement note
    note = args.note or "MEASURED ON BUILD HOST / NOTHING FABRICATED"
    draw.line([(MARGIN, y + 104), (MARGIN + 96, y + 104)], fill=(*acc, 220), width=4)
    draw.text((MARGIN + 118, y + 88), note, font=fit(draw, note, F_MONO, 26, max_w - 118),
              fill=(*acc, 200))

    # tag pill
    pill_font = load(F_MONOB, 30)
    pill_text = args.tag
    pb = draw.textbbox((0, 0), pill_text, font=pill_font)
    pw = pb[2] - pb[0] + 48
    ph = 60
    px, py = W - MARGIN - pw, 120
    draw.rounded_rectangle([px, py, px + pw, py + ph], 8, outline=(*acc2, 255), width=3)
    draw.text((px + 24, py + 14), pill_text, font=pill_font, fill=(*acc2, 255))

    # KPI row
    if args.kpi:
        cols = min(4, len(args.kpi))
        cell_w = max_w // cols
        ky = H - 360
        draw.line([(MARGIN, ky - 34), (W - MARGIN, ky - 34)], fill=(*acc, 90), width=2)
        for i, item in enumerate(args.kpi[: cols * 2]):
            if i >= cols:
                break
            value, _, label = item.partition("|")
            cx = MARGIN + i * cell_w
            vfont = fit(draw, value, F_MONOB, 56, cell_w - 24)
            draw.text((cx, ky), value, font=vfont, fill=(*acc2, 255))
            lfont = fit(draw, label.upper(), F_MONO, 24, cell_w - 24)
            draw.text((cx, ky + 78), label.upper(), font=lfont, fill=(130, 150, 170))

    # footer
    foot = f"PHANTOM GRID // {args.domain} // SOVEREIGN LEVEL 2"
    draw.text((MARGIN, H - 48), foot, font=load(F_MONO, 24), fill=(120, 140, 160))

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, format="PNG", optimize=True)
    print(f"wrote {out}  {out.stat().st_size} bytes  {img.size[0]}x{img.size[1]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
