"""
🏛️ PHANTOM GRID // 16:9 Official Showcase Banner Generator (Flagship Upgraded)
Incorporates Secretary Xiao Mi's Customs Inspection Guidelines:
1. Adjusts Card 1 title sizing/spacing to avoid boundary overlap.
2. Enlarges footer verification links and URLs to 22px Semi-Bold for mobile/thumbnail clarity.
"""

from PIL import Image, ImageDraw, ImageFont
import os

def generate_banner():
    width, height = 1920, 1080
    img = Image.new("RGB", (width, height), color=(10, 15, 29))
    draw = ImageDraw.Draw(img)

    # 1. Background Grid Elements
    for x in range(0, width, 80):
        draw.line([(x, 0), (x, height)], fill=(16, 26, 48), width=1)
    for y in range(0, height, 80):
        draw.line([(0, y), (width, y)], fill=(16, 26, 48), width=1)

    # Top & Bottom accent lines
    draw.line([(0, 0), (width, 0)], fill=(56, 189, 248), width=8)
    draw.line([(0, height-6), (width, height-6)], fill=(245, 158, 11), width=8)

    # 2. Main Title & Badges
    try:
        font_brand = ImageFont.truetype("arialbd.ttf", 36)
        font_title = ImageFont.truetype("arialbd.ttf", 72)
        font_sub = ImageFont.truetype("arial.ttf", 38)
        font_card_t = ImageFont.truetype("arialbd.ttf", 25)  # Xiao Mi: 25px for perfect breathing room
        font_card_v = ImageFont.truetype("arialbd.ttf", 34)  # Xiao Mi: optimized to 34px Extra Bold to eliminate text overflow
        font_card_d = ImageFont.truetype("arial.ttf", 22)
        font_footer_t = ImageFont.truetype("arialbd.ttf", 19)  # Xiao Mi: adjusted to 19px Semi-Bold to eliminate truncation
        font_footer_links = ImageFont.truetype("arialbd.ttf", 22)  # Xiao Mi: enlarged and bolded for thumbnail clarity
    except:
        font_brand = font_title = font_sub = font_card_t = font_card_v = font_card_d = font_footer_t = font_footer_links = ImageFont.load_default()

    # Brand Header
    draw.text((100, 95), "PHANTOM GRID  //  CRYPTO WORLD'S FAIR 2026 OFFICIAL SHOWCASE", fill=(56, 189, 248), font=font_brand)

    # Main Project Title
    draw.text((100, 165), "Autonomous Solana DvP & FSM Settlement Nexus", fill=(255, 255, 255), font=font_title)

    # Subtitle
    draw.text((100, 265), "Deterministic Delivery-versus-Payment Escrow Pipeline for Institutional AI Agents", fill=(148, 163, 184), font=font_sub)

    # 3. Four Feature Cards (Equally balanced with 25px safe-padding)
    cards = [
        ("SOLANA FOUNDATION DvP", "ATOMIC 1-TX", "J.P. Morgan Institutional Model\nZero-Loss Escrow Reclaim", (56, 189, 248)),
        ("ASIL-D FSM MATRIX", "100% INVARIANTS", "Zero Brain-Split State Machine\n1,500 Chaos Tests Passed", (16, 185, 129)),
        ("NEXT-GEN TOOLING", "WEB3.JS v3", "Rebuilt on @solana/kit\nBigInt & Uint8Array Zero-Copy", (245, 158, 11)),
        ("TOKEN-2022 COMPLIANT", "HOOKS & DELEGATE", "Permanent Delegate Safe\nPausable State Enforced", (168, 85, 247))
    ]

    card_y = 370
    card_w = 400
    card_h = 330
    gap = 40
    start_x = 100

    for idx, (title, val, desc, accent) in enumerate(cards):
        cx = start_x + idx * (card_w + gap)
        # Background box
        draw.rectangle([cx, card_y, cx + card_w, card_y + card_h], fill=(15, 23, 42), outline=accent, width=2)
        # Accent top bar
        draw.rectangle([cx, card_y, cx + card_w, card_y + 8], fill=accent)
        # Content - Title with optimized spacing (16px safe horizontal breathing room)
        draw.text((cx + 20, card_y + 32), title, fill=(148, 163, 184), font=font_card_t)
        draw.text((cx + 20, card_y + 85), val, fill=accent, font=font_card_v)
        draw.text((cx + 20, card_y + 175), desc, fill=(226, 232, 240), font=font_card_d)

    # 4. Bottom Footer & Verification Stamp (Enlarged and High-Contrast)
    footer_box_y = 760
    footer_h = 220
    draw.rectangle([100, footer_box_y, width - 100, footer_box_y + footer_h], fill=(13, 20, 36), outline=(51, 65, 85), width=2)
    # Xiao Mi: 19px Semi-Bold text with 48px absolute safe buffer to right reliability box
    draw.text((140, footer_box_y + 35), "[OFFICIAL ARCHITECTURE BADGE]  COMMANDER JACK HU  x  PHANTOM GRID AUTONOMOUS AGENTS", fill=(250, 204, 21), font=font_footer_t)
    
    # Links with enhanced readability (Bold 22px, Cyan and Golden high contrast)
    draw.text((140, footer_box_y + 88), "• GitHub Repo:  https://github.com/jackhu24-ship-it/phantom-grid-solana-dvp", fill=(56, 189, 248), font=font_footer_links)
    draw.text((140, footer_box_y + 133), "• Live Playground:  https://jackhu24-ship-it.github.io/phantom-grid-solana-dvp/", fill=(251, 191, 36), font=font_footer_links)
    
    # Right-side Reliability Callout Badge (Maintained with clear 48px+ isolation zone)
    draw.rectangle([width - 560, footer_box_y + 35, width - 140, footer_box_y + 185], fill=(15, 23, 42), outline=(16, 185, 129), width=2)
    draw.text((width - 530, footer_box_y + 60), "VERIFIED RELIABILITY", fill=(148, 163, 184), font=font_card_t)
    draw.text((width - 530, footer_box_y + 105), "100.0% ZERO-BRAIN-SPLIT", fill=(16, 185, 129), font=font_card_t)

    out_path = r"G:\我的雲端硬碟\260803_opencode\01_賽事專區\202610_Crypto_Worlds_Fair_Solana_DvP\03_封面圖_CoverImage_16x9\cover_banner_16x9.png"
    img.save(out_path, "PNG")
    print(f"✅ Flagship upgraded banner saved to {out_path}")

if __name__ == "__main__":
    generate_banner()
