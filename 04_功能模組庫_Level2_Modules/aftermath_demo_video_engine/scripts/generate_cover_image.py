import argparse
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 1920, 1080
SAFE_X = int(WIDTH * 0.10)
SAFE_Y = int(HEIGHT * 0.10)

SKINS = {
    'cyber_obsidian': ((11, 15, 25), (21, 28, 44), (42, 54, 79), (248, 250, 252), (148, 163, 184), (56, 189, 248), (245, 158, 11), (16, 185, 129)),
    'swiss_editorial': ((248, 247, 244), (255, 255, 255), (214, 211, 205), (17, 17, 17), (87, 83, 78), (255, 79, 0), (180, 83, 9), (21, 128, 61)),
    'titanium_luxury': ((12, 12, 14), (24, 24, 27), (63, 63, 70), (250, 250, 250), (161, 161, 170), (212, 175, 55), (245, 158, 11), (16, 185, 129)),
    'forest_esg': ((243, 246, 243), (255, 255, 255), (203, 213, 225), (15, 41, 30), (71, 85, 105), (21, 128, 61), (180, 83, 9), (14, 116, 144)),
}

def load_font(size: int, bold: bool = False):
    candidates = [
        'C:/Windows/Fonts/segoeuib.ttf' if bold else 'C:/Windows/Fonts/segoeui.ttf',
        'C:/Windows/Fonts/arialbd.ttf' if bold else 'C:/Windows/Fonts/arial.ttf',
        '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if bold else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
    ]
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def render_skin(skin_name: str, out_path: Path):
    bg, surf, border, txt_w, txt_s, c1, c2, c3 = SKINS[skin_name]
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new('RGB', (WIDTH, HEIGHT), bg)
    draw = ImageDraw.Draw(img)
    f_badge = load_font(22, True)
    f_title = load_font(62, True)
    f_sub = load_font(26, False)
    f_card_t = load_font(28, True)
    f_card_b = load_font(20, False)
    f_kpi = load_font(42, True)
    draw.text((SAFE_X, SAFE_Y), f'GITLAB DUO AGENT PLATFORM  //  {skin_name.upper()}', fill=c1, font=f_badge)
    draw.text((SAFE_X, SAFE_Y + 42), 'AFTERMATH: CI SUPPLY-CHAIN FORENSICS', fill=txt_w, font=f_title)
    draw.text((SAFE_X, SAFE_Y + 122), 'Commit-Pinned Multi-Agent Verification, 3-Gate HITL & Commercial ROI', fill=txt_s, font=f_sub)
    card_top, card_h, gap = SAFE_Y + 205, 415, 36
    card_w = ((WIDTH - SAFE_X * 2) - gap * 2) // 3
    cards = [
        ('GATE 01 :: FORENSICS', 'Dual-Agent History Scan', c1, ['- Commit-pinned lockfile audit', '- Dockerfile black-box check', '- Credential blast-radius map', '- Anti-prompt-injection defense'], '16 / 17 HITS'),
        ('GATE 02 :: CONTAINMENT', 'Protected Pipeline', c2, ['- Plain-code auditable MR', '- Self-merge strictly blocked', '- Author + Approver + Kill Switch', '- Traffic-aware image deletion'], 'HUMAN LOCK'),
        ('GATE 03 :: LIVE PROOF', 'Probe & Commercial ROI', c3, ['- New key probe -> HTTP 200', '- Old key probe -> HTTP 401', '- 1,300+ public projects swept', '- 92% MTTR cut / 84% Margin'], 'HTTP 200/401'),
    ]
    for i, (g, t, col, lines, kpi) in enumerate(cards):
        x1 = SAFE_X + i * (card_w + gap)
        y1 = card_top
        x2, y2 = x1 + card_w, y1 + card_h
        draw.rounded_rectangle([x1, y1, x2, y2], radius=14, fill=surf, outline=col, width=3)
        draw.text((x1 + 26, y1 + 24), g, fill=col, font=f_badge)
        draw.text((x1 + 26, y1 + 62), t, fill=txt_w, font=f_card_t)
        draw.line([(x1 + 26, y1 + 108), (x2 - 26, y1 + 108)], fill=border, width=2)
        for li, txt in enumerate(lines):
            draw.text((x1 + 26, y1 + 128 + li * 42), txt, fill=txt_s, font=f_card_b)
        draw.rounded_rectangle([x1 + 26, y2 - 84, x2 - 26, y2 - 22], radius=8, fill=bg, outline=border, width=1)
        draw.text((x1 + 42, y2 - 76), kpi, fill=col, font=f_kpi)
    fy = HEIGHT - SAFE_Y - 30
    draw.line([(SAFE_X, fy - 16), (WIDTH - SAFE_X, fy - 16)], fill=border, width=2)
    draw.text((SAFE_X, fy), 'ZERO FALSE ALARMS  |  60FPS AUTO-DIRECTOR  |  WORM AUDIT RECEIPTS', fill=txt_s, font=f_badge)
    img.save(out_path, 'PNG')
    print('[COVER-GENERATED]', out_path)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--style', default='all')
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    assets = root / 'assets'
    render_skin('cyber_obsidian', assets / 'cover_image.png')
    if args.style == 'all':
        for s in SKINS:
            render_skin(s, assets / f'cover_{s}.png')

if __name__ == '__main__':
    main()
