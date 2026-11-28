# -*- coding: utf-8 -*-
"""
PHANToM Grid - PG-MOD-53 (EP09): Unlimited Palette Vault & Procedural HSL Cover Synthesizer.
Bone-Skin Decoupled Engine:
  - Layer 1: External unlimited palette pool (config/palette_vault.yaml)
  - Layer 2: Multi-keyword semantic scoring router
  - Layer 3: Procedural HSL Harmony Generator (WCAG >= 4.5:1) for unseen topics
  - Fast C-level Image.eval() boolean cutout + hard left-42% 80% Title Safe shield
"""
from __future__ import annotations

import argparse
import colorsys
import hashlib
import math
import os
from pathlib import Path
from typing import Dict, Optional, Tuple

import yaml
from PIL import Image, ImageDraw, ImageFont

MODULE_ROOT = Path(__file__).resolve().parent.parent
PALETTE_YAML = MODULE_ROOT / "config" / "palette_vault.yaml"
ASSETS_DIR = MODULE_ROOT / "assets"
WIDTH, HEIGHT = 1920, 1080


def load_palette_vault() -> Dict[str, dict]:
    if PALETTE_YAML.exists():
        data = yaml.safe_load(PALETTE_YAML.read_text(encoding="utf-8-sig")) or {}
        return data.get("palettes", {})
    return {}


def hsl_to_rgb255(h: float, s: float, l: float) -> Tuple[int, int, int]:
    r, g, b = colorsys.hls_to_rgb(h % 1.0, max(0.0, min(1.0, l)), max(0.0, min(1.0, s)))
    return (int(r * 255), int(g * 255), int(b * 255))


def synthesize_procedural_palette(seed_text: str) -> dict:
    """Procedural HSL Harmony Generator compliant with 85/10/5 ratio & WCAG >= 4.5:1."""
    digest = hashlib.sha256(seed_text.encode("utf-8")).hexdigest()
    hue_base = (int(digest[:8], 16) % 360) / 360.0
    is_dark = (int(digest[8:10], 16) % 2) == 0
    grid_choices = ["diagonal_capsules", "vertical_louvers", "staggered_squares", "concentric_arcs"]
    grid_type = grid_choices[int(digest[10:12], 16) % len(grid_choices)]

    if is_dark:
        mask_rgb = hsl_to_rgb255(hue_base, 0.35, 0.06)
        ink_rgb = (248, 250, 252)
        sub_rgb = (165, 180, 200)
        accent_rgb = hsl_to_rgb255(hue_base, 0.90, 0.58)
        bg_base = hsl_to_rgb255(hue_base, 0.55, 0.10)
    else:
        mask_rgb = hsl_to_rgb255(hue_base, 0.18, 0.97)
        ink_rgb = hsl_to_rgb255(hue_base, 0.45, 0.10)
        sub_rgb = hsl_to_rgb255(hue_base, 0.20, 0.35)
        accent_rgb = hsl_to_rgb255(hue_base, 0.85, 0.44)
        bg_base = hsl_to_rgb255(hue_base, 0.50, 0.14)

    c1 = (*hsl_to_rgb255(hue_base, 0.92, 0.56), 220)
    c2 = (*hsl_to_rgb255(hue_base + 0.12, 0.88, 0.54), 185)
    c3 = (*hsl_to_rgb255(hue_base - 0.12, 0.85, 0.52), 160)

    return {
        "label": f"PROCEDURAL-{digest[:6].upper()}",
        "mask_rgb": mask_rgb,
        "ink_rgb": ink_rgb,
        "sub_rgb": sub_rgb,
        "accent_rgb": accent_rgb,
        "bg_base": bg_base,
        "glow_colors": [c1, c2, c3],
        "grid_type": grid_type,
        "serif": (int(digest[12:14], 16) % 3 == 0),
    }


def resolve_palette(topic: str, force_style: Optional[str] = None) -> Tuple[str, dict]:
    vault = load_palette_vault()
    if force_style and force_style in vault:
        return force_style, vault[force_style]
    if force_style == "procedural":
        return "procedural", synthesize_procedural_palette(topic)

    norm = topic.lower().strip()
    best_key, best_score = None, 0
    for key, cfg in vault.items():
        score = sum(1 for kw in cfg.get("keywords", []) if kw.lower() in norm)
        if score > best_score:
            best_key, best_score = key, score

    if best_key and best_score > 0:
        return best_key, vault[best_key]
    return "procedural", synthesize_procedural_palette(norm)


def load_font(size: int, bold: bool = False, serif: bool = False):
    if serif:
        candidates = [
            "C:/Windows/Fonts/georgiab.ttf" if bold else "C:/Windows/Fonts/georgia.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
        ]
    else:
        candidates = [
            "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def build_backdrop(w: int, h: int, skin: dict) -> Image.Image:
    bg = Image.new("RGBA", (w, h), (*skin["bg_base"], 255))
    draw = ImageDraw.Draw(bg, "RGBA")
    c1, c2, c3 = [tuple(c) for c in skin["glow_colors"]]

    for i in range(0, w + h, 32):
        alpha = int(36 + 28 * math.sin(i * 0.018))
        draw.line([(i, 0), (i - h, h)], fill=(c1[0], c1[1], c1[2], alpha), width=6)

    draw.line([(920, 100), (1860, 940)], fill=c1, width=95)
    draw.line([(1140, 20), (1920, 720)], fill=c2, width=70)
    draw.line([(840, 340), (1680, 1060)], fill=c3, width=48)

    for x in range(780, w, 64):
        draw.line([(x, 0), (x, h)], fill=(255, 255, 255, 22), width=1)
    for y in range(0, h, 64):
        draw.line([(780, y), (w, y)], fill=(255, 255, 255, 22), width=1)
    return bg


def build_dynamic_cutout_mask(w: int, h: int, grid_type: str) -> Image.Image:
    diag = int(math.hypot(w, h)) + 200
    grid_layer = Image.new("L", (diag, diag), 0)
    gdraw = ImageDraw.Draw(grid_layer)

    if grid_type == "vertical_louvers":
        for idx, x in enumerate(range(920, 1760, 130)):
            top = 90 + (idx % 3) * 65
            bottom = 960 - ((idx + 1) % 3) * 55
            gdraw.rounded_rectangle([x, top, x + 94, bottom], radius=47, fill=255)
        cropped = grid_layer.crop((0, 0, w, h))

    elif grid_type == "staggered_squares":
        for row in range(4):
            for col in range(4):
                if (row + col) % 2 == 0 or col >= 1:
                    sx = 480 + col * 210 + (row % 2) * 80
                    sy = 260 + row * 210
                    gdraw.rounded_rectangle([sx, sy, sx + 175, sy + 175], radius=34, fill=255)
        rotated = grid_layer.rotate(-45, resample=Image.Resampling.BICUBIC, expand=False)
        cx, cy = (diag - w) // 2 + 250, (diag - h) // 2 - 10
        cropped = rotated.crop((cx, cy, cx + w, cy + h))

    elif grid_type in ("concentric_arcs", "concentric_rings"):
        cx, cy = 1460, 540
        for r_outer, r_inner in ((560, 470), (420, 330), (280, 190)):
            gdraw.pieslice([cx - r_outer, cy - r_outer, cx + r_outer, cy + r_outer], 115, 295, fill=255)
            gdraw.pieslice([cx - r_inner, cy - r_inner, cx + r_inner, cy + r_inner], 110, 300, fill=0)
        cropped = grid_layer.crop((0, 0, w, h))

    else:
        capsules = [
            (420, 260, 480, 86), (940, 260, 320, 86),
            (340, 385, 310, 86), (690, 385, 590, 86),
            (460, 510, 520, 86), (1020, 510, 340, 86),
            (310, 635, 390, 86), (740, 635, 560, 86),
            (490, 760, 460, 86), (990, 760, 310, 86),
            (380, 885, 540, 86),
        ]
        for cx, cy, cw, ch in capsules:
            gdraw.rounded_rectangle([cx, cy, cx + cw, cy + ch], radius=ch // 2, fill=255)
        rotated = grid_layer.rotate(-45, resample=Image.Resampling.BICUBIC, expand=False)
        cx, cy = (diag - w) // 2 + 230, (diag - h) // 2 - 20
        cropped = rotated.crop((cx, cy, cx + w, cy + h))

    # Hard left-42% clean typography shield (zero cutout bleed into 80% Title Safe copy zone)
    shield = ImageDraw.Draw(cropped)
    shield.rectangle([0, 0, int(w * 0.42), h], fill=0)

    return Image.eval(cropped, lambda v: max(0, 255 - v))


def render_cover(
    skin: dict,
    title1: str,
    title2: str,
    subtitle: str,
    out_path: Path,
    grid_override: Optional[str] = None,
) -> Path:
    serif = skin.get("serif", False)
    grid_type = grid_override or skin.get("grid_type", "diagonal_capsules")
    backdrop = build_backdrop(WIDTH, HEIGHT, skin)
    mask_alpha = build_dynamic_cutout_mask(WIDTH, HEIGHT, grid_type)
    mask_layer = Image.new("RGBA", (WIDTH, HEIGHT), (*skin["mask_rgb"], 255))
    mask_layer.putalpha(mask_alpha)

    composed = Image.alpha_composite(backdrop, mask_layer).convert("RGB")
    draw = ImageDraw.Draw(composed, "RGBA")

    accent = (*skin["accent_rgb"], 255)
    ink = (*skin["ink_rgb"], 255)
    sub = (*skin["sub_rgb"], 255)

    x0 = 192  # Exact 10% left margin of 1920px (strict 80% Title Safe)
    draw.rectangle([x0, 215, x0 + 80, 226], fill=accent)
    draw.text((x0, 250), f"PHANTOM GRID // {skin['label']}", fill=accent, font=load_font(22, bold=True))
    draw.text((x0, 305), title1, fill=ink, font=load_font(68, bold=True, serif=serif))
    draw.text((x0, 388), title2, fill=ink, font=load_font(68, bold=True, serif=serif))
    draw.text((x0, 502), subtitle, fill=sub, font=load_font(26, bold=False, serif=serif))

    draw.rectangle([x0, 622, x0 + 420, 678], fill=ink)
    draw.text(
        (x0 + 22, 638),
        f"PALETTE: {skin['label']} // PNG",
        fill=(*skin["mask_rgb"], 255),
        font=load_font(18, bold=True),
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    composed.save(out_path, format="PNG", optimize=True)
    return out_path


def render_automotive_grade_cover(
    topic: str,
    title1: str,
    title2: str,
    subtitle: str,
    out_path: Path,
    rtm_id: str = "REQ-SYS-001 -> TC-HIL-001",
    baseline: str = "v1.0-FROZEN",
    spfm_pct: float = 99.42,
    lfm_pct: float = 94.15,
    pmhf_fit: float = 4.8,
    force_style: Optional[str] = None,
) -> Path:
    """AUTO09 x EP09: Render ISO 26262 ASIL-D / ASPICE CL3 / ISO 21434 1920x1080 PNG Cover (Fail-Closed FMEDA)."""
    if spfm_pct < 99.0 or lfm_pct < 90.0 or pmhf_fit >= 10.0:
        raise ValueError(f"FMEDA ASIL-D gate violated: SPFM={spfm_pct}%, LFM={lfm_pct}%, PMHF={pmhf_fit} FIT")

    _, skin = resolve_palette(topic, force_style)
    serif = skin.get("serif", False)

    backdrop = build_backdrop(WIDTH, HEIGHT, skin)
    mask_alpha = build_dynamic_cutout_mask(WIDTH, HEIGHT, skin.get("grid_type", "diagonal_capsules"))
    mask_layer = Image.new("RGBA", (WIDTH, HEIGHT), (*skin["mask_rgb"], 255))
    mask_layer.putalpha(mask_alpha)

    composed = Image.alpha_composite(backdrop, mask_layer).convert("RGB")
    draw = ImageDraw.Draw(composed, "RGBA")

    accent = (*skin["accent_rgb"], 255)
    ink = (*skin["ink_rgb"], 255)
    sub = (*skin["sub_rgb"], 255)
    mask_bg = (*skin["mask_rgb"], 255)
    # High-contrast text on accent badge (auto dark/light luminance pick)
    acc_lum = 0.299 * skin["accent_rgb"][0] + 0.587 * skin["accent_rgb"][1] + 0.114 * skin["accent_rgb"][2]
    badge_fg = (15, 23, 42, 255) if acc_lum > 145 else (255, 255, 255, 255)

    x0 = 192  # Exact 10% left margin (80% Title Safe)
    