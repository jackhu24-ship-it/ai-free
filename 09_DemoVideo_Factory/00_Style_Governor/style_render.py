#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM GRID :: STYLE RENDERER
吃 style_spec.json（風格契約）+ facts.json（真實內容）→ 輸出 MP4

關鍵設計：風格與內容完全解耦。
  · style_spec 只管長相（palette / type / motion / narration / 節奏）
  · facts 只管事實（每個數字都必須可回查）
  → 換賽事只換 facts；換題材只換 spec；兩者互不污染

四具視覺引擎（engine 由 spec 的亮度/能量自動挑，也可 --engine 指定）：
  hud      暗底網格 + 巨型數字（工程/開發者）
  keynote  亮底大字 + 留白（商業/產品）
  cyber    霓虹 + 故障位移 + 掃描線（資安）
  iso      等角 2.5D 方塊架構 + 連線繪入（系統/車規/硬體）

用法：
  python style_render.py --spec out/style_spec_28.json --facts facts_qnx.json --out-dir renders
"""
from __future__ import annotations

import argparse
import asyncio
import json
import math
import os
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1920, 1080, 30
FONTS = Path(r"C:\Windows\Fonts")
FONT_FILES = {
    "bahnschrift": "bahnschrift.ttf",
    "segoe ui": "segoeui.ttf",
    "segoe ui light": "segoeuil.ttf",
    "segoe ui semibold": "seguisb.ttf",
    "consolas": "consola.ttf",
    "georgia": "georgia.ttf",
    "arial": "arial.ttf",
}
LEAD, TAIL = 0.7, 0.6


# ------------------------------------------------------------------ utils
def hex2rgb(s: str):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def mix(c1, c2, a):
    a = max(0.0, min(1.0, a))
    return tuple(int(c1[i] + (c2[i] - c1[i]) * a) for i in range(3))


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def eio(x):
    x = max(0.0, min(1.0, x))
    return 3 * x * x - 2 * x * x * x


def clamp01(x):
    return max(0.0, min(1.0, x))


def font(kind: str, size: int) -> ImageFont.FreeTypeFont:
    fn = FONT_FILES.get(kind.lower(), FONT_FILES["segoe ui"])
    p = FONTS / fn
    if not p.exists():
        p = FONTS / "arial.ttf"
    return ImageFont.truetype(str(p), size)


def text_w(d, txt, fnt):
    box = d.textbbox((0, 0), txt, font=fnt)
    return box[2] - box[0]


def fit_font(kind, txt, size, max_w, min_size=28):
    while size > min_size:
        f = font(kind, size)
        if font_measure(txt, f) <= max_w:
            return f
        size -= 4
    return font(kind, min_size)


_meas = ImageDraw.Draw(Image.new("RGB", (8, 8)))


def font_measure(txt, fnt):
    box = _meas.textbbox((0, 0), txt, font=fnt)
    return box[2] - box[0]


# ------------------------------------------------------------------ audio
def decode_mp3(path, sr):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1",
                          "-ar", str(sr), "-"], capture_output=True).stdout
    return np.frombuffer(raw, dtype="<f4").astype(np.float32)


def tts_beats(beats, voice, out: Path):
    import edge_tts
    meta = []
    for i, b in enumerate(beats):
        mp3 = out / f"vo_{i}.mp3"
        words = []

        async def gen(text=b["vo"], path=mp3, w=words):
            comm = edge_tts.Communicate(text, voice, rate=b.get("rate", "+2%"),
                                        boundary="WordBoundary")
            with open(path, "wb") as f:
                async for ch in comm.stream():
                    if ch["type"] == "audio":
                        f.write(ch["data"])
                    elif ch["type"] == "WordBoundary":
                        w.append(dict(t=ch["offset"] / 1e7, d=ch["duration"] / 1e7, w=ch["text"]))

        asyncio.run(gen())
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                    "-of", "csv=p=0", str(mp3)],
                                   capture_output=True, text=True).stdout.strip())
        meta.append(dict(id=b["id"], mp3=str(mp3), vo_dur=dur, words=words))
        print(f"[tts] {b['id']:7s} {dur:5.2f}s  words={len(words)}")
    return meta


def build_audio(meta, total, out: Path, bed_kind):
    SR = 44100
    n = int(total * SR)
    rng = np.random.default_rng(11)
    t = np.arange(n) / SR

    if bed_kind == "warm":
        bed = 0.5 * np.sin(2 * np.pi * 220 * t) + 0.3 * np.sin(2 * np.pi * 277.18 * t + .5)
    elif bed_kind == "pulse":
        bed = 0.45 * np.sin(2 * np.pi * 110 * t) * (0.55 + 0.45 * np.sin(2 * np.pi * 2 * t))
    else:
        bed = 0.5 * np.sin(2 * np.pi * 55 * t) + 0.33 * np.sin(2 * np.pi * 82.41 * t + .7)

    pad = rng.normal(0, 1, n)
    y = np.cumsum(pad) * 0.0006
    y = y - np.convolve(y, np.ones(2001) / 2001, mode="same")
    bed = 0.10 * bed + 0.45 * y / (np.max(np.abs(y)) + 1e-9)
    bed *= 0.55 + 0.45 * np.sin(2 * np.pi * 0.05 * t - 1.2)
    fin = int(1.6 * SR)
    bed[:fin] *= np.linspace(0, 1, fin)
    fout = int(2.0 * SR)
    bed[-fout:] *= np.linspace(1, 0, fout)

    mixbuf = bed.copy()
    for m in meta:
        pcm = decode_mp3(m["mp3"], SR)
        c = int(m["vo_at"] * SR)
        end = min(n, c + len(pcm))
        mixbuf[c:end] += pcm[:end - c]

    # soft clip + normalise to -1.5 dBFS
    mixbuf = np.tanh(mixbuf * 1.15)
    mixbuf = mixbuf / (np.max(np.abs(mixbuf)) + 1e-9) * 0.84
    wav = out / "mix.wav"
    st = (np.clip(mixbuf, -1, 1) * 32767).astype("<i2")
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(np.repeat(st[:, None], 2, axis=1).tobytes())
    print(f"[audio] {wav}  {total:.2f}s")
    return wav


# ------------------------------------------------------------------ theme
class Theme:
    def __init__(self, spec, engine):
        c = spec["chosen"]
        p = c["palette"]
        self.bg = hex2rgb(p["bg"])
        self.fg = hex2rgb(p["fg"])
        self.dim = hex2rgb(p["dim"])
        self.acc = [hex2rgb(x) for x in p["accent"]]
        self.warn = hex2rgb(p.get("warn", p["accent"][0]))
        ty = c["type"]
        self.f_display = ty["display"].lower()
        self.f_body = ty["body"].lower()
        self.f_mono = ty["mono"].lower()
        self.title_pt = ty["title_pt"]
        self.body_pt = ty["body_pt"]
        self.engine = engine
        self.grid = c["motion"].get("grid", True)
        self.scan = c["motion"].get("scanline", False)


# ------------------------------------------------------------------ engines
def bg_flat(th: Theme, grid=True):
    im = Image.new("RGB", (W, H), th.bg)
    if not grid:
        return im
    d = ImageDraw.Draw(im)
    g = mix(th.bg, th.acc[0], 0.07)
    for x in range(0, W, 64):
        d.line([(x, 0), (x, H)], fill=g, width=1)
    for y in range(0, H, 64):
        d.line([(0, y), (W, y)], fill=g, width=1)
    return im


def vignette(im, strength=1.0):
    v = Image.new("L", (W, H), 0)
    ImageDraw.Draw(v).ellipse([-W * .28, -H * .38, W * 1.28, H * 1.38], fill=255)
    v = v.filter(ImageFilter.GaussianBlur(230 * strength))
    return Image.composite(im, Image.new("RGB", (W, H), (0, 0, 0)), v)


def scanlines(im, a=18):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for y in range(0, H, 4):
        d.line([(0, y), (W, y)], fill=(0, 0, 0, a), width=1)
    return Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")


# ---- 預算背景（每支片只算一次，避免每幀重算高斯模糊） ----
_BG = {}


def bg_theme(th: "Theme", grid=True, vig=True, strength=1.0):
    key = (th.bg, th.acc[0], grid, vig, round(strength, 2))
    if key not in _BG:
        im = bg_flat(th, grid)
        _BG[key] = vignette(im, strength) if vig else im
    return _BG[key].copy()


_SCAN = {}


def scan_cached(im, a=18):
    k = a
    if k not in _SCAN:
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for y in range(0, H, 4):
            d.line([(0, y), (W, y)], fill=(0, 0, 0, a), width=1)
        _SCAN[k] = ov
    return Image.alpha_composite(im.convert("RGBA"), _SCAN[k]).convert("RGB")


def draw_caption(im, txt, th: Theme, alpha=1.0):
    if not txt:
        return im
    d = ImageDraw.Draw(im)
    f = font(th.f_body, 40)
    tw = font_measure(txt, f)
    bw = min(W - 240, tw + 90)
    bh = 86
    x0, y0 = (W - bw) // 2, H - 150
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dl = ImageDraw.Draw(layer)
    dl.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=10,
                         fill=th.bg + (int(232 * alpha),),
                         outline=mix(th.bg, th.acc[0], 0.55) + (int(150 * alpha),), width=2)
    im = Image.alpha_composite(im.convert("RGBA"), layer).convert("RGB")
    d = ImageDraw.Draw(im)
    d.text((W // 2, y0 + bh // 2), txt, font=f, fill=th.fg, anchor="mm")
    return im


def beat1_hud(im, p, th: Theme, fx):
    im = bg_theme(th)
    d = ImageDraw.Draw(im)
    a = ease(p / 0.35)
    kick = fx["kicker"]
    d.text((140, 300), kick, font=font(th.f_mono, 30),
           fill=mix(th.bg, th.acc[0], a), anchor="la")
    d.rectangle([140, 352, 140 + int(180 * a), 356], fill=mix(th.bg, th.acc[0], a))
    d.text((136, 410), fx["title"], font=fit_font(th.f_display, fx["title"], th.title_pt, W - 300),
           fill=mix(th.bg, th.fg, ease(p / 0.45)), anchor="la")
    d.text((140, 620), fx["subtitle"], font=font(th.f_body, 44),
           fill=mix(th.bg, th.dim, ease((p - .2) / .4)), anchor="la")
    return im


def beat2_hud(im, p, th: Theme, fx):
    im = bg_theme(th)
    d = ImageDraw.Draw(im)
    ms = fx["metrics"]
    cw = (W - 280) // len(ms)
    for i, m in enumerate(ms):
        st = clamp01((p - i * 0.12) / 0.3)
        x = 140 + i * cw
        val = m["value"]
        # roll-up of numeric part
        try:
            num = float(val.replace(",", ""))
            shown = num * ease(st)
            if num == 0:
                s = val
            elif num < 10:
                s = f"{shown:.1f}"
            else:
                s = f"{shown:,.0f}"
        except ValueError:
            s = val
        d.text((x, 380), s, font=fit_font(th.f_display, val, 150, cw - 60),
               fill=mix(th.bg, th.fg, ease(st)), anchor="la")
        d.text((x, 560), m["unit"], font=font(th.f_mono, 42),
               fill=mix(th.bg, th.acc[0], ease(st)), anchor="la")
        d.line([(x, 640), (x + cw - 70, 640)], fill=mix(th.bg, th.dim, .5), width=2)
        d.text((x, 668), m["label"], font=font(th.f_body, 32),
               fill=mix(th.bg, th.dim, ease(st)), anchor="la")
    return im


def beat3_hud(im, p, th: Theme, fx):
    im = bg_theme(th)
    d = ImageDraw.Draw(im)
    chips = fx["flow"]
    n = len(chips)
    for i, c in enumerate(chips):
        st = clamp01((p - i * 0.14) / 0.3)
        w = 330
        x = 140 + i * (w + 60)
        y = 420
        col = mix(th.bg, th.acc[i % 2], st)
        d.rounded_rectangle([x, y, x + w, y + 120], radius=8,
                            fill=None, outline=col, width=2)
        d.text((x + 26, y + 34), c["label"], font=font(th.f_body, 34),
               fill=mix(th.bg, th.fg, st), anchor="la")
        d.text((x + 26, y + 82), c.get("sub", ""), font=font(th.f_mono, 24),
               fill=mix(th.bg, th.dim, st), anchor="la")
        if i < n - 1:
            ax0 = x + w + 8
            ax1 = x + w + 52
            aa = clamp01((p - (i + 1) * 0.14) / 0.2)
            d.line([(ax0, y + 60), (ax0 + (ax1 - ax0) * aa, y + 60)],
                   fill=mix(th.bg, th.acc[0], aa), width=3)
            if aa > 0.9:
                d.polygon([(ax1, y + 60), (ax1 - 14, y + 52), (ax1 - 14, y + 68)],
                          fill=th.acc[0])
    d.text((140, 700), fx["close"], font=font(th.f_body, 40),
           fill=mix(th.bg, th.fg, ease((p - .35) / .3)), anchor="la")
    return im


def beat1_keynote(im, p, th: Theme, fx):
    im = Image.new("RGB", (W, H), th.bg)
    d = ImageDraw.Draw(im)
    a = ease(p / 0.4)
    d.text((W // 2, 300), fx["kicker"], font=font(th.f_mono, 28),
           fill=mix(th.bg, th.dim, a), anchor="ma")
    d.text((W // 2, 430), fx["title"],
           font=fit_font(th.f_display, fx["title"], 132, W - 400),
           fill=mix(th.bg, th.fg, a), anchor="ma")
    d.line([(W // 2 - 90, 520), (W // 2 + 90, 520)],
           fill=mix(th.bg, th.dim, a), width=2)
    d.text((W // 2, 585), fx["subtitle"], font=font(th.f_body, 46),
           fill=mix(th.bg, th.dim, ease((p - .25) / .35)), anchor="ma")
    return im


def beat2_keynote(im, p, th: Theme, fx):
    im = Image.new("RGB", (W, H), th.bg)
    d = ImageDraw.Draw(im)
    idx = min(len(fx["metrics"]) - 1, int(p * len(fx["metrics"])))
    m = fx["metrics"][idx]
    d.text((W // 2, 430), m["value"] + " " + m["unit"],
           font=fit_font(th.f_display, m["value"] + m["unit"], 260, W - 400),
           fill=th.fg, anchor="mm")
    d.text((W // 2, 600), m["label"], font=font(th.f_body, 42), fill=th.dim, anchor="ma")
    d.text((W // 2, 850), f"{idx + 1} / {len(fx['metrics'])}", font=font(th.f_mono, 28),
           fill=th.dim, anchor="ma")
    return im


def beat3_keynote(im, p, th: Theme, fx):
    im = Image.new("RGB", (W, H), th.bg)
    d = ImageDraw.Draw(im)
    y = 400
    for i, c in enumerate(fx["flow"]):
        st = ease(clamp01((p - i * .15) / .3))
        d.text((W // 2, y), c["label"], font=font(th.f_display, 72),
               fill=mix(th.bg, th.fg, st), anchor="ma")
        y += 105
    d.text((W // 2, 845), fx["close"], font=font(th.f_body, 40),
           fill=mix(th.bg, th.dim, ease((p - .45) / .3)), anchor="ma")
    return im


def beat1_cyber(im, p, th: Theme, fx):
    im = bg_theme(th, strength=1.2)
    d = ImageDraw.Draw(im)
    a = ease(p / 0.3)
    off = int(6 * math.sin(p * 18))
    d.text((140 + off, 300), fx["kicker"], font=font(th.f_mono, 30),
           fill=mix(th.bg, th.acc[0], a), anchor="la")
    t_fill = mix(th.bg, th.fg, a)
    d.text((140, 400), fx["title"], font=fit_font(th.f_display, fx["title"], th.title_pt, W - 300),
           fill=mix(th.bg, th.acc[1], a * .7), anchor="la")
    d.text((134, 396), fx["title"], font=fit_font(th.f_display, fx["title"], th.title_pt, W - 300),
           fill=t_fill, anchor="la")
    d.text((140, 640), fx["subtitle"], font=font(th.f_mono, 40),
           fill=mix(th.bg, th.acc[0], ease((p - .2) / .3)), anchor="la")
    im = scan_cached(im)
    return im


def beat2_cyber(im, p, th: Theme, fx):
    im = bg_theme(th, strength=1.2)
    d = ImageDraw.Draw(im)
    ms = fx["metrics"]
    cw = (W - 280) // len(ms)
    for i, m in enumerate(ms):
        st = clamp01((p - i * 0.12) / 0.3)
        x = 140 + i * cw + (4 if i % 2 else 0)
        d.text((x, 380), m["value"], font=font(th.f_display, 140),
               fill=mix(th.bg, th.fg, ease(st)), anchor="la")
        d.text((x, 540), m["unit"], font=font(th.f_mono, 44),
               fill=mix(th.bg, th.acc[1], ease(st)), anchor="la")
        d.line([(x, 620), (x + cw - 60, 620)],
               fill=mix(th.bg, th.acc[0], .6 * st), width=3)
        d.text((x, 650), m["label"], font=font(th.f_mono, 26),
               fill=mix(th.bg, th.dim, st), anchor="la")
    im = scan_cached(im)
    return im


def beat3_cyber(im, p, th: Theme, fx):
    im = bg_theme(th, strength=1.2)
    d = ImageDraw.Draw(im)
    for i, c in enumerate(fx["flow"]):
        st = clamp01((p - i * 0.14) / 0.3)
        y = 360 + i * 130
        col = th.acc[i % 2]
        d.text((180, y), ">>", font=font(th.f_mono, 44), fill=mix(th.bg, col, st), anchor="la")
        d.text((280, y), c["label"], font=font(th.f_body, 52),
               fill=mix(th.bg, th.fg, st), anchor="la")
        d.text((900, y + 10), c.get("sub", ""), font=font(th.f_mono, 28),
               fill=mix(th.bg, th.dim, st), anchor="la")
    d.text((180, 850), fx["close"], font=font(th.f_body, 38),
           fill=mix(th.bg, th.acc[0], ease((p - .4) / .3)), anchor="la")
    im = scan_cached(im)
    return im


# ---- isometric 2.5D ---------------------------------------------------
ISO_C, ISO_S = math.cos(math.pi / 6), math.sin(math.pi / 6)


def iso_pt(x, y, z=0.0, ox=W / 2, oy=520.0, s=1.0):
    return (ox + (x - y) * ISO_C * s, oy + (x + y) * ISO_S * s - z * s)


def iso_grid(im, th: Theme, span=7, step=1, s=88.0):
    d = ImageDraw.Draw(im)
    col = mix(th.bg, th.acc[0], 0.10)
    for i in range(-span, span + 1, step):
        a = iso_pt(i, -span, 0, s=s)
        b = iso_pt(i, span, 0, s=s)
        d.line([a, b], fill=col, width=1)
        a = iso_pt(-span, i, 0, s=s)
        b = iso_pt(span, i, 0, s=s)
        d.line([a, b], fill=col, width=1)
    return im


def iso_box(im, th: Theme, px, py, w=1.3, d_=1.3, h=0.55, s=100.0, lift=0.0,
            color=None, alpha=1.0, label=None, sub=None,
            label_font=None, sub_font=None):
    """以螢幕座標 (px,py) 為底面中心畫一個等角方塊（可獨立排版，不綁網格）。"""
    col = color or th.acc[0]
    x0, y0 = -w / 2, -d_ / 2
    z = h * max(0.0, lift)

    def P(x, y, zz):
        return (px + (x - y) * ISO_C * s, py + (x + y) * ISO_S * s - zz * s)

    top = [P(x0, y0, z + h), P(x0 + w, y0, z + h), P(x0 + w, y0 + d_, z + h), P(x0, y0 + d_, z + h)]
    left = [P(x0, y0 + d_, z), P(x0 + w, y0 + d_, z), P(x0 + w, y0 + d_, z + h), P(x0, y0 + d_, z + h)]
    right = [P(x0 + w, y0, z), P(x0 + w, y0 + d_, z), P(x0 + w, y0 + d_, z + h), P(x0 + w, y0, z + h)]
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dl = ImageDraw.Draw(layer)
    A = int(255 * alpha)
    dl.polygon(right, fill=mix(th.bg, col, 0.34) + (A,))
    dl.polygon(left, fill=mix(th.bg, col, 0.56) + (A,))
    dl.polygon(top, fill=mix(th.bg, col, 0.80) + (A,))
    for poly in (top, left, right):
        dl.line(poly + [poly[0]], fill=mix(th.bg, col, 1.0) + (A,), width=2)
    im = Image.alpha_composite(im.convert("RGBA"), layer).convert("RGB")
    if label and alpha > 0.55:
        d = ImageDraw.Draw(im)
        top_half = (w / 2 + d_ / 2) * ISO_S * s
        ty = py - (z + h) * s - top_half - 8
        d.text((px, ty), label, font=label_font or font(th.f_body, 30),
               fill=mix(th.bg, th.fg, alpha), anchor="mb")
        if sub:
            by = py + (w + d_) / 2 * ISO_S * s + 14
            d.text((px, by), sub, font=sub_font or font(th.f_mono, 22),
                   fill=mix(th.bg, th.dim, alpha), anchor="mt")
    return im


def beat1_iso(im, p, th: Theme, fx):
    im = bg_theme(th, grid=False)
    im = iso_grid(im, th, span=6, s=96)
    lift = ease(p / 0.55)
    im = iso_box(im, th, W / 2, 610, w=3.2, d_=3.2, h=0.6, s=96, lift=lift,
                 color=th.acc[0], alpha=1.0)
    d = ImageDraw.Draw(im)
    a = ease((p - .2) / .4)
    d.text((150, 170), fx["kicker"], font=font(th.f_mono, 28),
           fill=mix(th.bg, th.acc[1], a), anchor="la")
    d.text((146, 216), fx["title"],
           font=fit_font(th.f_display, fx["title"], 96, W - 320),
           fill=mix(th.bg, th.fg, a), anchor="la")
    d.text((150, 330), fx["subtitle"], font=font(th.f_body, 38),
           fill=mix(th.bg, th.dim, a), anchor="la")
    return im


def beat2_iso(im, p, th: Theme, fx):
    im = bg_theme(th, grid=False)
    im = iso_grid(im, th, span=6, s=96)
    blocks = fx["flow"][:4]
    n = len(blocks)
    step = 400
    x0 = W / 2 - (n - 1) * step / 2
    py = 600.0
    s, w, h = 100.0, 1.3, 0.55
    half = (w + w) / 2 * ISO_C * s
    d = ImageDraw.Draw(im)
    d.text((150, 168), fx["kicker"], font=font(th.f_mono, 24),
           fill=mix(th.bg, th.dim, 0.9), anchor="la")
    for i, b in enumerate(blocks):
        st = ease(clamp01((p - i * 0.13) / 0.32))
        px = x0 + i * step
        # connector first (behind the block tops)
        if i < n - 1:
            cs = clamp01((p - (i + 1) * 0.13) / 0.2)
            if cs > 0:
                ax0, ax1 = px + half + 12, px + step - half - 12
                ex = ax0 + (ax1 - ax0) * cs
                ay = py - h * s * 0.55
                d.line([(ax0, ay), (ex, ay)], fill=mix(th.bg, th.acc[1], cs), width=3)
                if cs > 0.92:
                    d.polygon([(ax1 + 12, ay), (ax1 - 4, ay - 9), (ax1 - 4, ay + 9)],
                              fill=th.acc[1])
        im = iso_box(im, th, px, py, w=w, d_=w, h=h, s=s, lift=st,
                     color=th.acc[i % 2], alpha=st,
                     label=b["label"], sub=b.get("sub", ""))
        d = ImageDraw.Draw(im)
    return im


def beat3_iso(im, p, th: Theme, fx):
    im = bg_theme(th, grid=False)
    im = iso_grid(im, th, span=6, s=96)
    ms = fx["metrics"][:3]
    n = len(ms)
    step = 430
    x0 = W / 2 - (n - 1) * step / 2
    py = 620.0
    s, w, h = 104.0, 1.3, 0.55
    top_half = (w / 2 + w / 2) * ISO_S * s
    d0 = ImageDraw.Draw(im)
    d0.text((150, 168), fx["kicker"], font=font(th.f_mono, 24),
            fill=mix(th.bg, th.dim, 0.9), anchor="la")
    for i, m in enumerate(ms):
        st = ease(clamp01((p - i * 0.13) / 0.32))
        px = x0 + i * step
        im = iso_box(im, th, px, py, w=w, d_=w, h=h, s=s, lift=st,
                     color=th.acc[i % 2], alpha=st)
        d = ImageDraw.Draw(im)
        d.text((px, py - (h * st + h) * s - top_half - 10), m["value"] + " " + m["unit"],
               font=font(th.f_display, 46), fill=mix(th.bg, th.fg, st), anchor="mb")
        d.text((px, py + top_half + 18), m["label"],
               font=font(th.f_mono, 24), fill=mix(th.bg, th.dim, st), anchor="mt")
    d = ImageDraw.Draw(im)
    d.text((150, 850), fx["close"], font=font(th.f_body, 40),
           fill=mix(th.bg, th.acc[1], ease((p - .4) / .3)), anchor="la")
    return im


ENGINES = {
    "hud": (beat1_hud, beat2_hud, beat3_hud, "drone"),
    "keynote": (beat1_keynote, beat2_keynote, beat3_keynote, "warm"),
    "cyber": (beat1_cyber, beat2_cyber, beat3_cyber, "pulse"),
    "iso": (beat1_iso, beat2_iso, beat3_iso, "drone"),
}


def pick_engine(spec) -> str:
    if spec.get("engine"):
        return spec["engine"]
    tr = spec["chosen"]["traits"]
    if tr["brightness"] >= 0.6:
        return "keynote"
    if tr["trust"] <= 0.6 and tr["energy"] >= 0.7:
        return "cyber"
    r = spec["chosen"]["renderer"]
    if r in ("s_iso", "s_dashboard"):
        return "iso"
    return "hud"


# ------------------------------------------------------------------ captions
def cap_chunks(words, max_chars=62, max_words=8):
    out, cur, nw = [], [], 0
    for w in words:
        t = (cur + [w])
        if len(" ".join(x["w"] for x in t)) > max_chars or len(t) > max_words:
            out.append(cur)
            cur = [w]
        else:
            cur = t
    if cur:
        out.append(cur)
    return out


def caption_at(meta, tl, t):
    for m in meta:
        s, d = m["vo_at"], m["vo_dur"]
        if s - 0.05 <= t <= s + d + 0.35:
            rel = t - s
            chunks = m["_chunks"]
            for ch in chunks:
                t0 = ch[0]["t"] - 0.12
                t1 = ch[-1]["t"] + ch[-1]["d"] + 0.30
                if t0 <= rel <= t1:
                    return " ".join(x["w"] for x in ch)
    return ""


# ------------------------------------------------------------------ build
def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--facts", required=True)
    ap.add_argument("--out-dir", default="renders")
    ap.add_argument("--engine", default="")
    ap.add_argument("--name", default="")
    ap.add_argument("--crf", default="18")
    a = ap.parse_args(argv)

    spec = json.loads(Path(a.spec).read_text(encoding="utf-8"))
    fx = json.loads(Path(a.facts).read_text(encoding="utf-8"))
    engine = a.engine or pick_engine(spec)
    th = Theme(spec, engine)
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)

    voice = spec["chosen"]["narration"]["voice"]
    beats = [
        dict(id="b1", vo=fx["vo"]["beat1"]),
        dict(id="b2", vo=fx["vo"]["beat2"]),
        dict(id="b3", vo=fx["vo"]["beat3"]),
    ]
    meta = tts_beats(beats, voice, out)
    t = 0.0
    for m in meta:
        m["start"] = t
        m["vo_at"] = t + LEAD
        m["dur"] = LEAD + m["vo_dur"] + TAIL
        t += m["dur"]
        m["_chunks"] = cap_chunks(m["words"])
    total = t + 0.6
    wav = build_audio(meta, total, out, ENGINES[engine][3])

    frames = int(total * FPS)
    name = a.name or f"{spec['chosen']['pack']}_{engine}"
    mp4 = out / f"{name}_1080p.mp4"
    cmd = ["ffmpeg", "-y", "-v", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", str(wav),
           "-c:v", "libx264", "-preset", "medium", "-crf", a.crf, "-pix_fmt", "yuv420p",
           "-g", "60", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
           "-shortest", "-movflags", "+faststart", str(mp4)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    stems = ENGINES[engine][:3]
    for i in range(frames):
        tsec = i / FPS
        bi = 0
        for k, m in enumerate(meta):
            if tsec >= m["start"]:
                bi = k
        m = meta[bi]
        p = clamp01((tsec - m["start"]) / max(0.001, m["dur"] - 0.25))
        im = stems[bi](None, p, th, fx)
        cap = caption_at(meta, None, tsec)
        if cap:
            im = draw_caption(im, cap, th)
        proc.stdin.write(im.tobytes())
        if i % 120 == 0:
            print(f"  frame {i}/{frames}  {tsec:5.2f}s", flush=True)
    proc.stdin.close()
    proc.wait()
    print(f"[done] {mp4}  {total:.2f}s / {frames} frames")
    return 0


if __name__ == "__main__":
    sys.exit(main())
