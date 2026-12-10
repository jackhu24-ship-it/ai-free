import os
from PIL import Image, ImageDraw, ImageFont

def create_sylvan_swatch():
    width = 1920
    height = 1080
    
    # Colors
    bg_color = (250, 248, 245)      # #FAF8F5
    panel_bg = (240, 237, 230)      # #F0EDE6
    border_color = (180, 138, 78)   # #B48A4E (Champagne Brass)
    teal = (15, 118, 110)           # #0F766E
    brass = (180, 138, 78)          # #B48A4E
    emerald = (16, 185, 129)        # #10B981
    text_dark = (19, 78, 74)        # #134E4A
    text_muted = (87, 83, 78)       # #57534E
    
    img = Image.new("RGB", (width, height), bg_color)
    draw = ImageDraw.Draw(img)
    
    # Outer frame
    draw.rectangle([40, 40, width - 40, height - 40], outline=border_color, width=2)
    draw.rectangle([48, 48, width - 48, height - 48], outline=teal, width=1)
    
    # Header
    draw.text((80, 75), "PHANTOM GRID :: DESIGN SYSTEM SKELETON 04", fill=brass)
    draw.text((80, 105), "SYLVAN BIOSPHERE : 生態穹頂白綠金", fill=teal)
    draw.text((80, 150), "Bio-Tech / Organic Architecture / 50-25-20-5 Living Surface Color Matrix", fill=text_muted)
    
    # Color Distribution Bar (50% Ivory, 25% Teal, 20% Brass, 5% Emerald)
    bar_y = 210
    bar_h = 70
    bar_x = 80
    bar_w = width - 160
    
    w1 = int(bar_w * 0.50)
    w2 = int(bar_w * 0.25)
    w3 = int(bar_w * 0.20)
    w4 = bar_w - w1 - w2 - w3
    
    draw.rectangle([bar_x, bar_y, bar_x + w1, bar_y + bar_h], fill=(250, 248, 245), outline=border_color, width=2)
    draw.rectangle([bar_x + w1, bar_y, bar_x + w1 + w2, bar_y + bar_h], fill=teal)
    draw.rectangle([bar_x + w1 + w2, bar_y, bar_x + w1 + w2 + w3, bar_y + bar_h], fill=brass)
    draw.rectangle([bar_x + w1 + w2 + w3, bar_y, bar_x + bar_w, bar_y + bar_h], fill=emerald)
    
    # Labels for ratio bar
    draw.text((bar_x + 15, bar_y + 25), "50% Ivory Surface #FAF8F5", fill=text_dark)
    draw.text((bar_x + w1 + 15, bar_y + 25), "25% Deep Teal #0F766E", fill=(255, 255, 255))
    draw.text((bar_x + w1 + w2 + 15, bar_y + 25), "20% Champagne #B48A4E", fill=(255, 255, 255))
    draw.text((bar_x + w1 + w2 + w3 + 10, bar_y + 25), "5% Emerald", fill=(255, 255, 255))
    
    # 4 Detailed Swatch Cards
    cards = [
        {"title": "50% Ivory White Base", "hex": "#FAF8F5", "rgb": "250, 248, 245", "role": "Bio-Dome Shell & Cleanroom Surface", "color": (250, 248, 245), "border": border_color, "txt": text_dark},
        {"title": "25% Deep Emerald Teal", "hex": "#0F766E", "rgb": "15, 118, 110", "role": "Structural Arches & Pipeline Backbone", "color": teal, "border": teal, "txt": (255, 255, 255)},
        {"title": "20% Organic Champagne", "hex": "#B48A4E", "rgb": "180, 138, 78", "role": "Brass Valves & Nutritive Rings", "color": brass, "border": brass, "txt": (255, 255, 255)},
        {"title": "5% Bio-Luminescent", "hex": "#10B981", "rgb": "16, 185, 129", "role": "Oxygen Vent & Neural Synapse Glow", "color": emerald, "border": emerald, "txt": (255, 255, 255)}
    ]
    
    card_y = 330
    card_w = 405
    card_h = 320
    gap = 46
    
    for i, c in enumerate(cards):
        cx = 80 + i * (card_w + gap)
        # Card background panel
        draw.rectangle([cx, card_y, cx + card_w, card_y + card_h], fill=panel_bg, outline=border_color, width=1)
        # Swatch block
        draw.rectangle([cx + 15, card_y + 15, cx + card_w - 15, card_y + 170], fill=c["color"], outline=c["border"], width=2)
        # Labels
        draw.text((cx + 25, card_y + 185), c["title"], fill=text_dark)
        draw.text((cx + 25, card_y + 220), f"HEX : {c['hex']}", fill=teal)
        draw.text((cx + 25, card_y + 245), f"RGB : {c['rgb']}", fill=text_muted)
        draw.text((cx + 25, card_y + 275), c["role"], fill=text_muted)
        
    # Lower Section: Typography & Subtitle Invariant Showcase
    lower_y = 700
    lower_w = width - 160
    lower_h = 300
    
    # Left Box: Presentation Font Hierarchy
    box_w = (lower_w - 40) // 2
    draw.rectangle([80, lower_y, 80 + box_w, lower_y + lower_h], fill=panel_bg, outline=teal, width=1)
    draw.text((105, lower_y + 25), "PRESENTATION TYPOGRAPHY HIERARCHY", fill=brass)
    draw.text((105, lower_y + 70), "L1 FACTION : Cinzel / Cormorant Garamond 700", fill=teal)
    draw.text((105, lower_y + 100), "SYLVAN ARBORIS : BIOSPHERE DREADNOUGHT", fill=text_dark)
    draw.text((105, lower_y + 145), "L2 SECTION : Montserrat 600 / Nunito (All-Caps)", fill=brass)
    draw.text((105, lower_y + 175), "CLOSED-LOOP PHOTOSYNTHETIC OXYGENATION CHAMBER", fill=text_muted)
    draw.text((105, lower_y + 220), "L3 TELEMETRY : JetBrains Mono 400 (Engineering Data)", fill=teal)
    draw.text((105, lower_y + 250), "BIOMASS_DENSITY: 98.4% // CO2_ABSORPTION_RATE: 4.82 kMol/s", fill=text_dark)
    
    # Right Box: Subtitle Simulation
    rx = 80 + box_w + 40
    draw.rectangle([rx, lower_y, rx + box_w, lower_y + lower_h], fill=(20, 35, 30), outline=emerald, width=2)
    draw.text((rx + 25, lower_y + 25), "SHORT-FORM SUBTITLE & ORGANIC ACCENT SHOWCASE", fill=emerald)
    
    # Simulated mobile subtitle in dark bio-environment
    sub_text_1 = "Breathe in the new world,"
    sub_text_2 = "living architecture unveiled"
    
    # Drop shadow
    draw.text((rx + 52, lower_y + 112), sub_text_1, fill=(6, 78, 59))
    draw.text((rx + 52, lower_y + 162), sub_text_2, fill=(6, 78, 59))
    # Main White text
    draw.text((rx + 50, lower_y + 110), sub_text_1, fill=(255, 255, 255))
    draw.text((rx + 50, lower_y + 160), sub_text_2, fill=(255, 255, 255))
    
    draw.text((rx + 50, lower_y + 240), "Status: 6px Deep Emerald Stroke + Safe Zone Y: 68% - 78%", fill=emerald)
    
    output_path = os.path.join(os.path.dirname(__file__), "palette_swatch.png")
    img.save(output_path, "PNG")
    print(f"Saved: {output_path}")

if __name__ == "__main__":
    create_sylvan_swatch()
