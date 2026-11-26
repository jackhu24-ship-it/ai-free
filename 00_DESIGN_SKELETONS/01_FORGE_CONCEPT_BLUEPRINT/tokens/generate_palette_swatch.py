"""
PHANToM Grid :: Forge Concept Blueprint Palette Swatch Card Generator
Renders a visual design token board (1920 x 1080) for the 60-20-15-5 color system.
"""
import os
from PIL import Image, ImageDraw, ImageFont

def draw_swatch_card(draw, x, y, w, h, color, name, hex_code, rgb_code, role, percent=None, is_dark=False):
    # Card background stroke
    border_color = (200, 208, 218) if not is_dark else (60, 68, 80)
    
    # Color block
    color_h = int(h * 0.58)
    draw.rectangle([x, y, x + w, y + color_h], fill=color, outline=(180, 190, 200), width=1)
    
    # Percentage badge if present
    if percent:
        badge_w, badge_h = 70, 28
        bx = x + w - badge_w - 10
        by = y + 10
        badge_bg = (20, 23, 29, 220) if color[0] > 150 else (240, 243, 247, 240)
        badge_text_color = (255, 255, 255) if color[0] > 150 else (20, 23, 29)
        draw.rectangle([bx, by, bx + badge_w, by + badge_h], fill=badge_bg, outline=None)
        draw.text((bx + 12, by + 5), percent, fill=badge_text_color)
        
    # Text metadata block
    text_y = y + color_h
    draw.rectangle([x, text_y, x + w, y + h], fill=(255, 255, 255), outline=border_color, width=1)
    
    # Title & codes
    draw.text((x + 14, text_y + 12), name, fill=(28, 31, 38))
    draw.text((x + 14, text_y + 34), f"{hex_code}  •  {rgb_code}", fill=(80, 88, 105))
    draw.text((x + 14, text_y + 56), role, fill=(120, 130, 145))

def generate_palette_swatch_image(output_path: str):
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    width, height = 1920, 1080
    bg_color = (235, 238, 242) # #EBEEF2 parchment
    img = Image.new("RGB", (width, height), bg_color)
    draw = ImageDraw.Draw(img)
    
    # Background subtle drafting grid
    for gx in range(0, width, 40):
        draw.line([(gx, 0), (gx, height)], fill=(225, 230, 236), width=1)
    for gy in range(0, height, 40):
        draw.line([(0, gy), (width, gy)], fill=(225, 230, 236), width=1)
        
    # Outer Framing Border
    margin = 50
    draw.rectangle([margin, margin, width - margin, height - margin], outline=(160, 172, 188), width=2)
    draw.rectangle([margin + 4, margin + 4, width - margin - 4, height - margin - 4], outline=(210, 218, 228), width=1)
    
    # Header Section
    draw.text((margin + 30, margin + 25), "PHANTOM GRID  ::  DESIGN SKELETONS MASTER SYSTEM", fill=(140, 109, 55))
    draw.text((margin + 30, margin + 50), "01_FORGE_CONCEPT_BLUEPRINT  |  COLOR PALETTE TOKENS", fill=(20, 23, 29))
    draw.text((margin + 30, margin + 85), "Warhammer 40K Gothic Industrial + Steampunk Military Technical Archive (60-20-15-5 Golden Distribution)", fill=(80, 88, 105))
    
    # Ratio Bar (Horizontal representation of 60-20-15-5)
    rx = margin + 30
    ry = margin + 120
    rw = width - (margin * 2) - 60
    rh = 28
    
    w_60 = int(rw * 0.60)
    w_20 = int(rw * 0.20)
    w_15 = int(rw * 0.15)
    w_05 = rw - w_60 - w_20 - w_15
    
    draw.rectangle([rx, ry, rx + w_60, ry + rh], fill=(235, 238, 242), outline=(180, 190, 200), width=1)
    draw.text((rx + 15, ry + 6), "60% BASE PARCHMENT (#EBEEF2)", fill=(80, 88, 105))
    
    draw.rectangle([rx + w_60, ry, rx + w_60 + w_20, ry + rh], fill=(28, 31, 38), outline=None)
    draw.text((rx + w_60 + 15, ry + 6), "20% GUNMETAL IRON (#1C1F26)", fill=(240, 240, 240))
    
    draw.rectangle([rx + w_60 + w_20, ry, rx + w_60 + w_20 + w_15, ry + rh], fill=(197, 160, 89), outline=None)
    draw.text((rx + w_60 + w_20 + 15, ry + 6), "15% BRASS GOLD (#C5A059)", fill=(20, 23, 29))
    
    draw.rectangle([rx + w_60 + w_20 + w_15, ry, rx + rw, ry + rh], fill=(255, 109, 0), outline=None)
    draw.text((rx + w_60 + w_20 + w_15 + 12, ry + 6), "5% GLOW", fill=(255, 255, 255))
    
    # Row 1 Swatch Cards (Primary 4 Tokens)
    card_w = 420
    card_h = 320
    gap_x = 26
    start_x = rx
    row1_y = ry + 65
    
    # Card 1: 60% Parchment
    draw_swatch_card(draw, start_x, row1_y, card_w, card_h,
                     (235, 238, 242), "BLUEPRINT PARCHMENT", "#EBEEF2", "RGB(235, 238, 242)",
                     "60% Primary Canvas Background & Off-White Insets", "60%")
                     
    # Card 2: 20% Gunmetal Iron
    draw_swatch_card(draw, start_x + (card_w + gap_x), row1_y, card_w, card_h,
                     (28, 31, 38), "GOTHIC IRON ORE", "#1C1F26", "RGB(28, 31, 38)",
                     "20% Heavy Structural Armor, Borders & Core Typography", "20%")
                     
    # Card 3: 15% Steampunk Brass
    draw_swatch_card(draw, start_x + (card_w + gap_x) * 2, row1_y, card_w, card_h,
                     (197, 160, 89), "STEAMPUNK BRASS", "#C5A059", "RGB(197, 160, 89)",
                     "15% Imperial Filigree, Rivet Lines & Badge Borders", "15%")
                     
    # Card 4: 5% Furnace Orange
    draw_swatch_card(draw, start_x + (card_w + gap_x) * 3, row1_y, card_w, card_h,
                     (255, 109, 0), "FURNACE CORE ORANGE", "#FF6D00", "RGB(255, 109, 0)",
                     "5% Boiler Exhaust Vents & Thermal Telemetry Alert", "5%")
                     
    # Row 2 Swatch Cards (Secondary Supporting Tokens)
    row2_y = row1_y + card_h + 35
    card2_h = 290
    
    # Secondary 1: Covenant Crimson
    draw_swatch_card(draw, start_x, row2_y, card_w, card2_h,
                     (180, 40, 40), "COVENANT CRIMSON", "#B42828", "RGB(180, 40, 40)",
                     "Faction Emblem Field & S-Tier Progress Bar Rating")
                     
    # Secondary 2: Imperial Bronze
    draw_swatch_card(draw, start_x + (card_w + gap_x), row2_y, card_w, card2_h,
                     (140, 109, 55), "IMPERIAL BRONZE", "#8C6D37", "RGB(140, 109, 55)",
                     "Deep Metallic Shadow & Subordinate Plate Partition")
                     
    # Secondary 3: Deep Naval Slate
    draw_swatch_card(draw, start_x + (card_w + gap_x) * 2, row2_y, card_w, card2_h,
                     (35, 45, 60), "DEEP NAVAL SLATE", "#232D3C", "RGB(35, 45, 60)",
                     "Orthographic Viewport Background & Inset Container Bar")
                     
    # Secondary 4: Technical Grid
    draw_swatch_card(draw, start_x + (card_w + gap_x) * 3, row2_y, card_w, card2_h,
                     (216, 222, 230), "DRAFTING GRID LINE", "#D8DEE6", "RGB(216, 222, 230)",
                     "Millimeter Ticks, Crosshairs & CAD Coordinate Axis")
                     
    # Footer Stamp
    foot_y = height - margin - 35
    draw.line([(rx, foot_y - 10), (width - margin - 30, foot_y - 10)], fill=(195, 205, 218), width=1)
    draw.text((rx, foot_y), "PHANTOM GRID SOVEREIGN DESIGN SKELETON // TOKENS SSOT // ZERO RESIDUAL (0.00MB)", fill=(120, 130, 145))
    draw.text((width - margin - 350, foot_y), "APPROVED BY COMMANDER XIAOMI", fill=(140, 109, 55))
    
    img.save(output_path, "PNG", optimize=True)
    print(f"[OK] Generated Palette Swatch Board: {output_path} ({width}x{height}, {os.path.getsize(output_path)} bytes)")

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "palette_swatch.png")
    generate_palette_swatch_image(out)
