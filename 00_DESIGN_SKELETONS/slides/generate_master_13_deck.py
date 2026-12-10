import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

def build_master_13_deck():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]
    
    # Common colors
    dark_bg = RGBColor(17, 19, 24)       # #111318
    card_bg = RGBColor(26, 30, 39)       # #1A1E27
    gold = RGBColor(197, 160, 89)        # #C5A059
    accent_orange = RGBColor(234, 88, 12)# #EA580C
    accent_cyan = RGBColor(56, 189, 248) # #38BDF8
    accent_emerald = RGBColor(16, 185, 129) # #10B981
    text_white = RGBColor(248, 250, 252) # #F8FAFC
    text_gray = RGBColor(156, 163, 175)  # #9CA3AF
    border_gold = RGBColor(197, 160, 89)
    
    def set_slide_background(slide, color):
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
        bg.fill.solid()
        bg.fill.fore_color.rgb = color
        bg.line.fill.background()
        return bg

    def add_header(slide, tag, title, subtitle):
        tb = slide.shapes.add_textbox(Inches(0.8), Inches(0.5), Inches(11.7), Inches(1.3))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        
        p0 = tf.paragraphs[0]
        p0.text = tag
        p0.font.size = Pt(11)
        p0.font.bold = True
        p0.font.color.rgb = gold
        
        p1 = tf.add_paragraph()
        p1.text = title
        p1.font.size = Pt(24)
        p1.font.bold = True
        p1.font.color.rgb = text_white
        p1.space_before = Pt(4)
        
        p2 = tf.add_paragraph()
        p2.text = subtitle
        p2.font.size = Pt(12)
        p2.font.color.rgb = text_gray
        p2.space_before = Pt(4)

    # ==========================================
    # SLIDE 1: Cover
    # ==========================================
    s1 = prs.slides.add_slide(blank_layout)
    set_slide_background(s1, dark_bg)
    
    # Outer frame
    frame = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(0.5), Inches(12.333), Inches(6.5))
    frame.fill.background()
    frame.line.color.rgb = gold
    frame.line.width = Pt(1.5)
    
    tb1 = s1.shapes.add_textbox(Inches(1.2), Inches(2.0), Inches(11.0), Inches(3.2))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    
    p = tf1.paragraphs[0]
    p.text = "PHANTOM GRID :: DESIGN SYSTEM SKELETON MASTER REPOSITORY"
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = gold
    
    p = tf1.add_paragraph()
    p.text = "五套戰艦視覺骨架 ✕ 簡報母片總庫"
    p.font.size = Pt(36)
    p.font.bold = True
    p.font.color.rgb = text_white
    p.space_before = Pt(12)
    
    p = tf1.add_paragraph()
    p.text = "FORGE_BLUEPRINT · CRIMSON_VOID · AURELIAN_FLEET · SYLVAN_BIOSPHERE · OBSIDIAN_PLASMA"
    p.font.size = Pt(14)
    p.font.color.rgb = accent_cyan
    p.space_before = Pt(14)
    
    p = tf1.add_paragraph()
    p.text = "設計體系版本 v2.0.0 · 參數化 Design Tokens · 13 頁完整版母片 · 四段式短影音高轉換閉環"
    p.font.size = Pt(12)
    p.font.color.rgb = text_gray
    p.space_before = Pt(10)

    # ==========================================
    # SLIDE 2: Philosophy & Grid
    # ==========================================
    s2 = prs.slides.add_slide(blank_layout)
    set_slide_background(s2, dark_bg)
    add_header(s2, "DESIGN TOKENS & PHILOSOPHY // 設計體系核心哲學", "黃金比例分佈法則與全鏈路解耦架構", "視覺骨架與內容解耦 · 模組化參數調用 · 直式海報與 16:9 簡報無損映射")
    
    cards_data_s2 = [
        ("60-20-15-5 / 55-25-15-5", "色彩比例分配硬律", "主背景佔 55%~60%，主陣營色佔 20%~25%，輔助金屬佔 15%~20%，高飽和強調色嚴格限制在 5%，消滅色彩雜亂與視覺疲勞。"),
        ("視覺與內容解耦", "Design Tokens 單一真理源", "色彩、字體、排版邊界透過 palette.json 與 typography.json 統一參數化管理，新專案與賽事一鍵切換陣營骨架。"),
        ("雙軌視覺映射", "直式海報 ✕ 橫向簡報", "完美兼顧 9:16 直式手機端短影音/圖鑑（1440x2560）與 16:9 大螢幕投融資 Pitch Deck，跨維度自適應渲染。")
    ]
    for idx, (title, sub, body) in enumerate(cards_data_s2):
        bx = Inches(0.8 + idx * 4.0)
        box = s2.shapes.add_shape(MSO_SHAPE.RECTANGLE, bx, Inches(2.2), Inches(3.7), Inches(4.5))
        box.fill.solid()
        box.fill.fore_color.rgb = card_bg
        box.line.color.rgb = gold
        box.line.width = Pt(1)
        
        tb = s2.shapes.add_textbox(bx + Inches(0.25), Inches(2.4), Inches(3.2), Inches(4.0))
        tf = tb.text_frame
        tf.word_wrap = True
        
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(18)
        p.font.bold = True
        p.font.color.rgb = gold
        
        p = tf.add_paragraph()
        p.text = sub
        p.font.size = Pt(12)
        p.font.bold = True
        p.font.color.rgb = text_white
        p.space_before = Pt(8)
        
        p = tf.add_paragraph()
        p.text = body
        p.font.size = Pt(11)
        p.font.color.rgb = text_gray
        p.space_before = Pt(14)

    # ==========================================
    # SLIDE 3: Theme 01 - FORGE_BLUEPRINT
    # ==========================================
    s3 = prs.slides.add_slide(blank_layout)
    set_slide_background(s3, dark_bg)
    add_header(s3, "THEME 01 // 視覺骨架一號", "01_FORGE_BLUEPRINT : 工程藍圖灰橘", "定位：R&D / Technical Spec · 比例：60% 羊皮白 · 20% 槍鐵灰 · 15% 帝國黃銅 · 5% 熔爐熾橘")
    
    # Left info
    box_l = s3.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(2.2), Inches(6.5), Inches(4.5))
    box_l.fill.solid()
    box_l.fill.fore_color.rgb = card_bg
    box_l.line.color.rgb = accent_orange
    
    tb = s3.shapes.add_textbox(Inches(1.1), Inches(2.4), Inches(5.9), Inches(4.0))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "【核心特徵與美學語言】"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = accent_orange
    
    bullets = [
        "基底色：羊皮白 (#F4F3EF) 搭配高精工程藍圖網格底紋。",
        "主結構：槍鐵灰 (#1F2428) 鑄造厚重裝甲與蒸氣煙囪。",
        "裝飾面：黃銅金 (#B45309) 打造陣營徽章、撞角與主砲鑲邊。",
        "信號點：熔爐熾橘 (#EA580C) 點亮動力爐排氣口與高壓警告燈。",
        "字體搭配：Cinzel (古羅馬襯線標題) + DIN 1451 (幾何副標) + JetBrains Mono (數據)。",
        "核心場景：技術架構白皮書、硬體規格書、工程研發報告、CAD 圖紙排版。"
    ]
    for b in bullets:
        p = tf.add_paragraph()
        p.text = "• " + b
        p.font.size = Pt(11)
        p.font.color.rgb = text_white
        p.space_before = Pt(8)
        
    # Right Swatches
    swatches_s3 = [
        ("Background 60%", "#F4F3EF", RGBColor(244, 243, 239), text_gray),
        ("Primary 20%", "#1F2428", RGBColor(31, 36, 40), text_white),
        ("Secondary 15%", "#B45309", RGBColor(180, 83, 9), text_white),
        ("Accent 5%", "#EA580C", RGBColor(234, 88, 12), text_white)
    ]
    for idx, (lbl, hx, col, tc) in enumerate(swatches_s3):
        sy = Inches(2.2 + idx * 1.15)
        sw = s3.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(7.6), sy, Inches(4.9), Inches(0.95))
        sw.fill.solid()
        sw.fill.fore_color.rgb = col
        sw.line.color.rgb = gold
        sw.line.width = Pt(1)
        
        tb = s3.shapes.add_textbox(Inches(7.8), sy + Inches(0.15), Inches(4.5), Inches(0.6))
        tf = tb.text_frame
        p = tf.paragraphs[0]
        p.text = f"{lbl} : {hx}"
        p.font.size = Pt(13)
        p.font.bold = True
        p.font.color.rgb = tc

    # ==========================================
    # SLIDE 4: Theme 02 - CRIMSON_VOID
    # ==========================================
    s4 = prs.slides.add_slide(blank_layout)
    set_slide_background(s4, dark_bg)
    add_header(s4, "THEME 02 // 視覺骨架二號", "02_CRIMSON_VOID : 深空血紅黑金", "定位：Combat / Dark Mode · 比例：55% 虛無黑 · 25% 帝國血紅 · 15% 輝煌聖殿金 · 5% 離子藍白")
    
    box_l = s4.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(2.2), Inches(6.5), Inches(4.5))
    box_l.fill.solid()
    box_l.fill.fore_color.rgb = card_bg
    box_l.line.color.rgb = RGBColor(139, 30, 36)
    
    tb = s4.shapes.add_textbox(Inches(1.1), Inches(2.4), Inches(5.9), Inches(4.0))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "【核心特徵與美學語言】"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = RGBColor(220, 38, 38)
    
    bullets = [
        "基底色：深空虛無黑 (#0B0E14) 與幽暗宇宙迷霧背景融為一體。",
        "主結構：帝國血紅裝甲 (#8B1E24) 與巨大太陽翼展開，侵略感十足。",
        "裝飾面：輝煌聖殿金 (#C89D54) 打造艦首骷髏浮雕、尖刺衝角與舷側砲座。",
        "推進光：離子推進冷藍白 (#A5F3FC) 在深空逆光中形成冷熱強烈對比。",
        "短影音動態字幕：純白字體 + 6~8px 純黑外描邊，下 1/3 安全避障區。",
        "核心場景：痛點突破、紅隊攻防、高張力競品攻防、短影音爆款吸睛開局。"
    ]
    for b in bullets:
        p = tf.add_paragraph()
        p.text = "• " + b
        p.font.size = Pt(11)
        p.font.color.rgb = text_white
        p.space_before = Pt(8)
        
    swatches_s4 = [
        ("Background 55%", "#0B0E14", RGBColor(11, 14, 20), text_white),
        ("Primary 25%", "#8B1E24", RGBColor(139, 30, 36), text_white),
        ("Secondary 15%", "#C89D54", RGBColor(200, 157, 84), text_white),
        ("Accent 5%", "#A5F3FC", RGBColor(165, 243, 252), RGBColor(11, 14, 20))
    ]
    for idx, (lbl, hx, col, tc) in enumerate(swatches_s4):
        sy = Inches(2.2 + idx * 1.15)
        sw = s4.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(7.6), sy, Inches(4.9), Inches(0.95))
        sw.fill.solid()
        sw.fill.fore_color.rgb = col
        sw.line.color.rgb = gold
        sw.line.width = Pt(1)
        
        tb = s4.shapes.add_textbox(Inches(7.8), sy + Inches(0.15), Inches(4.5), Inches(0.6))
        tf = tb.text_frame
        p = tf.paragraphs[0]
        p.text = f"{lbl} : {hx}"
        p.font.size = Pt(13)
        p.font.bold = True
        p.font.color.rgb = tc

    # ==========================================
    # SLIDE 5: Theme 03 - AURELIAN_FLEET
    # ==========================================
    s5 = prs.slides.add_slide(blank_layout)
    set_slide_background(s5, dark_bg)
    add_header(s5, "THEME 03 // 視覺骨架三號", "03_AURELIAN_FLEET : 聖殿白金海軍藍", "定位：Flagship / High-Command · 比例：50% 陶瓷白 · 25% 皇家巴洛克金 · 20% 深空海軍藍 · 5% 反物質藍")
    
    box_l = s5.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(2.2), Inches(6.5), Inches(4.5))
    box_l.fill.solid()
    box_l.fill.fore_color.rgb = card_bg
    box_l.line.color.rgb = gold
    
    tb = s5.shapes.add_textbox(Inches(1.1), Inches(2.4), Inches(5.9), Inches(4.0))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "【核心特徵與美學語言】"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = gold
    
    bullets = [
        "基底色：聖殿陶瓷白 (#F8FAFC) 與晨曦逆光雲海融合，聖潔宏大。",
        "裝甲面：深空海軍藍 (#0F172A) 作為深層陰影艙體，襯托白金層次。",
        "浮雕金：皇家巴洛克金 (#D97706) 覆蓋雙頭鷹高塔、三層舷側電漿巨砲。",
        "核心槽：反物質離子藍 (#38BDF8) 環繞太陽輪能量核心散發神聖光芒。",
        "構圖鐵律：正面中軸中景對稱、行星邊緣晨曦散射光、勢不可擋壓迫感。",
        "核心場景：年度旗艦產品發布、核心技術壁壘展示、頂級機構合作提案。"
    ]
    for b in bullets:
        p = tf.add_paragraph()
        p.text = "• " + b
        p.font.size = Pt(11)
        p.font.color.rgb = text_white
        p.space_before = Pt(8)
        
    swatches_s5 = [
        ("Background 50%", "#F8FAFC", RGBColor(248, 250, 252), RGBColor(15, 23, 42)),
        ("Primary 25%", "#D97706", RGBColor(217, 119, 6), text_white),
        ("Secondary 20%", "#0F172A", RGBColor(15, 23, 42), text_white),
        ("Accent 5%", "#38BDF8", RGBColor(56, 189, 248), RGBColor(15, 23, 42))
    ]
    for idx, (lbl, hx, col, tc) in enumerate(swatches_s5):
        sy = Inches(2.2 + idx * 1.15)
        sw = s5.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(7.6), sy, Inches(4.9), Inches(0.95))
        sw.fill.solid()
        sw.fill.fore_color.rgb = col
        sw.line.color.rgb = gold
        sw.line.width = Pt(1)
        
        tb = s5.shapes.add_textbox(Inches(7.8), sy + Inches(0.15), Inches(4.5), Inches(0.6))
        tf = tb.text_frame
        p = tf.paragraphs[0]
        p.text = f"{lbl} : {hx}"
        p.font.size = Pt(13)
        p.font.bold = True
        p.font.color.rgb = tc

    # ==========================================
    # SLIDE 6: Theme 04 - SYLVAN_BIOSPHERE
    # ==========================================
    s6 = prs.slides.add_slide(blank_layout)
    set_slide_background(s6, dark_bg)
    add_header(s6, "THEME 04 // 視覺骨架四號", "04_SYLVAN_BIOSPHERE : 生態穹頂白綠金", "定位：Bio-Tech / Organic · 比例：50% 象牙白 · 25% 祖母綠結構 · 20% 生態香檳金 · 5% 螢光翠綠")
    
    box_l = s6.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(2.2), Inches(6.5), Inches(4.5))
    box_l.fill.solid()
    box_l.fill.fore_color.rgb = card_bg
    box_l.line.color.rgb = accent_emerald
    
    tb = s6.shapes.add_textbox(Inches(1.1), Inches(2.4), Inches(5.9), Inches(4.0))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "【核心特徵與美學語言】"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = accent_emerald
    
    bullets = [
        "基底色：象牙白活體裝甲 (#FAF8F5) 呈現無菌高科技與生物親和感。",
        "主結構：深翡翠祖母綠 (#0F766E) 構成巨大穹頂梁架與葉綠素循環艙體。",
        "管道面：生態香檳黃銅 (#B48A4E) 輸送高濃度營養液與水耕微循環閥門。",
        "信號槽：生物螢光翠綠 (#10B981) 標示高濃度氧氣排氣孔與神經突觸點。",
        "構圖特徵：半透明透光生物穹頂、內部生機盎然植被、蔚藍行星軌道背景。",
        "核心場景：永續能源、碳中和倡議、生醫健康、生態系統循環與綠色金融。"
    ]
    for b in bullets:
        p = tf.add_paragraph()
        p.text = "• " + b
        p.font.size = Pt(11)
        p.font.color.rgb = text_white
        p.space_before = Pt(8)
        
    swatches_s6 = [
        ("Background 50%", "#FAF8F5", RGBColor(250, 248, 245), RGBColor(19, 78, 74)),
        ("Primary 25%", "#0F766E", RGBColor(15, 118, 110), text_white),
        ("Secondary 20%", "#B48A4E", RGBColor(180, 138, 78), text_white),
        ("Accent 5%", "#10B981", RGBColor(16, 185, 129), text_white)
    ]
    for idx, (lbl, hx, col, tc) in enumerate(swatches_s6):
        sy = Inches(2.2 + idx * 1.15)
        sw = s6.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(7.6), sy, Inches(4.9), Inches(0.95))
        sw.fill.solid()
        sw.fill.fore_color.rgb = col
        sw.line.color.rgb = gold
        sw.line.width = Pt(1)
        
        tb = s6.shapes.add_textbox(Inches(7.8), sy + Inches(0.15), Inches(4.5), Inches(0.6))
        tf = tb.text_frame
        p = tf.paragraphs[0]
        p.text = f"{lbl} : {hx}"
        p.font.size = Pt(13)
        p.font.bold = True
        p.font.color.rgb = tc

    # ==========================================
    # SLIDE 7: Theme 05 - OBSIDIAN_PLASMA
    # ==========================================
    s7 = prs.slides.add_slide(blank_layout)
    set_slide_background(s7, dark_bg)
    add_header(s7, "THEME 05 // 視覺骨架五號", "05_OBSIDIAN_PLASMA : 黑曜金電漿版", "定位：Luxury / Brand Reveal · 比例：55% 黑曜石黑 · 25% 皇家香檳金 · 15% 碳化裝甲 · 5% 裂隙電漿藍")
    
    box_l = s7.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(2.2), Inches(6.5), Inches(4.5))
    box_l.fill.solid()
    box_l.fill.fore_color.rgb = card_bg
    box_l.line.color.rgb = gold
    
    tb = s7.shapes.add_textbox(Inches(1.1), Inches(2.4), Inches(5.9), Inches(4.0))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "【核心特徵與美學語言】"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = gold
    
    bullets = [
        "基底色：暗夜黑曜石 (#111318) 消光金屬質感，深邃神聖。",
        "裝甲面：碳化裝甲鐵灰 (#2A2F3A) 與高溫防熱鰭片構成防護裝甲。",
        "浮雕金：皇家香檳金 (#C5A059) 細緻勾勒流線型艦身與羽翼裝甲鰭。",
        "能量槽：裂隙電漿藍 (#60A5FA) 自艦首縱深縫隙中迸發出高溫電漿光暈。",
        "構圖特徵：前下方仰角迫近透視、對稱羽翼展開、神明降臨體量感。",
        "核心場景：頂級品牌揭曉、奢華旗艦亮相、商業短影音終局轉換 CTA 幀。"
    ]
    for b in bullets:
        p = tf.add_paragraph()
        p.text = "• " + b
        p.font.size = Pt(11)
        p.font.color.rgb = text_white
        p.space_before = Pt(8)
        
    swatches_s7 = [
        ("Background 55%", "#111318", RGBColor(17, 19, 24), text_white),
        ("Primary 25%", "#C5A059", RGBColor(197, 160, 89), text_white),
        ("Secondary 15%", "#2A2F3A", RGBColor(42, 47, 58), text_white),
        ("Accent 5%", "#60A5FA", RGBColor(96, 165, 250), RGBColor(17, 19, 24))
    ]
    for idx, (lbl, hx, col, tc) in enumerate(swatches_s7):
        sy = Inches(2.2 + idx * 1.15)
        sw = s7.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(7.6), sy, Inches(4.9), Inches(0.95))
        sw.fill.solid()
        sw.fill.fore_color.rgb = col
        sw.line.color.rgb = gold
        sw.line.width = Pt(1)
        
        tb = s7.shapes.add_textbox(Inches(7.8), sy + Inches(0.15), Inches(4.5), Inches(0.6))
        tf = tb.text_frame
        p = tf.paragraphs[0]
        p.text = f"{lbl} : {hx}"
        p.font.size = Pt(13)
        p.font.bold = True
        p.font.color.rgb = tc

    # ==========================================
    # SLIDE 8: Typography Hierarchy
    # ==========================================
    s8 = prs.slides.add_slide(blank_layout)
    set_slide_background(s8, dark_bg)
    add_header(s8, "TYPOGRAPHY HIERARCHY // 字體層級標準庫", "三階工業級排版字體與中英雙軌配對", "Cinzel 古典襯線 ✕ DIN 幾何無襯線 ✕ JetBrains Mono CAD 等寬")
    
    typo_cards = [
        ("L1 陣營主標題 (Faction Title)", "Cinzel / Trajan Pro / 思源宋體 Heavy", "字級 32pt ~ 42pt · 全大寫 · 0.05em 字距", "應用於簡報封面大標題、戰艦等級標籤 (FORGE, BASTION-CLASS, AURELIAN)，彰顯帝國歷史厚重感與最高權威。"),
        ("L2 章節與導航標籤 (Section Label)", "DIN 1451 / Montserrat / 台北黑體 Bold", "字級 16pt ~ 22pt · 全大寫 · 0.15em 寬字距", "應用於數據面板標籤、章節分頁欄位、次級導航，字形堅挺飽滿，保證遠距離投影一眼辨識。"),
        ("L3 技術參數與數據 (Spec & Telemetry)", "Share Tech Mono / JetBrains Mono / Consolas", "字級 11pt ~ 14pt · 等寬對齊 · 0.08em 字距", "應用於 CAD 尺寸標註、十六進位代碼、功率遙測數值，嚴格保證小數點縱向對齊，杜絕字寬抖動。")
    ]
    for idx, (t1, t2, t3, t4) in enumerate(typo_cards):
        by = Inches(2.2 + idx * 1.5)
        box = s8.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), by, Inches(11.733), Inches(1.3))
        box.fill.solid()
        box.fill.fore_color.rgb = card_bg
        box.line.color.rgb = gold
        box.line.width = Pt(1)
        
        tb = s8.shapes.add_textbox(Inches(1.1), by + Inches(0.12), Inches(11.1), Inches(1.05))
        tf = tb.text_frame
        tf.word_wrap = True
        
        p = tf.paragraphs[0]
        p.text = f"{t1}  ·  {t2}"
        p.font.size = Pt(15)
        p.font.bold = True
        p.font.color.rgb = gold
        
        p = tf.add_paragraph()
        p.text = f"{t3}  |  {t4}"
        p.font.size = Pt(11)
        p.font.color.rgb = text_white
        p.space_before = Pt(4)

    # ==========================================
    # SLIDE 9: Subtitle Invariant
    # ==========================================
    s9 = prs.slides.add_slide(blank_layout)
    set_slide_background(s9, dark_bg)
    add_header(s9, "SHORT-FORM SUBTITLE INVARIANT // 短影音字幕硬律", "下 1/3 安全避障區與三重防雜訊外描邊天條", "圓潤幾何粗體 ✕ 6~8px 純黑外描邊 ✕ 0px 4px 12px 柔和投影 ✕ 100% 防雜訊穿透")
    
    # Left: Rules
    box_l = s9.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(2.2), Inches(6.0), Inches(4.5))
    box_l.fill.solid()
    box_l.fill.fore_color.rgb = card_bg
    box_l.line.color.rgb = gold
    
    tb = s9.shapes.add_textbox(Inches(1.0), Inches(2.4), Inches(5.6), Inches(4.0))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "【短影音動態字幕四大剛性標準】"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = gold
    
    sub_rules = [
        "字體選型：Montserrat ExtraBold / Nunito Black / 台北黑體 ExtraBold。",
        "純白本體：文字填色一律使用純白 (#FFFFFF)，最大化高動態光學反差。",
        "純黑重描邊：6px ~ 8px 純黑描邊 (#000000)，壓制金屬紋理與烈焰背景。",
        "深色柔和陰影：0px 4px 12px rgba(0,0,0,0.85)，營造懸浮三維層次感。",
        "下 1/3 避障區：垂直座標鎖死在 Y = 68% ~ 78%，遠離頂部與底部遮擋。",
        "換行與字數限制：單行不超過 4 個英文單詞，最多 3 行，動態逐句點亮。"
    ]
    for r in sub_rules:
        p = tf.add_paragraph()
        p.text = "• " + r
        p.font.size = Pt(11)
        p.font.color.rgb = text_white
        p.space_before = Pt(8)
        
    # Right: Visual simulation box
    box_r = s9.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(7.2), Inches(2.2), Inches(5.333), Inches(4.5))
    box_r.fill.solid()
    box_r.fill.fore_color.rgb = RGBColor(8, 10, 15)
    box_r.line.color.rgb = accent_cyan
    
    tb = s9.shapes.add_textbox(Inches(7.5), Inches(2.5), Inches(4.7), Inches(3.8))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "MOBILE SCREEN SIMULATION (9:16)"
    p.font.size = Pt(12)
    p.font.bold = True
    p.font.color.rgb = accent_cyan
    
    p = tf.add_paragraph()
    p.text = "[Upper 68% Area] Full-Screen Cinematic Warship Render\n(High-angle dive / Rim lighting / Particle explosions)"
    p.font.size = Pt(11)
    p.font.color.rgb = text_gray
    p.space_before = Pt(14)
    
    p = tf.add_paragraph()
    p.text = "This thing looks\nabsolutely unstoppable"
    p.font.size = Pt(22)
    p.font.bold = True
    p.font.color.rgb = text_white
    p.alignment = PP_ALIGN.CENTER
    p.space_before = Pt(28)
    
    p = tf.add_paragraph()
    p.text = "▲ Y: 68% ~ 78% Safe Subtitle Zone (White + 8px Black Stroke) ▲\n[Bottom 22% Area] UI Safe Zone (Username / Sound / Captions)"
    p.font.size = Pt(10)
    p.font.color.rgb = gold
    p.alignment = PP_ALIGN.CENTER
    p.space_before = Pt(28)

    # ==========================================
    # SLIDE 10: AI Prompt Formula
    # ==========================================
    s10 = prs.slides.add_slide(blank_layout)
    set_slide_background(s10, dark_bg)
    add_header(s10, "PROMPT FORMULA // AI 生圖提示詞工業化公式", "結構化五階生圖提示詞工程規範", "核心格式詞 ✕ 視覺排版 ✕ 題材風格 ✕ 光影渲染 ✕ 負向排雷標籤")
    
    prompt_boxes = [
        ("Phase 1: 格式與構圖 (Format & Layout)", "concept art sheet, orthographic views, side view, top view, detail callouts, infographic layout, 3/4 hero angle in center, technical blueprint background"),
        ("Phase 2: 陣營風格與材質 (Faction Aesthetics)", "[Ship Name], [steampunk gothic / baroque cathedral / organic biosphere / obsidian plasma], [armor materials], glowing vents, hyper-detailed"),
        ("Phase 3: 光影氛圍與相機 (Lighting & Camera)", "cinematic studio lighting, rim light against orbital dawn, ACES filmic color space, octree depth, 8k resolution, Unreal Engine 5 render"),
        ("Phase 4: 負向排雷 (Negative Prompt)", "blurry, low quality, distorted geometry, overlapping text, illegible scribbles, out of frame, watermark, amateur drawing")
    ]
    for idx, (p_title, p_body) in enumerate(prompt_boxes):
        by = Inches(2.2 + idx * 1.15)
        box = s10.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), by, Inches(11.733), Inches(0.95))
        box.fill.solid()
        box.fill.fore_color.rgb = card_bg
        box.line.color.rgb = gold
        box.line.width = Pt(1)
        
        tb = s10.shapes.add_textbox(Inches(1.0), by + Inches(0.12), Inches(11.3), Inches(0.7))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = p_title
        p.font.size = Pt(13)
        p.font.bold = True
        p.font.color.rgb = gold
        
        p = tf.add_paragraph()
        p.text = p_body
        p.font.size = Pt(11)
        p.font.color.rgb = text_white
        p.space_before = Pt(3)

    # ==========================================
    # SLIDE 11: Feature Focus - Theme 05 Obsidian Plasma
    # ==========================================
    s11 = prs.slides.add_slide(blank_layout)
    set_slide_background(s11, dark_bg)
    add_header(s11, "FEATURE FOCUS // 第十一頁特寫：黑曜金電漿版", "05_OBSIDIAN_PLASMA : 頂級奢華旗艦與仰角迫近透視", "神明降臨體量感 · 翼狀裝甲鰭 · 縱向電漿裂隙槽 · 品牌揭曉收尾幀專屬骨架")
    
    box_l = s11.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(2.2), Inches(6.5), Inches(4.5))
    box_l.fill.solid()
    box_l.fill.fore_color.rgb = card_bg
    box_l.line.color.rgb = gold
    
    tb = s11.shapes.add_textbox(Inches(1.1), Inches(2.4), Inches(5.9), Inches(4.0))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "【05_OBSIDIAN_PLASMA 核心設計細節】"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = gold
    
    bullets = [
        "仰角迫近構圖：鏡頭置於戰艦前下方仰視，突破直式畫幅上下邊界。",
        "黑曜石流線裝甲：消光黑曜石 (#111318) 吸收深空微光，高貴內斂。",
        "對稱羽翼裝甲鰭：兩側如天使或神祇般層疊展開的羽翼結構，體量龐大。",
        "藍紫裂隙電漿槽：艦首中央裂開的電漿核心槽 (#60A5FA) 散發高熱能量。",
        "品牌轉化收尾文案：That's the reason I got hooked on [品牌/產品名稱]。",
        "商業定位：專為高端科技發布、融資路演閉幕與短影音轉換 CTA 所打造。"
    ]
    for b in bullets:
        p = tf.add_paragraph()
        p.text = "• " + b
        p.font.size = Pt(11)
        p.font.color.rgb = text_white
        p.space_before = Pt(8)
        
    box_r = s11.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(7.6), Inches(2.2), Inches(4.933), Inches(4.5))
    box_r.fill.solid()
    box_r.fill.fore_color.rgb = RGBColor(15, 17, 22)
    box_r.line.color.rgb = RGBColor(96, 165, 250)
    
    tb = s11.shapes.add_textbox(Inches(7.9), Inches(2.5), Inches(4.3), Inches(3.8))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "CTA BRAND REVEAL FRAME SPEC"
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = RGBColor(96, 165, 250)
    
    p = tf.add_paragraph()
    p.text = "• 3-Line Centered Subtitle Format\n• Highlight Keyword : Electric Cyan (#60A5FA)\n• Drop Shadow : 0px 4px 16px rgba(0,0,0,0.9)\n• Bottom 22% Navigation Margin Preserved"
    p.font.size = Pt(11)
    p.font.color.rgb = text_gray
    p.space_before = Pt(12)
    
    p = tf.add_paragraph()
    p.text = "That's the reason\nI got hooked on\n[Galactic Frontier]"
    p.font.size = Pt(20)
    p.font.bold = True
    p.font.color.rgb = text_white
    p.alignment = PP_ALIGN.CENTER
    p.space_before = Pt(24)

    # ==========================================
    # SLIDE 12: 4-Stage Viral Script Funnel
    # ==========================================
    s12 = prs.slides.add_slide(blank_layout)
    set_slide_background(s12, dark_bg)
    add_header(s12, "CONVERSION FUNNEL // 第十二頁：四段式短影音腳本轉換閉環", "12 秒短影音注意力捕捉與商業轉化全鏈路", "好奇誘因 (0~2.5s) ➔ 規模鋪陳 (2.5~5.5s) ➔ 情緒高點 (5.5~8.5s) ➔ 品牌揭曉 CTA (8.5~12s)")
    
    funnel_stages = [
        ("階段一：好奇誘因 (Hook)", "0.0s ~ 2.5s", "Scan new sectors, grab resources.", "02_CRIMSON_VOID 血紅衝角戰艦突破深空逼近，電漿推進光爆發，展現極限視覺衝擊。"),
        ("階段二：規模鋪陳 (Scale)", "2.5s ~ 5.5s", "...massive space battles everywhere.", "白金巡洋艦隊於大氣層邊界雷射交火，護衛艦伴隨躍遷，展現史詩級世界觀體量。"),
        ("階段三：情緒高點 (Awe)", "5.5s ~ 8.5s", "This thing looks absolutely unstoppable!", "03_AURELIAN_FLEET 聖殿旗艦正面逆光迫近，重砲齊射，第一人稱直覺讚嘆引發共鳴。"),
        ("階段四：品牌揭曉 (CTA)", "8.5s ~ 12.0s", "That's the reason I got hooked on [BRAND].", "05_OBSIDIAN_PLASMA 黑曜金羽翼裝甲仰角迫近，電漿槽綻放，個人證言促成點擊轉化。")
    ]
    for idx, (f_title, f_time, f_script, f_desc) in enumerate(funnel_stages):
        bx = Inches(0.8 + idx * 3.0)
        box = s12.shapes.add_shape(MSO_SHAPE.RECTANGLE, bx, Inches(2.2), Inches(2.75), Inches(4.5))
        box.fill.solid()
        box.fill.fore_color.rgb = card_bg
        box.line.color.rgb = gold
        box.line.width = Pt(1)
        
        tb = s12.shapes.add_textbox(bx + Inches(0.15), Inches(2.35), Inches(2.45), Inches(4.1))
        tf = tb.text_frame
        tf.word_wrap = True
        
        p = tf.paragraphs[0]
        p.text = f_title
        p.font.size = Pt(13)
        p.font.bold = True
        p.font.color.rgb = gold
        
        p = tf.add_paragraph()
        p.text = f_time
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = accent_cyan
        p.space_before = Pt(4)
        
        p = tf.add_paragraph()
        p.text = f'"{f_script}"'
        p.font.size = Pt(12)
        p.font.bold = True
        p.font.color.rgb = text_white
        p.space_before = Pt(8)
        
        p = tf.add_paragraph()
        p.text = f_desc
        p.font.size = Pt(10)
        p.font.color.rgb = text_gray
        p.space_before = Pt(10)

    # ==========================================
    # SLIDE 13: Master Comparison Matrix
    # ==========================================
    s13 = prs.slides.add_slide(blank_layout)
    set_slide_background(s13, dark_bg)
    add_header(s13, "MASTER MATRIX // 第十三頁：五套戰艦簡報模板骨架總覽對照表", "全域五大視覺主題色彩、比例與場景橫向對照矩陣", "技術白皮書 · 競品攻防 · 年度旗艦 · 生態綠能 · 品牌揭曉 CTA")
    
    # Table shape
    rows = 6
    cols = 5
    left = Inches(0.8)
    top = Inches(2.2)
    width = Inches(11.733)
    height = Inches(4.5)
    
    table_shape = s13.shapes.add_table(rows, cols, left, top, width, height)
    table = table_shape.table
    table.columns[0].width = Inches(1.8) # ID & Name
    table.columns[1].width = Inches(2.4) # Theme Key
    table.columns[2].width = Inches(2.5) # Color Ratios
    table.columns[3].width = Inches(2.2) # Typography
    table.columns[4].width = Inches(2.833) # Applications
    
    headers = ["骨架代號", "視覺基調", "核心色彩比例", "字體搭配規範", "核心適用場景"]
    for c_idx, h in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = RGBColor(30, 35, 45)
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.size = Pt(12)
        p.font.bold = True
        p.font.color.rgb = gold
        p.alignment = PP_ALIGN.CENTER
        
    matrix_rows = [
        ("01_FORGE", "工程藍圖灰橘\n(Light Mode)", "60% 羊皮白 (#F4F3EF)\n20% 槍鐵灰 / 15% 黃銅\n5% 熔爐熾橘 (#EA580C)", "Cinzel (古典襯線)\nDIN 1451 (幾何)\nJetBrains Mono", "技術架構白皮書\n硬體規格書\n工程研發報告"),
        ("02_CRIMSON", "深空血紅黑金\n(Dark Mode)", "55% 虛無黑 (#0B0E14)\n25% 血紅 / 15% 聖殿金\n5% 離子藍白 (#A5F3FC)", "Montserrat Bold\n8px 純黑外描邊\n下 1/3 安全避障區", "痛點突破、紅隊攻防\n高張力競品簡報\n短影音爆款開局"),
        ("03_AURELIAN", "聖殿白金海軍藍\n(Flagship)", "50% 陶瓷白 (#F8FAFC)\n25% 皇家金 / 20% 海軍藍\n5% 反物質藍 (#38BDF8)", "皇室巴洛克襯線\n10大高潮讚嘆句型庫\n正面中軸莊嚴對稱", "年度旗艦產品發布\n核心技術壁壘展示\n跨國機構頂級合作"),
        ("04_SYLVAN", "生態穹頂白綠金\n(Bio-Tech)", "50% 象牙白 (#FAF8F5)\n25% 祖母綠 / 20% 香檳金\n5% 螢光翠綠 (#10B981)", "Cormorant Garamond\nMontserrat 幾何\n生命遙測數據等寬", "永續能源、碳中和倡議\n生醫健康、生態系統\n自然人文與綠色金融"),
        ("05_OBSIDIAN", "黑曜金電漿版\n(Luxury CTA)", "55% 黑曜石 (#111318)\n25% 香檳金 / 15% 碳灰\n5% 電漿藍 (#60A5FA)", "三行置中品牌字幕\n四段式轉換漏斗\n前下方仰角迫近", "頂級品牌揭曉亮相\n高階商業合作提案\n短影音最終行動呼籲 (CTA)")
    ]
    
    for r_idx, r_data in enumerate(matrix_rows):
        for c_idx, val in enumerate(r_data):
            cell = table.cell(r_idx + 1, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = card_bg if (r_idx % 2 == 0) else RGBColor(20, 24, 32)
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.size = Pt(10)
            p.font.color.rgb = text_white
            p.alignment = PP_ALIGN.LEFT
            
    output_path = os.path.join(os.path.dirname(__file__), "forge_concept_sheet_template.pptx")
    prs.save(output_path)
    print(f"Master 13-slide deck successfully saved to: {output_path}")

if __name__ == "__main__":
    build_master_13_deck()
