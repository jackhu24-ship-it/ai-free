"""
PHANToM Grid :: Aurelian Fleet Palette Swatch & Hype Hook Board Generator
Renders a visual design token board (1920 x 1080) for 60-20-15-5 and viral hook subtitle.
"""
import os
from PIL import Image, ImageDraw, ImageFont

def draw_card(draw, x, y, w, h, color, name, hex_code, role, percent=None, is_white_bg=False):
    color_h = int(h * 0.58)
    draw.rectangle([x, y, x + w, y + color_h], fill=color, outline=(210, 160, 60), width=1)
    
    if percent:
        bx = x + w - 75
        by = y + 10
        badge_bg = (15, 23, 42) if is_white_bg else (248, 250, 252)
        badge_tx = (248, 250, 252) if is_white_bg else (15, 23, 42)
        draw.rectangle([bx, by, bx + 65, by + 26], fill=badge_bg, outline=(217, 119, 6))
        draw.text((bx + 10, by + 5), percent, fill=badge_tx)
        
    text_y = y + color_h
    draw.rectangle([x, text_y, x + w, y + h], fill=(255, 255, 255), outline=(220, 226, 235), width=1)
    draw.text((x + 14, text_y + 12), name, fill=(15, 23, 42))
    draw.text((x + 14, text_y + 34), hex_code, fill=(217, 119, 6))
    draw.text((x + 14, text_y + 56), role, fill=(90, 105, 125))

def generate_aurelian_swatch_board(output_path: str):
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    width, height = 1920, 1080
    bg_color = (248, 250, 252) # #F8FAFC Sacred Ceramic White
    img = Image.new("RGB", (width, height), bg_color)
    draw = ImageDraw.Draw(img)
    
    # Outer Framing with Baroque Gold
    margin = 50
    draw.rectangle([margin, margin, width - margin, height - margin], outline=(217, 119, 6), width=2)
    draw.rectangle([margin + 4, margin + 4, width - margin - 4, height - margin - 4], outline=(225, 230, 238), width=1)
    
    # Header
    draw.text((margin + 30, margin + 25), "PHANTOM GRID  ::  DESIGN SKELETONS MASTER SYSTEM", fill=(217, 119, 6))
    draw.text((margin + 30, margin + 50), "03_AURELIAN_FLEET  |  HEAVY SACRED FLAGSHIP TOKENS", fill=(15, 23, 42))
    draw.text((margin + 30, margin + 85), "Sacred Ceramic White x Baroque Imperial Gold x Deep Navy x Antimatter Plasma Cyan (60-20-15-5 Rule)", fill=(100, 116, 139))
    
    # Ratio Bar (Horizontal)
    rx = margin + 30
    ry = margin + 120
    rw = width - (margin * 2) - 60
    rh = 28
    
    w_60 = int(rw * 0.60)
    w_20 = int(rw * 0.20)
    w_15 = int(rw * 0.15)
    w_05 = rw - w_60 - w_20 - w_15
    
    draw.rectangle([rx, ry, rx + w_60, ry + rh], fill=(248, 250, 252), outline=(217, 119, 6))
    draw.text((rx + 15, ry + 6), "60% CERAMIC WHITE (#F8FAFC)", fill=(15, 23, 42))
    
    draw.rectangle([rx + w_60, ry, rx + w_60 + w_20, ry + rh], fill=(15, 23, 42), outline=None)
    draw.text((rx + w_60 + 15, ry + 6), "20% DEEP NAVY (#0F172A)", fill=(255, 255, 255))
    
    draw.rectangle([rx + w_60 + w_20, ry, rx + w_60 + w_20 + w_15, ry + rh], fill=(217, 119, 6), outline=None)
    draw.text((rx + w_60 + w_20 + 15, ry + 6), "15% BAROQUE GOLD (#D97706)", fill=(255, 255, 255))
    
    draw.rectangle([rx + w_60 + w_20 + w_15, ry, rx + rw, ry + rh], fill=(56, 189, 248), outline=None)
    draw.text((rx + w_60 + w_20 + w_15 + 8, ry + 6), "5% ANTIMATTER", fill=(15, 23, 42))
    
    # Row 1: Primary 4 Tokens
    card_w = 420
    card_h = 300
    gap_x = 26
    start_x = rx
    row1_y = ry + 60
    
    draw_card(draw, start_x, row1_y, card_w, card_h,
              (248, 250, 252), "SACRED CERAMIC WHITE", "#F8FAFC", "60% Master Hull Armor, Spires & Clean Canvas", "60%", True)
    draw_card(draw, start_x + (card_w + gap_x), row1_y, card_w, card_h,
              (15, 23, 42), "DEEP SPACE NAVY", "#0F172A", "20% Broadside Gun Mounts, Missile Silo & Dark Cards", "20%")
    draw_card(draw, start_x + (card_w + gap_x) * 2, row1_y, card_w, card_h,
              (217, 119, 6), "ROYAL BAROQUE GOLD", "#D97706", "15% Double-Headed Eagle Crest, Spires & Sunburst Halo", "15%")
    draw_card(draw, start_x + (card_w + gap_x) * 3, row1_y, card_w, card_h,
              (56, 189, 248), "ANTIMATTER PLASMA CYAN", "#38BDF8", "5% Central Reactor Eye, Plasma Lances & Key Metrics", "5%")
              
    # Row 2: Viral Hype Hook Subtitle Demonstration & Secondary Swatches
    row2_y = row1_y + card_h + 30
    
    # Left Box (Wide): Viral Hype Hook Simulator (Atmospheric Rim Background)
    sim_w = 866
    sim_h = 240
    draw.rectangle([start_x, row2_y, start_x + sim_w, row2_y + sim_h], fill=(237, 242, 247), outline=(217, 119, 6), width=1)
    
    # Atmospheric Rim Light Simulation
    draw.rectangle([start_x + 10, row2_y + 10, start_x + sim_w - 10, row2_y + sim_h - 10], fill=(15, 23, 42))
    draw.polygon([(start_x + 10, row2_y + 10), (start_x + 500, row2_y + 10), (start_x + 10, row2_y + sim_h - 10)], fill=(200, 160, 100))
    draw.ellipse([start_x + 380, row2_y + 30, start_x + 480, row2_y + 130], fill=(56, 189, 248), outline=(255, 255, 255))
    
    # Draw canonical hook: "This thing looks absolutely unstoppable"
    hook_line1 = "This thing looks"
    hook_line2 = "absolutely unstoppable"
    hx = start_x + 220
    hy1 = row2_y + 80
    hy2 = row2_y + 125
    
    # Outline passes for line 1
    for dx in range(-4, 5):
        for dy in range(-4, 5):
            if dx*dx + dy*dy <= 16:
                draw.text((hx + dx, hy1 + dy), hook_line1, fill=(0, 0, 0))
                draw.text((hx - 40 + dx, hy2 + dy), hook_line2, fill=(0, 0, 0))
    # Core white text
    draw.text((hx, hy1), hook_line1, fill=(255, 255, 255))
    draw.text((hx - 40, hy2), hook_line2, fill=(255, 255, 255))
    
    draw.text((start_x + 20, row2_y + 20), "SHORT-VIDEO VIRAL HYPE HOOK STANDARD (8px Heavy Black Outline on Planetary Dawn Backdrop)", fill=(217, 119, 6))
    draw.text((start_x + 20, row2_y + sim_h - 35), "100% Instant Emotional Awe Hook in the Golden 3-Second Window", fill=(240, 245, 250))
    
    # Right Two Swatches: Radiant Gold & Radiant Plasma Burst
    draw_card(draw, start_x + (card_w + gap_x) * 2, row2_y, card_w, 240,
              (245, 158, 11), "RADIANT SUN GOLD", "#F59E0B", "Solar Dawn Rim Reflection on Prow Spires")
    draw_card(draw, start_x + (card_w + gap_x) * 3, row2_y, card_w, 240,
              (125, 211, 252), "PLASMA BURST GLOW", "#7DD3FC", "Antimatter High-Frequency Corona & Critical Metric Breakout")
              
    # Footer
    draw.text((start_x, height - margin - 35), "PHANTOM GRID AURELIAN FLEET SOVEREIGN TOKENS // APPROVED BY COMMANDER XIAOMI // ZERO RESIDUAL (0.00MB)", fill=(100, 116, 139))
    
    img.save(output_path, "PNG", optimize=True)
    print(f"[OK] Generated Aurelian Fleet Swatch Board: {output_path} ({width}x{height}, {os.path.getsize(output_path)} bytes)")

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "palette_swatch.png")
    generate_aurelian_swatch_board(out)
