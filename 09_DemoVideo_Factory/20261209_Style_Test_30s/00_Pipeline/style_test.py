# -*- coding: utf-8 -*-
"""
30-second STYLE TEST reel: identical content + identical narration,
three visual systems -> judges pick one.
  S1 0-10s  Dark HUD (baseline, already approved)
  S2 10-20s Apple / Keynote minimal (light)
  S3 20-30s Cyber neon / glitch
"""
import os, json, wave, asyncio, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

import build as B          # reuse palette, fonts, real assets, TTS helper

W, H, FPS = B.W, B.H, B.FPS
OUT = os.path.join(B.BASE, "out_style")
os.makedirs(OUT, exist_ok=True)

SEG = 10.0
TOTAL = SEG * 3
VO_LINE = "VerifiVault WASM. A twenty-six kilobyte privacy vault that runs entirely inside your browser."
VOICE, RATE = "en-US-AndrewNeural", "+2%"


def font(name, size):
    return ImageFont.truetype(os.path.join(B.F, name), size)


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def eio(x):
    x = max(0.0, min(1.0, x))
    return 3 * x ** 2 - 2 * x ** 3


def mix(c1, c2, a):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * a) for i in range(3))


def alpha_fade(im, k):
    if k >= 1:
        return im
    return Image.blend(Image.new("RGB", im.size, (0, 0, 0)), im, max(0.0, k))


SHOT = B.shots()["allow"]
SHOT_PII = B.shots()["pii"]

# ======================================================================= 1 HUD
def bg_hud():
    im = Image.new("RGB", (W, H), B.BG)
    d = ImageDraw.Draw(im)
    for x in range(0, W, 60):
        d.line([(x, 0), (x, H)], fill=B.GRID, width=1)
    for y in range(0, H, 60):
        d.line([(0, y), (W, y)], fill=B.GRID, width=1)
    v = Image.new("L", (W, H), 0)
    ImageDraw.Draw(v).ellipse([-W * .25, -H * .35, W * 1.25, H * 1.35], fill=255)
    v = v.filter(ImageFilter.GaussianBlur(220))
    return Image.composite(im, Image.new("RGB", (W, H), (0, 0, 0)), v)


BG_HUD = bg_hud()


def s1_hud(t):
    im = BG_HUD.copy()
    d = ImageDraw.Draw(im)
    beats = [(0.0, 3.4), (3.4, 6.8), (6.8, 10.0)]

    # beat A
    if t < 3.4:
        a = ease(t / .6)
        d.text((W // 2, 400), "VerifiVault WASM", font=font("bahnschrift.ttf", 132),
               fill=mix(B.BG, B.TEXT, a), anchor="mm")
        d.rectangle([W // 2 - 430, 492, W // 2 + 430, 496], fill=mix(B.BG, B.CYAN, a))
        d.text((W // 2, 546), "client-side privacy vault & policy guard for AI agents",
               font=font("segoeui.ttf", 34), fill=mix(B.BG, B.MUTED, ease((t - .3) / .6)), anchor="mm")
        d.text((60, 60), "STYLE 01  /  DARK HUD", font=font("consola.ttf", 22), fill=(70, 90, 130))

    # beat B
    elif t < 6.8:
        lt = t - 3.4
        a = ease(lt / .5)
        d.text((60, 60), "STYLE 01  /  DARK HUD", font=font("consola.ttf", 22), fill=(70, 90, 130))
        d.text((W // 2, 360), "26,228 B", font=font("bahnschrift.ttf", 180), fill=mix(B.BG, B.CYAN, a), anchor="mm")
        d.text((W // 2, 520), "single WebAssembly binary  ·  zero dependencies",
               font=font("segoeui.ttf", 36), fill=mix(B.BG, B.MUTED, ease((lt - .2) / .5)), anchor="mm")
        w = int(760 * ease((lt - .3) / .6))
        if w > 2:
            d.rectangle([W // 2 - w // 2, 590, W // 2 + w // 2, 594], fill=B.BLUE)

    # beat C
    else:
        lt = t - 6.8
        a = ease(lt / .5)
        d.text((60, 60), "STYLE 01  /  DARK HUD", font=font("consola.ttf", 22), fill=(70, 90, 130))
        sw, sh = SHOT.size
        k = .78
        s2 = SHOT.resize((int(sw * k), int(sh * k)), Image.LANCZOS)
        x0, y0 = W - s2.width - 130, 190
        d.rounded_rectangle([x0 - 14, y0 - 14, x0 + s2.width + 14, y0 + s2.height + 14],
                            radius=16, fill=(11, 16, 30), outline=(28, 42, 74), width=2)
        im.paste(s2, (x0, y0))
        d.text((110, 300), "LOCAL DECISION", font=font("bahnschrift.ttf", 30), fill=B.MUTED)
        d.text((104, 340), "ALLOW", font=font("bahnschrift.ttf", 130), fill=mix(B.BG, B.GREEN, a))
        d.text((110, 510), "receipt 0x6539ed2c719ef646", font=font("consola.ttf", 26), fill=B.TEXT)
        d.text((110, 556), "zdr_residual_mb  0.00", font=font("consola.ttf", 26), fill=B.TEXT)
    return im


# =================================================================== 2 KEYNOTE
WHITE = (246, 246, 248)
INK = (17, 17, 19)
GREY = (110, 112, 118)

BG_KEY = Image.new("RGB", (W, H), WHITE)
_v = Image.new("L", (W, H), 0)
_d = ImageDraw.Draw(_v)
for y in range(H):
    _d.line([(0, y), (W, y)], fill=int(255 - 26 * (y / H)))
BG_KEY = Image.composite(BG_KEY, Image.new("RGB", (W, H), (238, 239, 242)), _v.point(lambda p: 255))


def soft_shadow(im, box, radius=40, spread=26, alpha=52):
    x0, y0, x1, y1 = box
    sh = Image.new("L", im.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle([x0 + spread, y0 + spread, x1 + spread, y1 + spread],
                                         radius=radius, fill=alpha)
    sh = sh.filter(ImageFilter.GaussianBlur(spread * 1.6))
    dark = Image.new("RGB", im.size, (0, 0, 0))
    return Image.composite(dark, im, sh)


def s2_keynote(t):
    im = BG_KEY.copy()
    d = ImageDraw.Draw(im)
    d.text((70, 56), "STYLE 02  /  KEYNOTE MINIMAL", font=font("consola.ttf", 20), fill=(178, 180, 186))

    if t < 3.4:
        a = ease(t / .7)
        y = 400 + int(26 * (1 - a))
        d.text((W // 2, y), "VerifiVault WASM", font=font("segoeuil.ttf", 150),
               fill=mix(WHITE, INK, a), anchor="mm")
        a2 = ease((t - .45) / .7)
        d.text((W // 2, 540), "Privacy, decided on your device.", font=font("segoeuil.ttf", 48),
               fill=mix(WHITE, GREY, a2), anchor="mm")
        w = int(180 * eio((t - .9) / .7))
        if w > 2:
            d.rectangle([W // 2 - w // 2, 610, W // 2 + w // 2, 613], fill=INK)

    elif t < 6.8:
        lt = t - 3.4
        a = ease(lt / .45)
        d.text((W // 2, 370), "26,228", font=font("segoeuil.ttf", 300), fill=mix(WHITE, INK, a), anchor="mm")
        a2 = ease((lt - .15) / .45)
        d.text((W // 2, 520), "bytes.", font=font("segoeuil.ttf", 70), fill=mix(WHITE, INK, a2), anchor="mm")
        a3 = ease((lt - .35) / .5)
        d.text((W // 2, 640), "One file. No dependencies. Runs in the browser tab.",
               font=font("segoeuil.ttf", 40), fill=mix(WHITE, GREY, a3), anchor="mm")
        w = int(560 * eio((lt - .5) / .7))
        if w > 2:
            d.rectangle([W // 2 - w // 2, 700, W // 2 + w // 2, 702], fill=(210, 211, 216))

    else:
        lt = t - 6.8
        a = ease(lt / .5)
        sw, sh = SHOT.size
        k = .74 * (0.97 + 0.03 * a)
        s2 = SHOT.resize((int(sw * k), int(sh * k)), Image.LANCZOS)
        x0 = W // 2 - s2.width // 2 + 120
        y0 = 250
        box = (x0, y0, x0 + s2.width, y0 + s2.height)
        im = soft_shadow(im, box)
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([box[0] - 10, box[1] - 10, box[2] + 10, box[3] + 10], radius=18,
                            fill=(255, 255, 255), outline=(214, 215, 220), width=2)
        im.paste(s2, (x0, y0))
        d = ImageDraw.Draw(im)
        d.text((120, 330), "ALLOW", font=font("segoeuil.ttf", 96), fill=mix(WHITE, INK, a))
        d.text((124, 450), "verdict in 4.6 ms", font=font("segoeuil.ttf", 34), fill=GREY)
        d.text((124, 520), "no passport ever left the device", font=font("segoeuil.ttf", 28), fill=GREY)
    return im


# ===================================================================== 3 CYBER
CBG = (5, 4, 10)
CY_BG = Image.new("RGB", (W, H), CBG)
_d = ImageDraw.Draw(CY_BG)
for i in range(14):
    y = 700 + i * 26
    _d.line([(0, y), (W, y)], fill=(26, 8, 34), width=2)
for x in range(-1200, W + 1200, 108):
    _d.line([(x, 700), (W // 2 + (x - W // 2) * 2.6, H)], fill=(22, 6, 30), width=1)

MAG = (255, 46, 154)
CY = (0, 240, 255)


def scanlines(im, y_off=0, alpha=34):
    ov = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(ov)
    for y in range(-2, H, 4):
        d.line([(0, y + y_off), (W, y + y_off)], fill=(0, 0, 0), width=2)
    return Image.blend(im, ImageChops.multiply(im, Image.new("RGB", (W, H), (255, 255, 255))), 0)


def glow_text(im, xy, txt, fnt, color, anchor="mm", radius=16, strength=0.9):
    layer = Image.new("RGB", im.size, (0, 0, 0))
    ImageDraw.Draw(layer).text(xy, txt, font=fnt, fill=color, anchor=anchor)
    blur = layer.filter(ImageFilter.GaussianBlur(radius))
    out = ImageChops.add(im, Image.blend(Image.new("RGB", im.size, (0, 0, 0)), blur, strength))
    ImageDraw.Draw(out).text(xy, txt, font=fnt, fill=color, anchor=anchor)
    return out


def chromatic(im, xy, txt, fnt, anchor="mm"):
    a = Image.new("RGB", im.size, (0, 0, 0))
    ImageDraw.Draw(a).text((xy[0] - 4, xy[1]), txt, font=fnt, fill=MAG, anchor=anchor)
    b = Image.new("RGB", im.size, (0, 0, 0))
    ImageDraw.Draw(b).text((xy[0] + 4, xy[1]), txt, font=fnt, fill=CY, anchor=anchor)
    out = ImageChops.add(ImageChops.add(im, a), b)
    ImageDraw.Draw(out).text(xy, txt, font=fnt, fill=(255, 255, 255), anchor=anchor)
    return out


def s3_cyber(t):
    im = CY_BG.copy()
    d = ImageDraw.Draw(im)
    # scanline sweep
    sy = int((t % 3.2) / 3.2 * H)
    d.rectangle([0, sy, W, sy + 3], fill=(26, 40, 44))
    d.text((70, 56), "STYLE 03  /  CYBER NEON", font=font("consola.ttf", 20), fill=(120, 70, 130))

    glitch = 0
    if t < 3.4:
        a = ease(t / .5)
        jitter = 0 if int(t * 10) % 7 else 6
        im = chromatic(im, (W // 2 + jitter, 400), "VerifiVault", font("bahnschrift.ttf", 140), "mm")
        im = chromatic(im, (W // 2, 520), "WASM", font("bahnschrift.ttf", 140), "mm")
        d = ImageDraw.Draw(im)
        d.text((W // 2, 630), "> PRIVACY SANDBOX ONLINE", font=font("consola.ttf", 30),
               fill=mix(CBG, CY, a), anchor="mm")

    elif t < 6.8:
        lt = t - 3.4
        a = ease(lt / .45)
        im = glow_text(im, (W // 2, 380), "26 KB", font("bahnschrift.ttf", 230), MAG, radius=26)
        d = ImageDraw.Draw(im)
        d.text((W // 2, 540), "0x6539ED2C719EF646", font=font("consola.ttf", 46), fill=mix(CBG, CY, a), anchor="mm")
        d.text((W // 2, 610), "26,228 BYTES // 0 DEPENDENCIES // 0.00 MB RESIDUAL",
               font=font("consola.ttf", 24), fill=(150, 90, 160), anchor="mm")
        # glitch bars
        if int(t * 12) % 9 == 0:
            yy = 300 + (int(t * 97) % 400)
            strip = im.crop((0, yy, W, yy + 10)).point(lambda p: min(255, int(p * 1.4)))
            im.paste(strip, (12, yy))

    else:
        lt = t - 6.8
        a = ease(lt / .5)
        sw, sh = SHOT_PII.size
        k = .74
        s2 = SHOT_PII.resize((int(sw * k), int(sh * k)), Image.LANCZOS)
        x0, y0 = W - s2.width - 120, 210
        im.paste(s2, (x0, y0))
        # translucent scan band sliding over the panel (real DENY capture underneath)
        bx0, by0 = x0 - 16, y0 - 16
        bx1, by1 = x0 + s2.width + 16, y0 + s2.height + 16
        bh = 44
        step = max(0, min(bx1 - bx0, bx1 - bx0))
        sweep = by0 + int(((lt % 2.2) / 2.2) * (by1 - by0 - bh))
        band = Image.new("RGBA", (bx1 - bx0, bh), (0, 240, 255, 52))
        im.paste(band, (bx0, sweep), band)
        d = ImageDraw.Draw(im)
        d.rectangle([bx0, by0, bx1, by1], outline=MAG, width=3)

        im = glow_text(im, (140, 350), "DENY", font("bahnschrift.ttf", 150), MAG, radius=24, anchor="la")
        d = ImageDraw.Draw(im)
        d.text((146, 480), "PII_EXFIL", font=font("bahnschrift.ttf", 60), fill=CY)
        d.text((146, 560), "decision_code -1", font=font("consola.ttf", 30), fill=(210, 210, 230))
        d.text((146, 606), "3-PASS WIPE 0.00 MB", font=font("consola.ttf", 30), fill=MAG)

    # scanlines
    sl = Image.new("RGB", (W, H), (255, 255, 255))
    ds = ImageDraw.Draw(sl)
    for y in range(0, H, 4):
        ds.line([(0, y), (W, y)], fill=(196, 196, 196), width=2)
    im = ImageChops.multiply(im, sl)
    return im


RENDER = [s1_hud, s2_keynote, s3_cyber]
NAMES = ["01_Dark_HUD", "02_Keynote_Minimal", "03_Cyber_Neon"]


# ======================================================================== audio
def tts_one():
    mp3 = os.path.join(OUT, "vo.mp3")
    words = []

    async def go():
        import edge_tts
        c = edge_tts.Communicate(VO_LINE, VOICE, rate=RATE, boundary="WordBoundary")
        with open(mp3, "wb") as f:
            async for ch in c.stream():
                if ch["type"] == "audio":
                    f.write(ch["data"])
                elif ch["type"] == "WordBoundary":
                    words.append(dict(t=ch["offset"] / 1e7, d=ch["duration"] / 1e7, w=ch["text"]))

    asyncio.run(go())
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                "-of", "csv=p=0", mp3], capture_output=True, text=True).stdout.strip())
    return mp3, dur, words


def bed(kind, n, sr, rng):
    t = np.arange(n) / sr
    if kind == "hud":
        x = .5 * np.sin(2 * np.pi * 55 * t) + .3 * np.sin(2 * np.pi * 82.4 * t + .7)
    elif kind == "keynote":
        x = .34 * np.sin(2 * np.pi * 220 * t) + .22 * np.sin(2 * np.pi * 277.2 * t + 1.1)
        x *= .8 + .2 * np.sin(2 * np.pi * .18 * t)
    else:
        gate = (np.sin(2 * np.pi * 2.2 * t) > .2).astype(float)
        x = .42 * np.sin(2 * np.pi * 110 * t) * gate
        x += .2 * np.sin(2 * np.pi * 164.8 * t) * gate
    return x


def audio(vo_mp3, vo_dur):
    SR = 44100
    n = int(TOTAL * SR)
    rng = np.random.default_rng(3)
    mix = np.zeros(n)

    for i, kind in enumerate(["hud", "keynote", "cyber"]):
        c0, c1 = int(i * SEG * SR), int((i + 1) * SEG * SR)
        seg = bed(kind, c1 - c0, SR, rng) * .18
        mix[c0:c1] += seg
        # whoosh at segment head
        L = int(.7 * SR)
        nz = rng.normal(0, 1, L)
        nz = np.cumsum(nz); nz -= np.convolve(nz, np.ones(121) / 121, mode="same")
        nz /= (np.max(np.abs(nz)) + 1e-9)
        mix[c0:c0 + L] += .12 * nz * np.sin(np.linspace(0, np.pi, L)) ** 2

    pcm = B.decode(vo_mp3, SR)
    for i in range(3):
        c = int((i * SEG + .55) * SR)
        e = min(n, c + len(pcm))
        mix[c:e] += pcm[:e - c]

    fin = int(1.2 * SR); mix[:fin] *= np.linspace(0, 1, fin)
    fout = int(1.5 * SR); mix[-fout:] *= np.linspace(1, 0, fout)
    mix = mix / (np.max(np.abs(mix)) + 1e-9) * .84
    p = os.path.join(OUT, "mix.wav")
    st = np.repeat((np.clip(mix, -1, 1) * 32767).astype("<i2")[:, None], 2, axis=1)
    with wave.open(p, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(st.tobytes())
    print("[audio]", vo_dur, p)
    return p


def main():
    vo_mp3, vo_dur, words = tts_one()
    print("[tts] %.2fs words=%d" % (vo_dur, len(words)))
    wav = audio(vo_mp3, vo_dur)
    nframes = int(TOTAL * FPS)
    dest = os.path.join(OUT, "style_test_30s_1080p.mp4")
    cmd = ["ffmpeg", "-y", "-v", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
           "-profile:v", "high", "-level", "4.1", "-g", "60",
           "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
           "-shortest", "-movflags", "+faststart", dest]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n in range(nframes):
        t = n / FPS
        si = min(2, int(t // SEG))
        lt = t - si * SEG
        im = RENDER[si](lt)
        # segment crossfade
        if lt < .35:
            im = alpha_fade(im, ease(lt / .35))
        elif lt > SEG - .35:
            im = alpha_fade(im, ease((SEG - lt) / .35))
        proc.stdin.write(im.tobytes())
        if n % 150 == 0:
            print("[frame] %d/%d %.1fs seg=%d" % (n, nframes, t, si))
    proc.stdin.close(); proc.wait()
    print("[done]", dest, proc.returncode)


if __name__ == "__main__":
    main()
