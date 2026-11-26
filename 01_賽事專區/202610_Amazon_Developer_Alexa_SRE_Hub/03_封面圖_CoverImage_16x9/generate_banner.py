import sys
import os
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
"""
🏛️ PHANTOM GRID // Amazon Developer Hackathon 2026: Build, Ship, Shape
Official 16:9 Showcase Banner & Thumbnail Generator (1920x1080)
Strictly incorporates Secretary Xiao Mi's Customs Inspection Guidelines:
1. Fixes GitHub URL to exact official repository: https://github.com/jackhu24-ship-it/phantom-grid-alexa-autonomous-sre-hub
2. Adjusts top header label from 'ACT V: MISSION CONCLUSION' to 'PHANTOM GRID :: AUTONOMOUS OPERATIONS ARCHITECTURE'
3. High-contrast HUD aesthetics, zero-text overflow, and 100% compliant with Devpost & YouTube.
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
    draw.line([(0, 0), (width, 0)], fill=(56, 189, 248), width=8)       # Electric Cyan
    draw.line([(0, height-6), (width, height-6)], fill=(245, 158, 11), width=8)  # Amber Gold

    # 2. Typography Setup
    try:
        font_brand = ImageFont.truetype("arialbd.ttf", 34)
        font_title = ImageFont.truetype("arialbd.ttf", 66)
        font_sub = ImageFont.truetype("arial.ttf", 36)
        font_card_t = ImageFont.truetype("arialbd.ttf", 24)
        font_card_v = ImageFont.truetype("arialbd.ttf", 32)
        font_card_d = ImageFont.truetype("arial.ttf", 21)
        font_footer_t = ImageFont.truetype("arialbd.ttf", 19)
        font_footer_links = ImageFont.truetype("arialbd.ttf", 22)
    except:
        font_brand = font_title = font_sub = font_card_t = font_card_v = font_card_d = font_footer_t = font_footer_links = ImageFont.load_default()

    # 3. Top Header Label (Xiao Mi suggestion: Full architectural title instead of ACT V)
    draw.text((100, 85), "PHANTOM GRID  //  AUTONOMOUS OPERATIONS ARCHITECTURE", fill=(56, 189, 248), font=font_brand)

    # Hackathon & Track Subhead
    draw.text((100, 140), "BUILD, SHIP, SHAPE: AMAZON DEVELOPER HACKATHON 2026", fill=(245, 158, 11), font=font_card_t)

    # Main Project Title
    draw.text((100, 185), "PHANTOM GRID :: Alexa+ Autonomous SRE Hub", fill=(255, 255, 255), font=font_title)

    # Subtitle
    draw.text((100, 275), "Autonomous Voice SRE Copilot Powered by FastMCP, Bedrock & Self-Healing Loops", fill=(148, 163, 184), font=font_sub)

    # 4. Four Feature Cards (Xiao Mi safe spacing & zero text-overflow)
    cards = [
        ("ZERO MIDNIGHT BURNOUT", "MTTR < 185MS", "Bedside Voice Incident Resolution\n1,500 Chaos Tests Verified", (56, 189, 248)),
        ("FASTMCP ARCHITECTURE", "4 CORE TOOLS", "Standard Model Context Protocol\nstdio & SSE Real-time Streaming", (16, 185, 129)),
        ("AMAZON BEDROCK RCA", "DUAL REASONING", "Claude 3.5 Sonnet + Nova Pro\nZero-Hallucination AST Hotfixes", (245, 158, 11)),
        ("ENTERPRISE RESILIENCE", "100% PYTEST PASS", "ASIL-D Fail-Safe Security Cage\nZero Downtime Live Healing", (168, 85, 247))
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
        # Content - Title with optimized spacing
        draw.text((cx + 20, card_y + 32), title, fill=(148, 163, 184), font=font_card_t)
        draw.text((cx + 20, card_y + 85), val, fill=accent, font=font_card_v)
        draw.text((cx + 20, card_y + 175), desc, fill=(226, 232, 240), font=font_card_d)

    # 5. Bottom Footer & Verification Stamp (Corrected GitHub URL & Live URL)
    footer_box_y = 755
    footer_h = 225
    draw.rectangle([100, footer_box_y, width - 100, footer_box_y + footer_h], fill=(13, 20, 36), outline=(51, 65, 85), width=2)

    # Badge & Commander Attribution
    draw.text((140, footer_box_y + 30), "[OFFICIAL SUBMISSION BANNER]  COMMANDER JACK HU  x  PHANTOM GRID AUTONOMOUS FLEET", fill=(250, 204, 21), font=font_footer_t)

    # Corrected Links (Strictly matching Official Submission Package & Slides)
    correct_repo_url = "• GitHub Repo:  https://github.com/jackhu24-ship-it/phantom-grid-alexa-autonomous-sre-hub"
    live_demo_url = "• Live Exhibit:  https://devpost.com/software/phantom-grid-alexa-autonomous-sre-hub"
    demo_video_url = "• Demo Video:   https://youtu.be/svW3_FiVXPs (1440P Lanczos Master)"

    draw.text((140, footer_box_y + 75), correct_repo_url, fill=(56, 189, 248), font=font_footer_links)
    draw.text((140, footer_box_y + 118), live_demo_url, fill=(251, 191, 36), font=font_footer_links)
    draw.text((140, footer_box_y + 161), demo_video_url, fill=(148, 163, 184), font=font_footer_links)

    # Right-side Reliability Callout Badge
    draw.rectangle([width - 560, footer_box_y + 30, width - 140, footer_box_y + 195], fill=(15, 23, 42), outline=(16, 185, 129), width=2)
    draw.text((width - 530, footer_box_y + 55), "VERIFIED SRE RELIABILITY", fill=(148, 163, 184), font=font_card_t)
    draw.text((width - 530, footer_box_y + 98), "100.0% ZERO-DOWNTIME", fill=(16, 185, 129), font=font_card_v)
    draw.text((width - 530, footer_box_y + 148), "FAST-MCP PROTOCOL CERTIFIED", fill=(56, 189, 248), font=font_footer_t)

    # Save to Tournament Directory (Local + G-Drive Dual Sync)
    script_dir = os.path.dirname(os.path.abspath(__file__))
    local_path = os.path.join(script_dir, "cover_image_16x9.png")
    local_banner = os.path.join(script_dir, "cover_banner_16x9.png")
    img.save(local_path, "PNG")
    img.save(local_banner, "PNG")
    print(f"✅ Local banner saved to: {local_path}")

    gdrive_dir = r"G:\我的雲端硬碟\260803_opencode\01_賽事專區\202610_Amazon_Developer_Alexa_SRE_Hub\03_封面圖_CoverImage_16x9"
    try:
        os.makedirs(gdrive_dir, exist_ok=True)
        gdrive_path = os.path.join(gdrive_dir, "cover_image_16x9.png")
        img.save(gdrive_path, "PNG")
        print(f"✅ G-Drive synced banner saved to: {gdrive_path}")
    except Exception as e:
        print(f"⚠️ G-Drive mirror warning: {e}")

if __name__ == "__main__":
    generate_banner()
