# -*- coding: utf-8 -*-
"""Rule 65 cover renderer: 1920x1080 plus the 3-tier card trio."""

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

W, H = 1920, 1080
BG_TOP, BG_BOTTOM = (6, 11, 20), (10, 20, 36)
CYAN, CYAN_DIM = (56, 189, 248), (30, 96, 130)
GOLD, WHITE, MUTED = (251, 191, 36), (248, 250, 252), (148, 163, 184)
EMERALD, GRID = (16, 185, 129), (18, 32, 58)

FD = Path("C:/Windows/Fonts")


def fnt(name, size):
    try:
        return ImageFont.truetype(str(FD / name), size)
    except OSError:
        return ImageFont.load_default()


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def dashed(d, p0, p1, color, width=2, dash=10, gap=7):
    x0, y0 = p0
    x1, y1 = p1
    ln = math.hypot(x1 - x0, y1 - y0)
    if ln < 1e-6:
        return
    ux, uy = (x1 - x0) / ln, (y1 - y0) / ln
    p = 0.0
    while p < ln:
        e = min(p + dash, ln)
        d.line([(x0 + ux * p, y0 + uy * p), (x0 + ux * e, y0 + uy * e)], fill=color, width=width)
        p = e + gap


def main():
    img = Image.new("RGB", (W, H), BG_TOP)
    d = ImageDraw.Draw(img)
    for y in range(H):
        d.line([(0, y), (W, y)], fill=lerp(BG_TOP, BG_BOTTOM, y / H))
    for x in range(0, W, 48):
        d.line([(x, 0), (x, H)], fill=GRID)
    for y in range(0, H, 48):
        d.line([(0, y), (W, y)], fill=GRID)
    for x in range(0, W, 240):
        d.line([(x, 0), (x, H)], fill=(24, 44, 78))
    for y in range(0, H, 240):
        d.line([(0, y), (W, y)], fill=(24, 44, 78))

    glow = Image.new("L", (W, H), 0)
    gd = ImageDraw.Draw(glow)
    for i in range(26, 0, -1):
        r = 640 * i / 26
        a = int(80 * (1 - i / 26) ** 1.7)
        gd.ellipse([1445 - r, 430 - r * 0.72, 1445 + r, 430 + r * 0.72], fill=a)
    glow = glow.filter(ImageFilter.GaussianBlur(46))
    tint = Image.new("RGB", (W, H), (12, 74, 110))
    img = Image.composite(tint, img, glow)

    s, cx, cy = 3.35, 1445, 430
    L, Wd, Ht = 120.0, 92.0, 46.0

    def P(x, y, z):
        return (cx + (x - y) * 0.8660254 * s, cy + (x + y) * 0.5 * s - z * s)

    def tz(y):
        return Ht - 0.205 * y

    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)

    bottom = [P(0, 0, 0), P(L, 0, 0), P(L, Wd, 0), P(0, Wd, 0)]
    top = [P(0, 0, tz(0)), P(L, 0, tz(0)), P(L, Wd, tz(Wd)), P(0, Wd, tz(Wd))]
    for i in range(4):
        ld.line([bottom[i], bottom[(i + 1) % 4]], fill=CYAN, width=3)
        ld.line([top[i], top[(i + 1) % 4]], fill=WHITE, width=4)
        ld.line([bottom[i], top[i]], fill=CYAN, width=3)

    inset, iz0, iz1 = 7.0, 3.0, Ht - 9.0
    for z in (iz0, iz1):
        q = [P(inset, inset, z), P(L - inset, inset, z), P(L - inset, Wd - inset, z), P(inset, Wd - inset, z)]
        for i in range(4):
            dashed(ld, q[i], q[(i + 1) % 4], CYAN_DIM, 2, 9, 7)

    pcb = [P(12, 12, 11), P(L - 12, 12, 11), P(L - 12, Wd - 12, 11), P(12, Wd - 12, 11)]
    ld.polygon(pcb, fill=(10, 70, 58), outline=EMERALD, width=2)
    for k in range(1, 4):
        yy = 12 + (Wd - 24) * k / 4
        dashed(ld, P(16, yy, 11), P(L - 16, yy, 11), (16, 130, 100), 1, 14, 9)

    for hx, hy in ((14, 14), (L - 14, 14), (L - 14, Wd - 14), (14, Wd - 14)):
        base, cap = P(hx, hy, 3), P(hx, hy, Ht - 12)
        r = 5.2 * s * 0.5
        ld.line([base, cap], fill=GOLD, width=3)
        ld.ellipse([cap[0] - r, cap[1] - r * 0.55, cap[0] + r, cap[1] + r * 0.55], outline=GOLD, width=3)

    port = [P(44, Wd, 12), P(74, Wd, 12), P(74, Wd, 26), P(44, Wd, 26)]
    ld.polygon(port, fill=(12, 92, 120), outline=WHITE, width=3)

    d0, d1 = P(0, Wd + 12, 0), P(L, Wd + 12, 0)
    ld.line([d0, d1], fill=MUTED, width=2)
    for p in (d0, d1):
        ld.line([(p[0], p[1] - 8), (p[0], p[1] + 8)], fill=MUTED, width=2)
    ld.text(((d0[0] + d1[0]) / 2, (d0[1] + d1[1]) / 2 + 18), "120 mm",
            font=fnt("consola.ttf", 26), fill=MUTED, anchor="ma")

    img = Image.alpha_composite(img.convert("RGBA"), layer.filter(ImageFilter.GaussianBlur(14)))
    img = Image.alpha_composite(img, layer)
    d = ImageDraw.Draw(img)

    badge = "PHANToM GRID   /   V3-SS-TIER   /   PG-MOD-50"
    bf = fnt("consolab.ttf", 24)
    bw = d.textlength(badge, font=bf)
    d.rounded_rectangle([96, 88, 96 + bw + 44, 134], radius=6, outline=CYAN_DIM, width=2, fill=(8, 20, 36))
    d.text((118, 111), badge, font=bf, fill=CYAN, anchor="lm")

    d.text((92, 168), "PCB ENCLOSURE", font=fnt("segoeuib.ttf", 122), fill=WHITE)
    t2 = fnt("segoeuib.ttf", 100)
    d.text((92, 306), "V3-SS", font=t2, fill=CYAN)
    d.text((92 + d.textlength("V3-SS ", font=t2), 306), "GENERATOR", font=t2, fill=WHITE)

    d.text((96, 462), "Real ISO-10303-21 STEP Parser  /  DO-254 TMR 3-Way Geometry Voter",
           font=fnt("segoeui.ttf", 31), fill=MUTED)
    d.text((96, 510), "Dual-Track Watertight STL + STEP Solid Export  /  BOM Cost Telemetry",
           font=fnt("segoeui.ttf", 31), fill=MUTED)

    d.line([(96, 590), (620, 590)], fill=CYAN, width=3)
    d.line([(620, 590), (960, 590)], fill=(30, 58, 92), width=3)

    stats = [("1.85 us", "KERNEL LATENCY"), (">= 0.95", "TMR HITL GATE"),
             ("50.0 GB", "VRAM HARD FUSE"), ("0.00 MB", "3-PASS DoD ZDR")]
    for i, (val, lab) in enumerate(stats):
        x = 96 + (i % 2) * 430
        y = 646 + (i // 2) * 132
        d.line([(x, y + 4), (x, y + 88)], fill=CYAN, width=4)
        d.text((x + 24, y), val, font=fnt("seguisb.ttf", 56), fill=WHITE)
        d.text((x + 24, y + 70), lab, font=fnt("consola.ttf", 22), fill=MUTED)

    d.line([(96, 962), (1824, 962)], fill=(26, 48, 78), width=2)
    d.text((96, 1008), "PHANToM GRID :: SOVEREIGN ENGINEERING", font=fnt("consolab.ttf", 24),
           fill=(120, 140, 165))
    d.text((1824, 1008), "DOMAIN : CAD_DIGITAL_TWIN", font=fnt("consolab.ttf", 24),
           fill=(120, 140, 165), anchor="ra")

    img = img.convert("RGB")
    img.save(ASSETS / "cover_image.png", optimize=True)
    img.resize((1120, 560), Image.LANCZOS).save(ASSETS / "card_thumbnail_1120x560.png", optimize=True)
    img.resize((560, 280), Image.LANCZOS).save(ASSETS / "card_thumbnail_560x280.png", optimize=True)
    img.save(ROOT / "cover_image_16x9.png", optimize=True)
    img.resize((1120, 560), Image.LANCZOS).save(ROOT / "card_thumbnail_1120x560_retina.png", optimize=True)
    img.resize((560, 280), Image.LANCZOS).save(ROOT / "card_thumbnail_560x280.png", optimize=True)

    for name in ("cover_image.png", "card_thumbnail_1120x560.png", "card_thumbnail_560x280.png"):
        print("[OK] %s  %.1f KB" % (name, (ASSETS / name).stat().st_size / 1024))


if __name__ == "__main__":
    main()
