import os
from PIL import Image, ImageDraw

def render_commercial_swatch():
    w, h = 1920, 1080
    bg_canvas = (248, 250, 252)  # #F8FAFC
    navy = (15, 23, 42)          # #0F172A
    gold = (180, 138, 78)        # #B48A4E
    obsidian = (17, 19, 24)      # #111318
    emerald = (15, 118, 110)     # #0F766E
    furnace = (234, 88, 12)      # #EA580C
    plasma = (56, 189, 248)      # #38BDF8
    card_bg = (255, 255, 255)
    border_col = (226, 232, 240)
    
    img = Image.new("RGB", (w, h), bg_canvas)
    draw = ImageDraw.Draw(img)
    
    # Border
    draw.rectangle([30, 30, w - 30, h - 30], outline=gold, width=2)
    draw.rectangle([38, 38, w - 38, h - 38], outline=navy, width=1)
    
    # Title
    draw.text((60, 60), "PHANTOM GRID :: COMMERCIAL 12-PAGE DECK PALETTE SYSTEM", fill=gold)
    draw.text((60, 90), "商業 12 頁簡報專用色板與明暗節奏調色盤", fill=navy)
    draw.text((60, 130), "75% 亮色高潔淨基底 (#F8FAFC / #F4F3EF) ✕ 25% 深色尊榮轉折與封底 (#111318)", fill=(100, 116, 139))
    
    # Rhythm Bar (12 Pages)
    bar_y = 175
    bar_h = 50
    pw = (w - 120) // 12
    
    page_modes = [
        (1, "P01 Cover", obsidian, (255, 255, 255)),
        (2, "P02 Pain", (244, 243, 239), navy),
        (3, "P03 Sol", (248, 250, 252), navy),
        (4, "P04 Feat", (248, 250, 252), navy),
        (5, "P05 Arch", (244, 243, 239), navy),
        (6, "P06 Demo", (248, 250, 252), navy),
        (7, "P07 Awe", obsidian, (255, 255, 255)),
        (8, "P08 Price", (248, 250, 252), navy),
        (9, "P09 TAM", (250, 248, 245), navy),
        (10, "P10 Comp", (244, 243, 239), navy),
        (11, "P11 Team", (248, 250, 252), navy),
        (12, "P12 CTA", obsidian, (255, 255, 255))
    ]
    
    for idx, (p_num, p_lbl, p_bg, p_txt) in enumerate(page_modes):
        px = 60 + idx * pw
        draw.rectangle([px, bar_y, px + pw - 4, bar_y + bar_h], fill=p_bg, outline=gold, width=1)
        draw.text((px + 10, bar_y + 15), p_lbl, fill=p_txt)
        
    # Main Cards
    cards = [
        {"title": "亮色主基底 (75% Pages)", "bg": card_bg, "border": border_col, "items": [
            ("畫布背景 (Ceramic)", "#F8FAFC", (248, 250, 252), navy),
            ("畫布背景 (Parchment)", "#F4F3EF", (244, 243, 239), navy),
            ("實心背板 (Opaque Card)", "#FFFFFF", (255, 255, 255), navy),
            ("主標題 (Deep Navy)", "#0F172A", navy, (255, 255, 255)),
            ("骨架金線 (Baroque Gold)", "#B48A4E", gold, (255, 255, 255)),
            ("增長高亮 (Emerald)", "#0F766E", emerald, (255, 255, 255)),
            ("警示痛點 (Furnace Orange)", "#EA580C", furnace, (255, 255, 255))
        ]},
        {"title": "深色轉折與封底 (25% Pages: P01, P07, P12)", "bg": (20, 24, 32), "border": gold, "items": [
            ("畫布背景 (Obsidian)", "#111318", obsidian, (255, 255, 255)),
            ("卡片容器 (Carbon Iron)", "#1E222B", (30, 34, 43), (255, 255, 255)),
            ("標題金框 (Champagne Gold)", "#C5A059", (197, 160, 89), (255, 255, 255)),
            ("高潮高亮 (Plasma Blue)", "#38BDF8", plasma, obsidian),
            ("純白標題 (Pure White)", "#F8FAFC", (248, 250, 252), obsidian)
        ]}
    ]
    
    card_w = (w - 140) // 2
    for c_idx, c in enumerate(cards):
        cx = 60 + c_idx * (card_w + 20)
        cy = 260
        ch = 760
        draw.rectangle([cx, cy, cx + card_w, cy + ch], fill=c["bg"], outline=c["border"], width=2)
        draw.text((cx + 25, cy + 25), c["title"], fill=gold if c_idx == 1 else navy)
        
        sw_y = cy + 70
        for lbl, hx, col, txt_c in c["items"]:
            draw.rectangle([cx + 25, sw_y, cx + card_w - 25, sw_y + 70], fill=col, outline=border_col if c_idx == 0 else gold, width=1)
            draw.text((cx + 40, sw_y + 12), lbl, fill=txt_c)
            draw.text((cx + 40, sw_y + 38), hx, fill=txt_c)
            sw_y += 85
            
    out_file = os.path.join(os.path.dirname(__file__), "commercial_12_swatch.png")
    img.save(out_file, "PNG")
    print(f"Commercial Swatch saved to: {out_file}")

def render_hackathon_swatch():
    w, h = 1920, 1080
    bg_canvas = (11, 14, 20)     # #0B0E14
    gold = (200, 157, 84)        # #C89D54
    card_surface = (22, 27, 38)  # #161B26
    border_col = (42, 50, 65)    # #2A3241
    red_alert = (220, 38, 38)    # #DC2626
    furnace = (234, 88, 12)      # #EA580C
    plasma = (56, 189, 248)      # #38BDF8
    emerald = (16, 185, 129)     # #10B981
    ion_white = (165, 243, 252)  # #A5F3FC
    
    img = Image.new("RGB", (w, h), bg_canvas)
    draw = ImageDraw.Draw(img)
    
    draw.rectangle([30, 30, w - 30, h - 30], outline=gold, width=2)
    draw.rectangle([38, 38, w - 38, h - 38], outline=plasma, width=1)
    
    draw.text((60, 60), "PHANTOM GRID :: DARK-OPS 10-PAGE HACKATHON PALETTE SYSTEM", fill=gold)
    draw.text((60, 90), "黑方 10 頁黑客松路演專用色板與三態功能高亮", fill=(248, 250, 252))
    draw.text((60, 130), "100% 全暗黑高對比模式 (Full Dark-Ops Mode) ✕ 賽博軍事實心防穿透背板 (#161B26)", fill=(148, 163, 184))
    
    # 10 Pages Layout
    bar_y = 175
    bar_h = 50
    pw = (w - 120) // 10
    
    h_pages = [
        (1, "P01 Cover", gold),
        (2, "P02 Problem", red_alert),
        (3, "P03 Solution", plasma),
        (4, "P04 Arch", plasma),
        (5, "P05 Kernel", furnace),
        (6, "P06 Live", emerald),
        (7, "P07 Bench", furnace),
        (8, "P08 Security", emerald),
        (9, "P09 Scale", gold),
        (10, "P10 Endgame", ion_white)
    ]
    for idx, (p_num, p_lbl, p_acc) in enumerate(h_pages):
        px = 60 + idx * pw
        draw.rectangle([px, bar_y, px + pw - 4, bar_y + bar_h], fill=card_surface, outline=p_acc, width=2)
        draw.text((px + 10, bar_y + 15), p_lbl, fill=p_acc)
        
    # Cards layout
    card_w = (w - 140) // 2
    cy = 260
    ch = 760
    
    # Left Card: Base & Structure
    draw.rectangle([60, cy, 60 + card_w, cy + ch], fill=card_surface, outline=gold, width=1)
    draw.text((85, cy + 25), "深空暗黑基底與防穿透背板 (Base & Surface)", fill=gold)
    
    base_items = [
        ("主畫布背景 (Void Black)", "#0B0E14", (11, 14, 20), (255, 255, 255)),
        ("架構畫布 (Obsidian Black)", "#111318", (17, 19, 24), (255, 255, 255)),
        ("終端實心背板 (Opaque Card)", "#161B26", card_surface, (255, 255, 255)),
        ("背板邊框 (Terminal Border)", "#2A3241", border_col, (255, 255, 255)),
        ("聖殿金裝甲線 (Temple Gold)", "#C89D54", gold, (11, 14, 20))
    ]
    sw_y = cy + 70
    for lbl, hx, col, tc in base_items:
        draw.rectangle([85, sw_y, 85 + card_w - 50, sw_y + 80], fill=col, outline=gold, width=1)
        draw.text((105, sw_y + 15), lbl, fill=tc)
        draw.text((105, sw_y + 45), hx, fill=tc)
        sw_y += 105
        
    # Right Card: Semantic Neon Accents
    rx = 80 + card_w
    draw.rectangle([rx, cy, rx + card_w, cy + ch], fill=(14, 18, 26), outline=plasma, width=1)
    draw.text((rx + 25, cy + 25), "三態語義高亮信號 (Semantic Neon Accents)", fill=plasma)
    
    neon_items = [
        ("痛點/紅隊警報 (Red-Team Alert)", "#DC2626", red_alert, (255, 255, 255), "P02 漏洞與延遲瓶頸紅框警報"),
        ("跑分/吞吐量 (Telemetry S-Bar)", "#EA580C", furnace, (255, 255, 255), "P05/P07 核心算子與極速戰力條"),
        ("核心引擎/Live (System Core)", "#38BDF8", plasma, (11, 14, 20), "P03/P04 離子推進冷藍架構節點"),
        ("零缺陷驗證 (Zero-Defect PASS)", "#10B981", emerald, (255, 255, 255), "P06/P08 實機綠色狀態燈與安全門禁"),
        ("離子冷藍白 (Ion Engine Glow)", "#A5F3FC", ion_white, (11, 14, 20), "P10 終局視覺與高對比 CTA")
    ]
    sw_y = cy + 70
    for lbl, hx, col, tc, desc in neon_items:
        draw.rectangle([rx + 25, sw_y, rx + card_w - 25, sw_y + 80], fill=col, outline=border_col, width=1)
        draw.text((rx + 40, sw_y + 12), lbl, fill=tc)
        draw.text((rx + 40, sw_y + 36), f"{hx}  ·  {desc}", fill=tc)
        sw_y += 105
        
    out_file = os.path.join(os.path.dirname(__file__), "hackathon_10_swatch.png")
    img.save(out_file, "PNG")
    print(f"Hackathon Swatch saved to: {out_file}")

if __name__ == "__main__":
    render_commercial_swatch()
    render_hackathon_swatch()
