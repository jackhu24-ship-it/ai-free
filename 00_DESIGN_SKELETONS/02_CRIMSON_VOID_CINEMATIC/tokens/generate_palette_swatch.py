"""
PHANToM Grid :: Crimson Void Palette Swatch & Subtitle Stroke Board Generator
Renders a visual design token board (1920 x 1080) for 55-25-15-5 and subtitle stroke demo.
"""
import os
from PIL import Image, ImageDraw, ImageFont

def draw_card(draw, x, y, w, h, color, name, hex_code, role, percent=None, is_dark=True):
    color_h = int(h * 0.58)
    draw.rectangle([x, y, x + w, y + color_h], fill=color, outline=(70, 80, 95), width=1)
    
    if percent:
        bx = x + w - 75
        by = y + 10
        draw.rectangle([bx, by, bx + 65, by + 26], fill=(11, 14, 20), outline=(200, 157, 84))
        draw.text((bx + 10, by + 5), percent, fill=(255, 255, 255))
        
    text_y = y + color_h
    draw.rectangle([x, text_y, x + w, y + h], fill=(22, 27, 36), outline=(45, 55, 70), width=1)
    draw.text((x + 14, text_y + 12), name, fill=(240, 245, 250))
    draw.text((x + 14, text_y + 34), hex_code, fill=(200, 157, 84))
    draw.text((x + 14, text_y + 56), role, fill=(140, 152, 170))

def generate_crimson_swatch_board(output_path: str):
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    width, height = 1920, 1080
    bg_color = (11, 14, 20) # #0B0E14 Void Black
    img = Image.new("RGB", (width, height), bg_color)
    draw = ImageDraw.Draw(img)
    
    # Outer frame
    margin = 50
    draw.rectangle([margin, margin, width - margin, height - margin], outline=(200, 157, 84), width=2)
    draw.rectangle([margin + 4, margin + 4, width - margin - 4, height - margin - 4], outline=(40, 50, 65), width=1)
    
    # Header
    draw.text((margin + 30, margin + 25), "PHANTOM GRID  ::  DESIGN SKELETONS MASTER SYSTEM", fill=(200, 157, 84))
    draw.text((margin + 30, margin + 50), "02_CRIMSON_VOID_CINEMATIC  |  DARK SPACE COMBAT TOKENS", fill=(255, 255, 255))
    draw.text((margin + 30, margin + 85), "Warhammer 40K Crimson Dreadnought x Deep Cosmic Void x Mobile Short-Form Dynamic Subtitles (55-25-15-5 Rule)", fill=(140, 152, 170))
    
    # Ratio Bar (Horizontal)
    rx = margin + 30
    ry = margin + 120
    rw = width - (margin * 2) - 60
    rh = 28
    
    w_55 = int(rw * 0.55)
    w_25 = int(rw * 0.25)
    w_15 = int(rw * 0.15)
    w_05 = rw - w_55 - w_25 - w_15
    
    draw.rectangle([rx, ry, rx + w_55, ry + rh], fill=(11, 14, 20), outline=(70, 80, 95))
    draw.text((rx + 15, ry + 6), "55% VOID BLACK (#0B0E14)", fill=(200, 210, 225))
    
    draw.rectangle([rx + w_55, ry, rx + w_55 + w_25, ry + rh], fill=(139, 30, 36), outline=None)
    draw.text((rx + w_55 + 15, ry + 6), "25% CRIMSON ARMOR (#8B1E24)", fill=(255, 255, 255))
    
    draw.rectangle([rx + w_55 + w_25, ry, rx + w_55 + w_25 + w_15, ry + rh], fill=(200, 157, 84), outline=None)
    draw.text((rx + w_55 + w_25 + 15, ry + 6), "15% TEMPLE GOLD (#C89D54)", fill=(11, 14, 20))
    
    draw.rectangle([rx + w_55 + w_25 + w_15, ry, rx + rw, ry + rh], fill=(165, 243, 252), outline=None)
    draw.text((rx + w_55 + w_25 + w_15 + 8, ry + 6), "5% ION", fill=(11, 14, 20))
    
    # Row 1: Primary Tokens
    card_w = 420
    card_h = 300
    gap_x = 26
    start_x = rx
    row1_y = ry + 60
    
    draw_card(draw, start_x, row1_y, card_w, card_h,
              (11, 14, 20), "DEEP VOID BLACK", "#0B0E14", "55% Canvas Base, Space Dust & Cosmic Abyss", "55%")
    draw_card(draw, start_x + (card_w + gap_x), row1_y, card_w, card_h,
              (139, 30, 36), "IMPERIAL CRIMSON", "#8B1E24", "25% Heavy Dreadnought Hull & Solar Armor Sails", "25%")
    draw_card(draw, start_x + (card_w + gap_x) * 2, row1_y, card_w, card_h,
              (200, 157, 84), "SACRED TEMPLE GOLD", "#C89D54", "15% Gothic Skull Relief, Ramming Spur & Filigree", "15%")
    draw_card(draw, start_x + (card_w + gap_x) * 3, row1_y, card_w, card_h,
              (165, 243, 252), "COLD ION PLASMA", "#A5F3FC", "5% Sublight Thruster Plume & Energy Conduits", "5%")
              
    # Row 2: Subtitle Dynamic Stroke Simulation Box & Secondary Swatches
    row2_y = row1_y + card_h + 30
    
    # Left Box (Wide): Subtitle Stroke & Legibility Simulator
    sim_w = 866
    sim_h = 240
    draw.rectangle([start_x, row2_y, start_x + sim_w, row2_y + sim_h], fill=(22, 27, 36), outline=(200, 157, 84), width=1)
    
    # Mini background image simulation inside box
    draw.rectangle([start_x + 10, row2_y + 10, start_x + sim_w - 10, row2_y + sim_h - 10], fill=(139, 30, 36))
    draw.polygon([(start_x + 10, row2_y + sim_h - 10), (start_x + 400, row2_y + 10), (start_x + sim_w - 10, row2_y + sim_h - 10)], fill=(80, 15, 20))
    
    # Draw simulated subtitle text with heavy black stroke
    sub_text = "Scan new sectors, grab resources"
    sub_x = start_x + 120
    sub_y = row2_y + 90
    
    # Outline passes
    for dx in range(-4, 5):
        for dy in range(-4, 5):
            if dx*dx + dy*dy <= 16:
                draw.text((sub_x + dx, sub_y + dy), sub_text, fill=(0, 0, 0))
    # Core white text
    draw.text((sub_x, sub_y), sub_text, fill=(255, 255, 255))
    
    draw.text((start_x + 20, row2_y + 20), "MOBILE SHORT-FORM SUBTITLE STROKE STANDARD (8px Heavy Black Outline on #8B1E24 Crimson Armor)", fill=(200, 157, 84))
    draw.text((start_x + 20, row2_y + sim_h - 35), "100% Legibility Guaranteed Across Intricate Void Warship Mechanical Textures", fill=(240, 245, 250))
    
    # Right Two Swatches: Scarlet Highlight & Subtitle Outline Black
    draw_card(draw, start_x + (card_w + gap_x) * 2, row2_y, card_w, 240,
              (166, 38, 44), "SCARLET HIGHLIGHT", "#A6262C", "Hull Facet Reflection & High-Priority Warning")
    draw_card(draw, start_x + (card_w + gap_x) * 3, row2_y, card_w, 240,
              (0, 0, 0), "HEAVY OUTLINE BLACK", "#000000", "8px Round Stroke for 100% Subtitle Legibility")
              
    # Footer
    draw.text((start_x, height - margin - 35), "PHANTOM GRID CRIMSON VOID CINEMATIC TOKENS // APPROVED BY COMMANDER XIAOMI // ZERO RESIDUAL (0.00MB)", fill=(140, 152, 170))
    
    img.save(output_path, "PNG", optimize=True)
    print(f"[OK] Generated Crimson Void Swatch Board: {output_path} ({width}x{height}, {os.path.getsize(output_path)} bytes)")

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "palette_swatch.png")
    generate_crimson_swatch_board(out)
