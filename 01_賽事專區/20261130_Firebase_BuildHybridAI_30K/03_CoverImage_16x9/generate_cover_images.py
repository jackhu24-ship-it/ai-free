"""
Generate Official 16:9 Cover Image (PNG) for Google Firebase #BuildHybridAI 2026 Hackathon
Dimensions: 1920x1080 (16:9 Full HD Official Devpost Banner)
Outputs to both local workspace and G Drive.
"""
import os
import shutil
from PIL import Image, ImageDraw, ImageFont

LOCAL_DIR = os.path.dirname(os.path.abspath(__file__))

def get_font(size, bold=False):
    font_names = [
        "arialbd.ttf" if bold else "arial.ttf",
        "segoeuib.ttf" if bold else "segoeui.ttf",
        "consola.ttf"
    ]
    for fn in font_names:
        try:
            return ImageFont.truetype(fn, size)
        except Exception:
            continue
    return ImageFont.load_default()

def draw_cyber_grid(draw, width, height, grid_size=50, color=(18, 30, 48)):
    for x in range(0, width, grid_size):
        draw.line([(x, 0), (x, height)], fill=color, width=1)
    for y in range(0, height, grid_size):
        draw.line([(0, y), (width, y)], fill=color, width=1)

def generate_cover_image():
    W, H = 1920, 1080
    img = Image.new("RGBA", (W, H), (10, 16, 28, 255))  # Deep Cyber Slate / Navy
    draw = ImageDraw.Draw(img)

    # 1. Subtle Cyber Grid
    draw_cyber_grid(draw, W, H, grid_size=60, color=(20, 36, 58, 255))

    # 2. Glowing Borders & Accents (Firebase Amber & Google Blue)
    draw.rectangle([60, 60, W - 60, H - 60], outline=(255, 179, 0, 200), width=3)  # Firebase Amber
    draw.rectangle([66, 66, W - 66, H - 66], outline=(66, 133, 244, 150), width=1)  # Google Blue

    # Corner brackets (Cyberpunk aesthetic)
    corner_len = 45
    corners = [(60, 60), (W - 60, 60), (60, H - 60), (W - 60, H - 60)]
    for cx, cy in corners:
        dx = corner_len if cx == 60 else -corner_len
        dy = corner_len if cy == 60 else -corner_len
        draw.line([(cx, cy), (cx + dx, cy)], fill=(255, 179, 0, 255), width=6)
        draw.line([(cx, cy), (cx, cy + dy)], fill=(255, 179, 0, 255), width=6)

    # 3. Top Badges
    badge_font = get_font(24, bold=True)
    # Firebase official yellow badge
    draw.rectangle([120, 95, 760, 150], fill=(255, 152, 0, 220), outline=(255, 224, 130, 255), width=2)
    draw.text((140, 108), "GOOGLE FIREBASE #BUILDHYBRIDAI 2026 // $30", fill=(10, 16, 28), font=badge_font)

    # Track badge
    track_font = get_font(20, bold=False)
    draw.rectangle([780, 95, 1320, 150], fill=(24, 40, 65, 230), outline=(66, 133, 244, 240), width=2)
    draw.text((800, 110), "TRACK: HYBRID AI / ON-DEVICE + CLOUD GENKIT", fill=(66, 185, 244), font=track_font)

    # Status / Mode Badge
    draw.rectangle([1340, 95, 1780, 150], fill=(16, 48, 36, 230), outline=(0, 230, 118, 240), width=2)
    draw.text((1360, 110), "STATUS: OFFICIAL SUBMISSION READY", fill=(0, 230, 118), font=track_font)

    # 4. Main Titles
    title_font = get_font(64, bold=True)
    subtitle_font = get_font(30, bold=False)
    
    draw.text((120, 195), "PHANToM GRID :: Firebase HybridEdge Nexus", fill=(255, 255, 255), font=title_font)
    draw.text((120, 280), "Ultra-Fast On-Device Microkernel (<= 1.85us)  x  Zero-Latency Firebase Cloud Fallback", fill=(255, 202, 40), font=subtitle_font)

    # Divider Line
    draw.line([(120, 345), (W - 120, 345)], fill=(66, 133, 244, 255), width=3)
    draw.line([(120, 345), (680, 345)], fill=(255, 179, 0, 255), width=4)

    # 5. Three Architectural Pillars (Cards)
    cards = [
        {
            "title": "1. Local Edge Brain (Rust)",
            "tag": "<= 1.85us SRAM LATENCY",
            "tag_color": (0, 230, 118),
            "accent": (255, 152, 0),
            "items": [
                "- Deterministic On-Device State Engine",
                "- Zero Network Egress for Private Ops",
                "- High-Frequency Sensor Stream Routing",
                "- VRAM Budget & Pressure Monitoring"
            ]
        },
        {
            "title": "2. Firebase Genkit Cloud Logic",
            "tag": "ELASTIC AUTO-FALLBACK",
            "tag_color": (66, 185, 244),
            "accent": (66, 133, 244),
            "items": [
                "- Firebase Cloud Functions & Genkit v1",
                "- Dynamic Gemini 1.5 Pro Deep Reasoning",
                "- Seamless Handoff When VRAM > 85%",
                "- Firestore Global State Synchronization"
            ]
        },
        {
            "title": "3. ASIL-D Defense & ZDR Gate",
            "tag": "0.00 MB RESIDUAL CLEARED",
            "tag_color": (255, 82, 82),
            "accent": (245, 0, 87),
            "items": [
                "- 50GB VRAM Hardware Hard E-STOP",
                "- 2-Pass ZDR (0xAA -> 0x00) Sanitization",
                "- Strict 0% CJK Leak Defense Gate",
                "- 1,500 Synthetic Chaos Benchmark PASS"
            ]
        }
    ]

    card_y = 380
    card_w = 520
    card_h = 420
    card_spacing = 40

    card_title_font = get_font(26, bold=True)
    card_tag_font = get_font(18, bold=True)
    card_item_font = get_font(21, bold=False)

    for i, c in enumerate(cards):
        cx = 120 + i * (card_w + card_spacing)
        
        # Card Background
        draw.rectangle([cx, card_y, cx + card_w, card_y + card_h], fill=(16, 26, 44, 240), outline=c["accent"], width=2)
        
        # Card Header accent
        draw.rectangle([cx, card_y, cx + card_w, card_y + 8], fill=c["accent"])

        # Title
        draw.text((cx + 25, card_y + 30), c["title"], fill=(255, 255, 255), font=card_title_font)
        
        # Tag
        draw.rectangle([cx + 25, card_y + 75, cx + card_w - 25, card_y + 115], fill=(22, 38, 62), outline=c["tag_color"], width=1)
        draw.text((cx + 40, card_y + 85), c["tag"], fill=c["tag_color"], font=card_tag_font)

        # Bullet items
        for j, item in enumerate(c["items"]):
            draw.text((cx + 25, card_y + 145 + j * 45), item, fill=(200, 215, 235), font=card_item_font)

    # 6. Bottom Banner / Leader Nameplate (Rule 85 & 87 Compliance)
    nameplate_y = 840
    draw.rectangle([120, nameplate_y, W - 120, nameplate_y + 140], fill=(14, 22, 38, 240), outline=(66, 133, 244, 200), width=2)
    
    lead_font = get_font(24, bold=True)
    sublead_font = get_font(19, bold=False)
    
    # Leader attribution
    draw.text((150, nameplate_y + 25), "SOLO ARCHITECT & LEAD DEVELOPER: JACK HU", fill=(255, 255, 255), font=lead_font)
    draw.text((150, nameplate_y + 65), "COMMAND & SYSTEM ORCHESTRATION: COMMANDER & CHIEF OF STAFF XIAOMI", fill=(255, 202, 40), font=sublead_font)
    draw.text((150, nameplate_y + 98), "PHANToM GRID SOVEREIGN ARCHITECTURE  //  VERIFIED ASIL-D COMPLIANT  //  ZERO RESIDUAL MEMORY", fill=(140, 175, 215), font=sublead_font)

    # Right-side tech badges
    rb_font = get_font(18, bold=True)
    draw.rectangle([W - 480, nameplate_y + 25, W - 150, nameplate_y + 70], fill=(255, 152, 0, 200))
    draw.text((W - 460, nameplate_y + 36), "GOOGLE FIREBASE READY", fill=(10, 16, 28), font=rb_font)

    draw.rectangle([W - 480, nameplate_y + 80, W - 150, nameplate_y + 125], fill=(30, 60, 95), outline=(0, 230, 118, 255), width=2)
    draw.text((W - 450, nameplate_y + 92), "100% CJK LEAK FREE", fill=(0, 230, 118), font=rb_font)

    # Save to local workspace
    local_png_path = os.path.join(LOCAL_DIR, "cover_image_16x9.png")
    img.save(local_png_path, "PNG", quality=100)
    print(f"Saved local PNG: {local_png_path}")

    # Copy to G Drive
    shutil.copy2(local_png_path, gdrive_png_path)

if __name__ == "__main__":
    generate_cover_image()
