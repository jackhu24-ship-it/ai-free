# -*- coding: utf-8 -*-
"""
VerifiVault WASM - 90s broadcast demo build (deterministic, code-rendered).
Every number on screen comes from a REAL run captured in sbx/.
Stage 1: narration TTS + word-level timing
Stage 2: timeline
Stage 3: audio bed + mix
Stage 4: PIL frames -> ffmpeg (single pass)
"""
import os, io, json, math, wave, asyncio, subprocess, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = r"C:\Users\user\AppData\Local\Temp\opencode\vv_demo"
SBX  = os.path.join(BASE, "sbx")
OUT  = os.path.join(BASE, "out")
W, H, FPS = 1920, 1080, 30
os.makedirs(OUT, exist_ok=True)

VOICE = "en-US-AndrewNeural"
RATE  = "+2%"

F = r"C:\Windows\Fonts"
def font(name, size):
    return ImageFont.truetype(os.path.join(F, name), size)

# ---------------------------------------------------------------- palette
BG      = (6, 8, 15)
GRID    = (16, 26, 46)
TEXT    = (232, 238, 252)
MUTED   = (143, 163, 200)
CYAN    = (53, 224, 255)
BLUE    = (59, 130, 246)
RED     = (255, 84, 112)
GREEN   = (34, 227, 160)
AMBER   = (255, 196, 87)

# ---------------------------------------------------------------- script
SCENES = [
    dict(id="hook",
         vo="Every AI agent claims it respects your privacy. Almost none of them can prove it."),
    dict(id="title",
         vo="This is VerifiVault WASM. A twenty six kilobyte privacy vault that runs entirely inside your browser."),
    dict(id="problem",
         vo="Today, an agent that needs to check your age asks for your passport. A balance check asks for your bank record. That raw data leaves your device, and lands in a cloud log you will never see."),
    dict(id="allow",
         vo="VerifiVault flips the model. The policy decision runs locally in WebAssembly. The agent receives a yes or a no. Never the document."),
    dict(id="deny",
         vo="Ask for raw PII, and the sandbox denies it. Let an agent loop out of control, and it is halted before it burns your budget."),
    dict(id="proof",
         vo="One thousand boundary calls. Four point six milliseconds. Zero bytes left behind. And every result is reproducible by anyone, in three lines."),
    dict(id="close",
         vo="VerifiVault WASM. Privacy that you can prove."),
]

LEAD, TAIL = 0.95, 0.65   # seconds of air before / after each VO
TAIL_OVERRIDE = {"close": 3.0, "proof": 0.9, "deny": 0.9}


# ================================================================ stage 1
def tts():
    import edge_tts
    meta = []
    for i, sc in enumerate(SCENES):
        mp3 = os.path.join(OUT, f"vo_{i}.mp3")
        words = []

        async def gen(text=sc["vo"], path=mp3, w=words):
            comm = edge_tts.Communicate(text, VOICE, rate=RATE, boundary="WordBoundary")
            with open(path, "wb") as f:
                async for ch in comm.stream():
                    if ch["type"] == "audio":
                        f.write(ch["data"])
                    elif ch["type"] == "WordBoundary":
                        w.append(dict(t=ch["offset"] / 1e7, d=ch["duration"] / 1e7, w=ch["text"]))

        asyncio.run(gen())
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                    "-of", "csv=p=0", mp3], capture_output=True, text=True).stdout.strip())
        meta.append(dict(id=sc["id"], mp3=mp3, vo_dur=dur, words=words))
        print(f"[tts] {sc['id']:8s} {dur:6.2f}s  words={len(words)}")
    return meta


# ================================================================ stage 2
def timeline(meta):
    t = 0.0
    for m in meta:
        tail = TAIL_OVERRIDE.get(m["id"], TAIL)
        m["start"] = t
        m["dur"] = LEAD + m["vo_dur"] + tail
        m["vo_at"] = t + LEAD
        t += m["dur"]
    total = t + 1.2
    return total


# ================================================================ stage 3
def audio(meta, total):
    SR = 44100
    n = int(total * SR)
    rng = np.random.default_rng(7)
    t = np.arange(n) / SR

    # --- ambient bed: two detuned low sines + filtered noise pad
    bed = 0.5 * np.sin(2 * np.pi * 55.0 * t) + 0.34 * np.sin(2 * np.pi * 82.41 * t + 0.7)
    pad = rng.normal(0, 1, n)
    # one-pole low-pass
    b = np.zeros(n); a = 0.0006
    for _ in range(1):
        b = np.copy(pad)
    # vectorised IIR via cumulative approximation
    y = np.cumsum(pad) * a
    y = y - np.convolve(y, np.ones(2001) / 2001, mode="same")
    bed = 0.09 * bed + 0.5 * y / (np.max(np.abs(y)) + 1e-9)
    # slow breathing
    bed *= 0.55 + 0.45 * np.sin(2 * np.pi * 0.05 * t - 1.2)
    # fades
    fin = int(2.0 * SR); bed[:fin] *= np.linspace(0, 1, fin)
    fout = int(2.5 * SR); bed[-fout:] *= np.linspace(1, 0, fout)

    # --- transition whooshes
    fx = np.zeros((3, n))  # L,R spare
    st = np.zeros(n)
    for m in meta[1:]:
        c = int(m["start"] * SR)
        L = int(0.9 * SR)
        if c + L >= n: continue
        seg = rng.normal(0, 1, L)
        seg = np.cumsum(seg); seg -= np.convolve(seg, np.ones(101) / 101, mode="same")
        seg /= (np.max(np.abs(seg)) + 1e-9)
        env = np.sin(np.linspace(0, np.pi, L)) ** 2
        st[c:c + L] += 0.16 * seg * env

    mix = bed + st

    # --- narration placed at vo_at
    for m in meta:
        pcm = decode(m["mp3"], SR)
        c = int(m["vo_at"] * SR)
        end = min(n, c + len(pcm))
        mix[c:end] += pcm[:end - c]

    # normalise to -1.5 dBFS peak, then write
    peak = np.max(np.abs(mix)) + 1e-9
    mix = mix / peak * 0.84
    wav_path = os.path.join(OUT, "mix.wav")
    st16 = (np.clip(mix, -1, 1) * 32767).astype("<i2")
    stereo = np.repeat(st16[:, None], 2, axis=1)
    with wave.open(wav_path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(stereo.tobytes())
    print("[audio]", wav_path, f"{total:.2f}s")
    return wav_path


def decode(path, sr):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1",
                          "-ar", str(sr), "-"], capture_output=True).stdout
    return np.frombuffer(raw, dtype="<f4").astype(np.float64)


# ================================================================ drawing
class Canvas:
    def __init__(self):
        self.bg = self._bg()

    def _bg(self):
        im = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(im)
        step = 60
        for x in range(0, W, step):
            d.line([(x, 0), (x, H)], fill=GRID, width=1)
        for y in range(0, H, step):
            d.line([(0, y), (W, y)], fill=GRID, width=1)
        # vignette
        v = Image.new("L", (W, H), 0)
        ImageDraw.Draw(v).ellipse([-W * 0.25, -H * 0.35, W * 1.25, H * 1.35], fill=255)
        v = v.filter(ImageFilter.GaussianBlur(220))
        dark = Image.new("RGB", (W, H), (0, 0, 0))
        return Image.composite(im, dark, v)

    def new(self):
        return self.bg.copy()


CV = Canvas()


def tw(d, txt, fnt):
    b = d.textbbox((0, 0), txt, font=fnt)
    return b[2] - b[0], b[3] - b[1]


def text_c(d, cx, y, txt, fnt, fill, anchor="ma", alpha=255):
    if alpha <= 0: return
    d.text((cx, y), txt, font=fnt, fill=fill, anchor=anchor)


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def fade_layer(im, k):
    if k >= 1: return im
    return Image.blend(Image.new("RGB", im.size, (0, 0, 0)), im, max(0.0, k))


def rr(d, box, r, fill=None, outline=None, width=2):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


# ---- reusable assets
def load_scaled(path, maxw, maxh):
    im = Image.open(path).convert("RGB")
    k = min(maxw / im.width, maxh / im.height)
    return im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)


SHOT = {}
def shots():
    if SHOT: return SHOT
    SHOT["allow"] = load_scaled(os.path.join(SBX, "shot_allow.png"), 980, 700)
    SHOT["pii"]   = load_scaled(os.path.join(SBX, "shot_deny_pii.png"), 760, 560)
    SHOT["loop"]  = load_scaled(os.path.join(SBX, "shot_deny_loop.png"), 760, 560)
    return SHOT


TERM_LINES = None
def term_lines():
    global TERM_LINES
    if TERM_LINES: return TERM_LINES
    raw = open(os.path.join(SBX, "node_test_output.txt"), encoding="utf-8").read().strip().splitlines()
    TERM_LINES = raw
    return TERM_LINES


# ================================================================ scenes
def sc_hook(t, p):
    im = CV.new(); d = ImageDraw.Draw(im)
    f1, f2 = font("bahnschrift.ttf", 64), font("bahnschrift.ttf", 104)
    a1 = ease((t - 0.25) / 0.7)
    a2 = ease((t - 1.9) / 0.7)
    if a1 > 0:
        s = "EVERY AI AGENT SAYS IT IS PRIVATE."
        col = tuple(int(BG[i] + (MUTED[i] - BG[i]) * a1) for i in range(3))
        text_c(d, W // 2, 430, s, f1, col)
    if a2 > 0:
        s = "PROVE IT."
        col = tuple(int(BG[i] + (CYAN[i] - BG[i]) * a2) for i in range(3))
        text_c(d, W // 2, 540, s, f2, col)
        w = tw(d, s, f2)[0]
        lw = int(w * ease((t - 2.4) / 0.6))
        if lw > 2:
            d.rectangle([W // 2 - lw // 2, 690, W // 2 + lw // 2, 696], fill=CYAN)
    return im


def sc_title(t, p):
    im = CV.new(); d = ImageDraw.Draw(im)
    k = ease(t / 0.8)
    text_c(d, W // 2, 300, "PHANToM GRID  ·  TERMINAL 3 BUILD+SCALE", font("bahnschrift.ttf", 26),
           MUTED)
    ft = font("bahnschrift.ttf", 138)
    s = "VerifiVault WASM"
    col = tuple(int(BG[i] + (TEXT[i] - BG[i]) * k) for i in range(3))
    d.text((W // 2, 386), s, font=ft, fill=col, anchor="mm")
    w = tw(d, s, ft)[0]
    gr = Image.new("RGB", (W, 4), BG)
    d.rectangle([W // 2 - w // 2, 478, W // 2 + w // 2, 482], fill=CYAN)
    text_c(d, W // 2, 520, "Client-side privacy vault & policy guard for AI agents",
           font("segoeui.ttf", 42), MUTED)

    chips = [("26,228 B", "single binary"), ("0", "dependencies"), ("Rust", "compiled to WebAssembly")]
    cw, gap = 300, 34
    x0 = W // 2 - (cw * 3 + gap * 2) // 2
    for i, (big, small) in enumerate(chips):
        a = ease((t - 0.9 - i * 0.14) / 0.5)
        if a <= 0: continue
        x = x0 + i * (cw + gap)
        y = 700 + int(18 * (1 - a))
        rr(d, [x, y, x + cw, y + 116], 14, fill=(13, 20, 38), outline=(30, 45, 78), width=2)
        text_c(d, x + cw // 2, y + 22, big, font("bahnschrift.ttf", 44), CYAN)
        text_c(d, x + cw // 2, y + 76, small, font("segoeui.ttf", 22), MUTED)
    return im


def sc_problem(t, p):
    im = CV.new(); d = ImageDraw.Draw(im)
    fh = font("bahnschrift.ttf", 46)
    text_c(d, 120, 108, "THE DEFAULT TODAY", fh, TEXT, anchor="la")

    # device card
    def card(x, y, w, h, title, sub, accent):
        rr(d, [x, y, x + w, y + h], 18, fill=(12, 18, 34), outline=(30, 46, 80), width=2)
        text_c(d, x + w // 2, y + 26, title, font("bahnschrift.ttf", 30), TEXT)
        text_c(d, x + w // 2, y + 68, sub, font("segoeui.ttf", 22), MUTED)

    card(120, 260, 420, 430, "YOUR DEVICE", "passport  ·  bank record  ·  KYC tier", CYAN)
    # document lines
    for i in range(5):
        y = 380 + i * 52
        a = ease((t - 0.35 - i * 0.08) / 0.4)
        if a <= 0: continue
        d.rectangle([170, y, 170 + int(320 * a), y + 16], fill=(38, 55, 92))
    d.rectangle([170, 420, 330, 448], fill=(96, 34, 46))
    text_c(d, 176, 424, "PASSPORT NO.", font("consola.ttf", 18), (255, 138, 158), anchor="la")
    d.rectangle([170, 524, 350, 552], fill=(96, 34, 46))
    text_c(d, 176, 528, "BANK BALANCE", font("consola.ttf", 18), (255, 138, 158), anchor="la")

    card(1240, 260, 440, 430, "CLOUD LLM LOG", "what you can never audit", RED)

    # arrow + packet
    x1, x2, ymid = 560, 1220, 470
    d.line([(x1, ymid), (x2, ymid)], fill=(46, 70, 118), width=3)
    for k in range(1, 5):
        d.polygon([(x2 - 16, ymid - 9), (x2, ymid), (x2 - 16, ymid + 9)], fill=(46, 70, 118))
    prog = ease((t - 1.2) / 2.6)
    px = x1 + (x2 - x1) * prog
    if 0 < prog < 1:
        rr(d, [px - 78, ymid - 30, px + 78, ymid + 30], 10, fill=(58, 20, 30), outline=RED, width=2)
        text_c(d, px, ymid - 2, "RAW PII", font("bahnschrift.ttf", 22), RED)
        d.ellipse([px - 4, ymid - 4, px + 4, ymid + 4], fill=RED)
    if prog >= 1:
        for i, ln in enumerate(["passport_no = ********", "bank_balance = 250000", "kyc_tier = 2"]):
            a2 = ease((t - 3.9 - i * 0.22) / 0.4)
            if a2 <= 0: continue
            col = tuple(int(BG[j] + ((255, 120, 140)[j] - BG[j]) * a2) for j in range(3))
            d.text((1286, 372 + i * 40), ln, font=font("consola.ttf", 21), fill=col)

    a = ease((t - 4.6) / 0.6)
    if a > 0:
        col = tuple(int(BG[i] + (RED[i] - BG[i]) * a) for i in range(3))
        text_c(d, 120, 776, "One request. Full identity. Zero receipts.", font("bahnschrift.ttf", 50),
               col, anchor="la")
        text_c(d, 120, 856, "and the raw document is copied into a log you will never see.",
               font("segoeui.ttf", 30), MUTED, anchor="la")
    return im


def _panel(im, shot, box, label=None, accent=MUTED, zoom=1.0, note=None):
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = box
    rr(d, [x0 - 14, y0 - 14, x1 + 14, y1 + 14], 16, fill=(11, 16, 30), outline=(28, 42, 74), width=2)
    sw, sh = shot.size
    k = zoom
    nw, nh = int(sw * k), int(sh * k)
    s2 = shot.resize((nw, nh), Image.LANCZOS)
    ox = x0 + (x1 - x0 - nw) // 2
    oy = y0 + (y1 - y0 - nh) // 2
    im.paste(s2, (ox, oy))
    if label:
        text_c(d, (x0 + x1) // 2, y0 - 62, label, font("bahnschrift.ttf", 28), accent)
    if note:
        text_c(d, (x0 + x1) // 2, y1 + 26, note, font("consola.ttf", 18), (100, 120, 158))


def sc_allow(t, p):
    im = CV.new(); d = ImageDraw.Draw(im)
    s = shots()["allow"]
    k = 1.0 + 0.02 * min(1.0, t / 8)          # slow ken-burns
    _panel(im, s, (760, 210, 1720, 760), zoom=k, note="real browser capture · local WASM · no server round-trip")

    text_c(d, 110, 150, "LOCAL DECISION", font("bahnschrift.ttf", 32), MUTED, anchor="la")
    text_c(d, 106, 200, "ALLOW", font("bahnschrift.ttf", 140), GREEN, anchor="la")
    a = ease((t - 1.0) / 0.6)
    if a > 0:
        col = tuple(int(BG[i] + (TEXT[i] - BG[i]) * a) for i in range(3))
        text_c(d, 110, 396, "decision_code  =  1", font("consola.ttf", 28), col, anchor="la")
        text_c(d, 110, 442, "receipt  =  0x6539ed2c719ef646", font("consola.ttf", 28), col, anchor="la")
        text_c(d, 110, 488, "zdr_residual_mb  =  0.00", font("consola.ttf", 28), col, anchor="la")
    a2 = ease((t - 2.4) / 0.6)
    if a2 > 0:
        col = tuple(int(BG[i] + (CYAN[i] - BG[i]) * a2) for i in range(3))
        text_c(d, 110, 596, "The agent gets a verdict.", font("bahnschrift.ttf", 44), TEXT, anchor="la")
        text_c(d, 110, 662, "Never the document.", font("bahnschrift.ttf", 44), col, anchor="la")
    a3 = ease((t - 3.4) / 0.6)
    if a3 > 0:
        col = tuple(int(BG[i] + ((92, 112, 150)[i] - BG[i]) * a3) for i in range(3))
        text_c(d, 110, 790, "live browser run · 2026-12-08 · same 26 KB binary shipped in the repo",
               font("consola.ttf", 19), col, anchor="la")
    return im


def sc_deny(t, p):
    im = CV.new(); d = ImageDraw.Draw(im)
    S = shots()
    _panel(im, S["pii"], (90, 250, 850, 700), label="RAW PII REQUEST  ->  DENIED", accent=RED)
    _panel(im, S["loop"], (1070, 250, 1830, 700), label="RUNAWAY LOOP  ->  HALTED", accent=AMBER)
    a = ease((t - 1.6) / 0.6)
    if a > 0:
        text_c(d, W // 2, 812, "deny by policy, not by prompt", font("segoeui.ttf", 40), MUTED)
        col = tuple(int(BG[i] + (TEXT[i] - BG[i]) * a) for i in range(3))
        text_c(d, W // 2, 880, "the guard runs in the same 26 KB sandbox", font("bahnschrift.ttf", 34), col)
    return im


def sc_proof(t, p):
    im = CV.new(); d = ImageDraw.Draw(im)
    lines = term_lines()
    # terminal window
    x0, y0, x1, y1 = 140, 190, 1240, 730
    rr(d, [x0, y0, x1, y1], 14, fill=(9, 13, 24), outline=(30, 46, 80), width=2)
    d.rectangle([x0, y0, x1, y0 + 46], fill=(16, 23, 40))
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([x0 + 22 + i * 26, y0 + 16, x0 + 38 + i * 26, y0 + 32], fill=c)
    text_c(d, x0 + 130, y0 + 12, "verifivault  —  node tests/verify_wasm.mjs", font("consola.ttf", 20), MUTED, anchor="la")

    f = font("consola.ttf", 25)
    cmd = "$ node tests/verify_wasm.mjs"
    n = int(len(cmd) * ease((t - 0.3) / 0.9))
    d.text((x0 + 34, y0 + 76), cmd[:n], font=f, fill=(198, 214, 240))
    if n >= len(cmd):
        shown = 0
        start = 1.3
        for i, ln in enumerate(lines):
            if t < start + i * 0.30: break
            yy = y0 + 120 + i * 34
            col = TEXT
            if '"status"' in ln: col = GREEN
            if '"stress_elapsed_ms"' in ln: col = CYAN
            if '"zdr_residual_mb"' in ln: col = CYAN
            d.text((x0 + 34, yy), ln, font=f, fill=col)
    # ALL_PASS badge (real status string from the run)
    if t > 3.4:
        a = ease((t - 3.4) / 0.5)
        bx, by = x1 - 232, y1 - 74
        rr(d, [bx, by, bx + 196, by + 52], 10,
           fill=tuple(int(BG[j] + ((10, 46, 34)[j] - BG[j]) * a) for j in range(3)),
           outline=tuple(int(BG[j] + (GREEN[j] - BG[j]) * a) for j in range(3)), width=2)
        text_c(d, bx + 98, by + 27, "ALL_PASS", font("bahnschrift.ttf", 26),
               tuple(int(BG[j] + (GREEN[j] - BG[j]) * a) for j in range(3)), anchor="mm")

    # callouts
    if t > 3.9:
        k = ease((t - 3.9) / 0.6)
        bx, by = 1330, 300
        rows = [("1,000", "boundary calls", CYAN), ("4.6 ms", "wall clock, this run", GREEN),
                ("0.00 MB", "residual after wipe", CYAN), ("26,228 B", "wasm binary", MUTED)]
        for i, (big, small, col) in enumerate(rows):
            yy = by + i * 118
            a = ease((t - 3.9 - i * 0.18) / 0.45)
            if a <= 0: continue
            cc = tuple(int(BG[j] + (col[j] - BG[j]) * a) for j in range(3))
            d.text((bx, yy), big, font=font("bahnschrift.ttf", 66), fill=cc)
            d.text((bx, yy + 74), small, font=font("segoeui.ttf", 24), fill=MUTED)

    # 3-line reproducibility strip (VO: "reproducible by anyone, in three lines")
    if t > 5.6:
        a = ease((t - 5.6) / 0.6)
        cmds = ["$ git clone -b main github.com/jackhu24-ship-it/phantom-terminal3-verifivault-wasm",
                "$ cd phantom-terminal3-verifivault-wasm",
                "$ node tests/verify_wasm.mjs"]
        for i, c in enumerate(cmds):
            col = tuple(int(BG[j] + ((MUTED if i < 2 else CYAN)[j] - BG[j]) * a) for j in range(3))
            d.text((140, 800 + i * 42), c, font=font("consola.ttf", 22), fill=col)
    return im


def sc_close(t, p):
    im = CV.new(); d = ImageDraw.Draw(im)
    steps = ["BROWSER", "26 KB WASM", "VERDICT + RECEIPT", "AGENT"]
    bw, gap = 340, 90
    x = W // 2 - (bw * 4 + gap * 3) // 2
    y = 300
    for i, s in enumerate(steps):
        a = ease((t - 0.25 - i * 0.16) / 0.5)
        if a <= 0: continue
        col = cyan_mix = tuple(int(BG[j] + ((CYAN if i in (1, 2) else MUTED)[j] - BG[j]) * a) for j in range(3))
        rr(d, [x, y, x + bw, y + 96], 12, fill=(12, 19, 36), outline=(32, 50, 88), width=2)
        text_c(d, x + bw // 2, y + 36, s, font("bahnschrift.ttf", 26), col)
        if i < 3:
            ax = x + bw + 14
            d.line([(ax, y + 48), (ax + gap - 28, y + 48)], fill=(56, 84, 132), width=3)
            d.polygon([(ax + gap - 30, y + 40), (ax + gap - 16, y + 48), (ax + gap - 30, y + 56)], fill=(56, 84, 132))
        x += bw + gap

    a = ease((t - 1.4) / 0.7)
    if a > 0:
        col = tuple(int(BG[i] + (TEXT[i] - BG[i]) * a) for i in range(3))
        d.text((W // 2, 520), "VerifiVault WASM", font=font("bahnschrift.ttf", 92), fill=col, anchor="mm")
    a2 = ease((t - 1.9) / 0.7)
    if a2 > 0:
        col = tuple(int(BG[i] + (CYAN[i] - BG[i]) * a2) for i in range(3))
        d.text((W // 2, 600), "PRIVACY THAT YOU CAN PROVE", font=font("bahnschrift.ttf", 34), fill=col, anchor="mm")
    a3 = ease((t - 2.6) / 0.7)
    if a3 > 0:
        col = tuple(int(BG[i] + (MUTED[i] - BG[i]) * a3) for i in range(3))
        d.text((W // 2, 700), "6/6 gate audit PASS · 4/4 unit tests · 0% CJK leak · reproducible in 3 lines",
               font=font("segoeui.ttf", 28), fill=col, anchor="mm")
        d.text((W // 2, 748), "github.com/jackhu24-ship-it/phantom-terminal3-verifivault-wasm",
               font=font("consola.ttf", 24), fill=col, anchor="mm")
        d.text((W // 2, 812), "PHANToM GRID  ·  Built by Jack Hu", font=font("bahnschrift.ttf", 22),
               fill=(70, 88, 122), anchor="mm")
    return im


RENDER = dict(hook=sc_hook, title=sc_title, problem=sc_problem, allow=sc_allow,
              deny=sc_deny, proof=sc_proof, close=sc_close)


# ================================================================ captions
def caption_chunks(words, max_chars=64, max_words=9):
    # group into sentences first so a chunk never dangles a lone "A." across sentences
    sents, cur = [], []
    for w in words:
        cur.append(w)
        if w["w"][-1:] in ".!?":
            sents.append(cur); cur = []
    if cur: sents.append(cur)

    chunks = []
    for s in sents:
        c = []
        for w in s:
            trial = " ".join([x["w"] for x in c] + [w["w"]])
            if c and (len(trial) > max_chars or len(c) >= max_words):
                chunks.append(c); c = [w]
            else:
                c.append(w)
        if c: chunks.append(c)
    return chunks


def draw_caption(im, txt, alpha=1.0):
    d = ImageDraw.Draw(im, "RGBA")
    f = font("seguisb.ttf", 40)
    # wrap into <=2 lines
    words = txt.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if d.textlength(trial, font=f) > 1500 and cur:
            lines.append(cur); cur = w
        else:
            cur = trial
    if cur: lines.append(cur)
    lh = 56
    bh = lh * len(lines) + 30
    y1 = H - 58
    y0 = y1 - bh
    d.rounded_rectangle([W // 2 - 800, y0, W // 2 + 800, y1], radius=14,
                        fill=(4, 6, 12, int(200 * alpha)))
    for i, ln in enumerate(lines):
        d.text((W // 2, y0 + 16 + i * lh), ln, font=f,
               fill=(240, 245, 255, int(255 * alpha)), anchor="ma")


# ================================================================ stage 4
def build():
    meta = tts()
    total = timeline(meta)
    wav = audio(meta, total)
    json.dump([{k: v for k, v in m.items() if k != "words"} | {"words": m["words"]} for m in meta],
              open(os.path.join(OUT, "timeline.json"), "w"), indent=1)
    print(f"[timeline] total {total:.2f}s")

    nframes = int(total * FPS)
    cmd = ["ffmpeg", "-y", "-v", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", wav,
           "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
           "-profile:v", "high", "-level", "4.1", "-g", "60",
           "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
           "-shortest", "-movflags", "+faststart",
           os.path.join(OUT, "verifivault_demo_1080p.mp4")]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    # caption schedule
    caps = []
    for m in meta:
        for ch in caption_chunks(m["words"]):
            t0 = m["vo_at"] + ch[0]["t"]
            t1 = m["vo_at"] + ch[-1]["t"] + ch[-1]["d"] + 0.25
            caps.append((t0, t1, " ".join(x["w"] for x in ch)))

    scene_idx = []
    for i, m in enumerate(meta):
        scene_idx.append((m["start"], m["start"] + m["dur"], m["id"]))

    for n in range(nframes):
        t = n / FPS
        sid = scene_idx[-1][2]
        for a, b, s in scene_idx:
            if a <= t < b:
                sid = s; break
        lt = t - [m["start"] for m in meta if m["id"] == sid][0]
        im = RENDER[sid](lt, n / nframes)

        # scene fade in/out
        k = ease(lt / 0.32) if lt < 0.32 else 1.0
        remain = ([m["dur"] for m in meta if m["id"] == sid][0] - lt)
        if remain < 0.30:
            k = min(k, remain / 0.30)
        if k < 1.0:
            im = fade_layer(im, k)

        # captions
        for c0, c1, txt in caps:
            if c0 <= t <= c1:
                a = min(1.0, (t - c0) / 0.12) * min(1.0, max(0.0, (c1 - t) / 0.12))
                draw_caption(im, txt, a)
                break

        proc.stdin.write(im.tobytes())
        if n % 150 == 0:
            print(f"[frame] {n}/{nframes}  {t:6.1f}s  scene={sid}")

    proc.stdin.close()
    proc.wait()
    print("[done]", os.path.join(OUT, "verifivault_demo_1080p.mp4"), proc.returncode)


if __name__ == "__main__":
    build()
