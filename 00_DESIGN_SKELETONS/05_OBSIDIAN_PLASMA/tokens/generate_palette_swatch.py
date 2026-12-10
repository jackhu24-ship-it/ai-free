"""
PHANToM Grid :: Obsidian Plasma Palette Swatch & CTA Subtitle Board Generator
Renders a visual design token board (1920 x 1080) for 55-25-15-5 and 3-line CTA subtitle demo.
"""
import os
from PIL import Image, ImageDraw, ImageFont

def draw_card(draw, x, y, w, h, color, name, hex_code, role, percent=None, is_gold_border=False):
    color_h = int(h * 0.58)
    bd = (212, 175, 55) if is_gold_border else (50, 60, 75)
    draw.rectangle([x, y, x + w, y + color_h], fill=color, outline=bd, width=1)
    
    if percent:
        bx = x + w - 75
        by = y + 10
        draw.rectangle([bx, by, bx + 65, by + 26], fill=(17, 19, 24), outline=(197, 160, 89))
        draw.text((bx + 10, by + 5), percent, fill=(240, 245, 250))
        
    text_y = y + color_h
    draw.rectangle([x, text_y, x + w, y + h], fill=(26, 29, 36), outline=(42, 47, 58), width=1)
    draw.text((x + 14, text_y + 12), name, fill=(240, 245, 250))
    draw.text((x + 14, text_y + 34), hex_code, fill=(197, 160, 89))
    draw.text((x + 14, text_y + 56), role, fill=(140, 150, 165))

def generate_obsidian_swatch_board(output_path: str):
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    width, height = 1920, 1080
    bg_color = (17, 19, 24) # #111318 Obsidian Armor Black
    img = Image.new("RGB", (width, height), bg_color)
    draw = ImageDraw.Draw(img)
    
    # Outer Framing
    margin = 50
    draw.rectangle([margin, margin, width - margin, height - margin], outline=(197, 160, 89), width=2)
    draw.rectangle([margin + 4, margin + 4, width - margin - 4, height - margin - 4], outline=(42, 47, 58), width=1)
    
    # Header
    draw.text((margin + 30, margin + 25), "PHANTOM GRID  ::  DESIGN SKELETONS MASTER SYSTEM", fill=(197, 160, 89))
    draw.text((margin + 30, margin + 50), "05_OBSIDIAN_PLASMA  |  DARK LUXURY BRAND REVEAL TOKENS", fill=(255, 255, 255))
    draw.text((margin + 30, margin + 85), "Obsidian Armor Black x Royal Champagne Gold x Carbon Iron x Nebula Plasma Blue-Violet (55-25-15-5 Rule)", fill=(140, 150, 165))
    
    # Ratio Bar (Horizontal)
    rx = margin + 30
    ry = margin + 120
    rw = width - (margin * 2) - 60
    rh = 28
    
    w_55 = int(rw * 0.55)
    w_25 = int(rw * 0.25)
    w_15 = int(rw * 0.15)
    w_05 = rw - w_55 - w_25 - w_15
    
    draw.rectangle([rx, ry, rx + w_55, ry + rh], fill=(17, 19, 24), outline=(70, 80, 95))
    draw.text((rx + 15, ry + 6), "55% OBSIDIAN BLACK (#111318)", fill=(200, 210, 225))
    
    draw.rectangle([rx + w_55, ry, rx + w_55 + w_25, ry + rh], fill=(197, 160, 89), outline=None)
    draw.text((rx + w_55 + 15, ry + 6), "25% CHAMPAGNE GOLD (#C5A059)", fill=(17, 19, 24))
    
    draw.rectangle([rx + w_55 + w_25, ry, rx + w_55 + w_25 + w_15, ry + rh], fill=(42, 47, 58), outline=None)
    draw.text((rx + w_55 + w_25 + 15, ry + 6), "15% CARBON IRON (#2A2F3A)", fill=(240, 240, 240))
    
    draw.rectangle([rx + w_55 + w_25 + w_15, ry, rx + rw, ry + rh], fill=(129, 140, 248), outline=None)
    draw.text((rx + w_55 + w_25 + w_15 + 8, ry + 6), "5% PLASMA", fill=(17, 19, 24))
    
    # Row 1: Primary 4 Tokens
    card_w = 420
    card_h = 300
    gap_x = 26
    start_x = rx
    row1_y = ry + 60
    
    draw_card(draw, start_x, row1_y, card_w, card_h,
              (17, 19, 24), "OBSIDIAN METALLIC BLACK", "#111318", "55% Main Canvas, Specular Armor Plates & Cosmic Void", "55%")
    draw_card(draw, start_x + (card_w + gap_x), row1_y, card_w, card_h,
              (197, 160, 89), "ROYAL CHAMPAGNE GOLD", "#C5A059", "25% Baroque Relief Filigree, Wing Trims & Title Borders", "25%", True)
    draw_card(draw, start_x + (card_w + gap_x) * 2, row1_y, card_w, card_h,
              (42, 47, 58), "CARBON DARK IRON GRAY", "#2A2F3A", "15% Subordinate Cards, Quad-Turret Bases & Dividers", "15%")
    draw_card(draw, start_x + (card_w + gap_x) * 3, row1_y, card_w, card_h,
              (129, 140, 248), "NEBULA PLASMA BLUE-VIOLET", "#818CF8", "5% Central Plasma Rift, Engine Halo & CTA Highlight", "5%")
              
    # Row 2: Viral CTA Subtitle Demonstration & Secondary Swatches
    row2_y = row1_y + card_h + 30
    
    # Left Box (Wide): CTA Brand Reveal Simulator (Twilight Space Backdrop)
    sim_w = 866
    sim_h = 240
    draw.rectangle([start_x, row2_y, start_x + sim_w, row2_y + sim_h], fill=(26, 29, 36), outline=(197, 160, 89), width=1)
    
    # Twilight Nebula Simulation
    draw.rectangle([start_x + 10, row2_y + 10, start_x + sim_w - 10, row2_y + sim_h - 10], fill=(17, 19, 24))
    draw.ellipse([start_x + 360, row2_y + 20, start_x + 500, row2_y + 140], fill=(192, 132, 252))
    draw.rectangle([start_x + 420, row2_y + 40, start_x + 440, row2_y + 160], fill=(96, 165, 250))
    
    # Draw canonical 3-line CTA hook:
    # "That's the reason I got"
    # "hooked on Galactic"
    # "Frontier"
    lines = [
        ("That's the reason I got", start_x + 190, row2_y + 65),
        ("hooked on Galactic", start_x + 215, row2_y + 105),
        ("Frontier", start_x + 355, row2_y + 145)
    ]
    
    for (text, tx, ty) in lines:
        for dx in range(-4, 5):
            for dy in range(-4, 5):
                if dx*dx + dy*dy <= 16:
                    draw.text((tx + dx, ty + dy), text, fill=(0, 0, 0))
        draw.text((tx, ty), text, fill=(255, 255, 255))
        
    draw.text((start_x + 20, row2_y + 20), "STAGE 4 CTA BRAND REVEAL SUBTITLE (3-Line Spoken Cadence with 8px Heavy Black Stroke)", fill=(197, 160, 89))
    draw.text((start_x + 20, row2_y + sim_h - 35), "100% Organic Conversion Trigger: Emotional Resonance Leads Directly to Brand Name", fill=(240, 245, 250))
    
    # Right Two Swatches: Electric Blue & Thruster Purple Halo
    draw_card(draw, start_x + (card_w + gap_x) * 2, row2_y, card_w, 240,
              (96, 165, 250), "ELECTRIC PLASMA BLUE", "#60A5FA", "High-Voltage Plasma Arc & Brand Keyword Focus")
    draw_card(draw, start_x + (card_w + gap_x) * 3, row2_y, card_w, 240,
              (192, 132, 252), "THRUSTER VIOLET HALO", "#C084FC", "Rear Engine High-Heat Purple Plasma Halo")
              
    # Footer
    draw.text((start_x, height - margin - 35), "PHANTOM GRID OBSIDIAN PLASMA SOVEREIGN TOKENS // APPROVED BY COMMANDER XIAOMI // ZERO RESIDUAL (0.00MB)", fill=(140, 150, 165))
    
    img.save(output_path, "PNG", optimize=True)
    print(f"[OK] Generated Obsidian Plasma Swatch Board: {output_path} ({width}x{height}, {os.path.getsize(output_path)} bytes)")

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "palette_swatch.png")
    generate_obsidian_swatch_board(out)
