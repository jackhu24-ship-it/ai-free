"""
PHANToM Grid :: Aurelian Fleet Master Presentation Generator (5 Slides, Heavy Sacred Flagship)
"""
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

def build_aurelian_deck(output_path: str):
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    
    # 60-20-15-5 Aurelian Fleet Colors
    c_white_bg  = RGBColor(248, 250, 252)    # #F8FAFC (60%)
    c_card_bg   = RGBColor(255, 255, 255)    # #FFFFFF
    c_navy      = RGBColor(15, 23, 42)       # #0F172A (20%)
    c_navy_card = RGBColor(30, 41, 59)       # #1E293B
    c_gold      = RGBColor(217, 119, 6)      # #D97706 (15%)
    c_gold_hi   = RGBColor(245, 158, 11)     # #F59E0B
    c_cyan_core = RGBColor(56, 189, 248)     # #38BDF8 (5%)
    c_slate     = RGBColor(100, 116, 139)
    c_border    = RGBColor(226, 232, 240)
    
    blank_layout = prs.slide_layouts[6]
    
    def setup_base(slide, title_en, title_zh):
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
        bg.fill.solid()
        bg.fill.fore_color.rgb = c_white_bg
        bg.line.color.rgb = c_gold
        bg.line.width = Pt(2.5)
        
        # Banner Line
        b_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.6), Inches(11.733), Inches(0.35))
        bp = b_box.text_frame.paragraphs[0]
        bp.text = "PHANTOM GRID  ::  03_AURELIAN_FLEET  //  HEAVY FLAGSHIP VARIANT"
        bp.font.size = Pt(11)
        bp.font.bold = True
        bp.font.color.rgb = c_gold
        bp.font.name = "Arial"
        
        # Title
        t_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.95), Inches(11.733), Inches(0.6))
        tp = t_box.text_frame.paragraphs[0]
        tp.text = f"{title_en} : {title_zh}"
        tp.font.size = Pt(24)
        tp.font.bold = True
        tp.font.color.rgb = c_navy
        tp.font.name = "Georgia"
        
        # Footer
        foot = slide.shapes.add_textbox(Inches(0.8), Inches(6.8), Inches(11.733), Inches(0.35))
        fp = foot.text_frame.paragraphs[0]
        fp.text = "AURELIAN SACRED DREADNOUGHT // UNSTOPPABLE PRODUCT ADVANTAGE // ZERO RESIDUAL (0.00MB)"
        fp.font.size = Pt(10)
        fp.font.color.rgb = c_slate
        fp.font.name = "Consolas"
        return slide

    # Slide 1: Cover
    s1 = prs.slides.add_slide(blank_layout)
    bg1 = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg1.fill.solid()
    bg1.fill.fore_color.rgb = c_white_bg
    bg1.line.color.rgb = c_gold
    bg1.line.width = Pt(3)
    
    # Left Content
    lx = Inches(1.2)
    ly = Inches(2.3)
    
    tag = s1.shapes.add_textbox(lx, ly, Inches(10.5), Inches(0.45))
    tag.text_frame.paragraphs[0].text = "AURELIAN  FLEET  //  聖殿白金無畏旗艦與高潮讚嘆句型骨架"
    tag.text_frame.paragraphs[0].font.size = Pt(13)
    tag.text_frame.paragraphs[0].font.bold = True
    tag.text_frame.paragraphs[0].font.color.rgb = c_gold
    
    t_box = s1.shapes.add_textbox(lx, ly + Inches(0.55), Inches(11.0), Inches(1.2))
    tp = t_box.text_frame.paragraphs[0]
    tp.text = "AURELIAN : 聖殿無畏旗艦"
    tp.font.size = Pt(46)
    tp.font.bold = True
    tp.font.color.rgb = c_navy
    tp.font.name = "Georgia"
    
    sub = s1.shapes.add_textbox(lx, ly + Inches(1.85), Inches(11.0), Inches(0.5))
    sp = sub.text_frame.paragraphs[0]
    sp.text = "聖殿陶瓷白 ✕ 皇家巴洛克金 ✕ 深空海軍藍 ✕ 離子渦輪藍 — 旗艦發布模板"
    sp.font.size = Pt(17)
    sp.font.color.rgb = c_slate
    sp.font.name = "Arial"
    
    # Underline rule
    bar = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, lx, ly + Inches(2.55), Inches(1.6), Inches(0.08))
    bar.fill.solid()
    bar.fill.fore_color.rgb = c_gold
    bar.line.fill.background()

    # Slide 2: Frontal Symmetrical Architecture & Planetary Dawn
    s2 = prs.slides.add_slide(blank_layout)
    setup_base(s2, "MONUMENTAL ARCHITECTURE", "正面中軸對稱構圖與行星晨曦逆光")
    
    c1 = s2.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.7), Inches(5.7), Inches(4.8))
    c1.fill.solid()
    c1.fill.fore_color.rgb = c_card_bg
    c1.line.color.rgb = c_gold
    c1.line.width = Pt(1.5)
    c1_t = c1.text_frame
    c1_t.margin_left = Inches(0.3)
    c1_t.margin_top = Inches(0.3)
    
    p1 = c1_t.paragraphs[0]
    p1.text = "中軸莊嚴對稱美學 // MONUMENTAL SYMMETRY"
    p1.font.size = Pt(13)
    p1.font.color.rgb = c_gold
    p1.font.bold = True
    
    p2 = c1_t.add_paragraph()
    p2.text = "聖殿高塔與反物質太陽輪"
    p2.font.size = Pt(20)
    p2.font.color.rgb = c_navy
    p2.font.bold = True
    p2.font.name = "Georgia"
    
    p3 = c1_t.add_paragraph()
    p3.text = "\n• 構圖法則：正面中軸完全對稱，戰艦君臨天下自天際筆直逼近鏡頭。\n• 聖殿塔樓：艦體上方矗立鑲嵌雙頭鷹金徽的巨型哥德式聖殿高塔。\n• 太陽輪核心：中央太陽輪光環包覆著 `#38BDF8` 熾熱藍白反物質反應爐核心。\n• 行星晨曦光影：左上晨曦雲海逆光、右上深空護衛艦群、右下俯瞰行星地表裂隙。"
    p3.font.size = Pt(12)
    p3.font.color.rgb = c_slate
    p3.font.name = "Arial"
    
    c2 = s2.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(6.8), Inches(1.7), Inches(5.733), Inches(4.8))
    c2.fill.solid()
    c2.fill.fore_color.rgb = c_navy_card
    c2.line.color.rgb = c_gold
    c2.line.width = Pt(2)
    c2_p = c2.text_frame.paragraphs[0]
    c2_p.text = "\n\n\n\n[ 9:16 FRONTAL MONUMENTAL VIEWPORT ]\n正面對稱宏偉構圖原寸樣張視窗\n\n• 雙頭鷹金徽與哥德式大教堂高塔\n• 太陽輪環繞之藍白反物質核心\n• 行星邊界晨曦逆光與護衛艦編隊"
    c2_p.font.size = Pt(13)
    c2_p.font.color.rgb = RGBColor(200, 215, 235)
    c2_p.alignment = PP_ALIGN.CENTER

    # Slide 3: Heavy Broadside Battery & Twin Hex-Cluster Missile Silos
    s3 = prs.slides.add_slide(blank_layout)
    setup_base(s3, "HEAVY BROADSIDE", "三層舷側電漿重砲與雙聯六聯裝飛彈巢")
    
    # Left Card
    b1 = s3.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.7), Inches(5.7), Inches(4.8))
    b1.fill.solid()
    b1.fill.fore_color.rgb = c_card_bg
    b1.line.color.rgb = c_gold
    b1.line.width = Pt(1.5)
    b1_t = b1.text_frame
    b1_t.margin_left = Inches(0.3)
    b1_t.margin_top = Inches(0.3)
    
    bp1 = b1_t.paragraphs[0]
    bp1.text = "舷側主力火網 // TRIPLE-DECK PLASMA"
    bp1.font.size = Pt(13)
    bp1.font.color.rgb = c_gold
    bp1.font.bold = True
    
    bp2 = b1_t.add_paragraph()
    bp2.text = "三層雙聯裝電漿巨砲"
    bp2.font.size = Pt(20)
    bp2.font.color.rgb = c_navy
    bp2.font.bold = True
    bp2.font.name = "Georgia"
    
    bp3 = b1_t.add_paragraph()
    bp3.text = "\n• 陣列佈局：左右舷側各自整齊排布三層重型雙聯裝電漿砲塔，共計 12 門電漿主砲管。\n• 散熱阻尼：砲座基座包覆巴洛克雕花耐高溫黃銅護套，確保齊射時熱量順暢散失。\n• 交叉射界：具備 180 度全向仰角與側舷齊射能力，一擊足以穿透母艦力場。"
    bp3.font.size = Pt(12)
    bp3.font.color.rgb = c_slate
    bp3.font.name = "Arial"
    
    # Right Card
    b2 = s3.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(6.8), Inches(1.7), Inches(5.733), Inches(4.8))
    b2.fill.solid()
    b2.fill.fore_color.rgb = c_card_bg
    b2.line.color.rgb = c_navy
    b2.line.width = Pt(1.5)
    b2_t = b2.text_frame
    b2_t.margin_left = Inches(0.3)
    b2_t.margin_top = Inches(0.3)
    
    mp1 = b2_t.paragraphs[0]
    mp1.text = "下層飽和打擊 // TWIN HEX-SILOS"
    mp1.font.size = Pt(13)
    mp1.font.color.rgb = c_cyan_core
    mp1.font.bold = True
    
    mp2 = b2_t.add_paragraph()
    mp2.text = "雙具六聯裝重型飛彈發射巢"
    mp2.font.size = Pt(20)
    mp2.font.color.rgb = c_navy
    mp2.font.bold = True
    mp2.font.name = "Georgia"
    
    mp3 = b2_t.add_paragraph()
    mp3.text = "\n• 部署位置：艦首下方左右對稱懸掛兩具方陣型六聯裝飛彈發射艙。\n• 彈藥配置：共計 12 具大口徑反艦質子魚雷與軌道穿透核彈頭。\n• 突防機能：具備獨立導引雷達，支援極短時間全彈齊射，形成無法規避之飽和火網。"
    mp3.font.size = Pt(12)
    mp3.font.color.rgb = c_slate
    mp3.font.name = "Arial"

    # Slide 4: Viral Hype Hook Script Dynamics
    s4 = prs.slides.add_slide(blank_layout)
    setup_base(s4, "HYPE HOOK SCRIPTS", "短影音黃金三秒直覺讚嘆句型")
    
    hooks = [
        ("HOOK 01: 直覺壓倒力量", "This thing looks absolutely unstoppable", "這艘巨艦看起來簡直勢不可擋", c_gold),
        ("HOOK 02: 極限毀滅承諾", "Nothing in this galaxy can survive this firepower", "這片銀河沒有任何目標能在這等火力下生還", c_navy),
        ("HOOK 03: 崇高神聖反差", "They built a moving cathedral of pure annihilation", "他們打造了一座純粹毀滅的移動聖殿", c_gold_hi),
        ("HOOK 04: 巔峰地位認同", "This is peak orbital supremacy", "這就是軌道制霸的終極形態", c_cyan_core)
    ]
    
    for i, (h_tag, h_en, h_zh, h_color) in enumerate(hooks):
        hy = Inches(1.7) + i * Inches(1.2)
        h_box = s4.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), hy, Inches(11.733), Inches(1.05))
        h_box.fill.solid()
        h_box.fill.fore_color.rgb = c_card_bg
        h_box.line.color.rgb = h_color
        h_box.line.width = Pt(1.5)
        
        ht = h_box.text_frame
        ht.margin_left = Inches(0.3)
        ht.margin_top = Inches(0.15)
        
        hp1 = ht.paragraphs[0]
        hp1.text = h_tag
        hp1.font.size = Pt(11)
        hp1.font.color.rgb = h_color
        hp1.font.bold = True
        
        hp2 = ht.add_paragraph()
        hp2.text = f"\"{h_en}\"  —  {h_zh}"
        hp2.font.size = Pt(15)
        hp2.font.color.rgb = c_navy
        hp2.font.bold = True
        hp2.font.name = "Georgia"

    # Slide 5: 60-20-15-5 Color Matrix
    s5 = prs.slides.add_slide(blank_layout)
    setup_base(s5, "COLOR ARCHITECTURE", "60-20-15-5 聖殿白金旗艦色彩矩陣")
    
    colors = [
        ("60% 聖殿陶瓷白", "#F8FAFC", "全艦神聖主裝甲板、聖殿塔身、高精簡報畫布", c_white_bg, c_navy, c_gold),
        ("20% 深空海軍藍", "#0F172A", "舷側巨砲砲座、發射艙底襯、重型數據框", c_navy, c_white_bg, c_navy_card),
        ("15% 皇家巴洛克金", "#D97706", "雙頭鷹金徽、大教堂尖塔、太陽輪光環飾邊", c_gold, c_white_bg, c_gold_hi),
        ("5% 離子渦輪藍", "#38BDF8", "反物質反應爐核心、電漿光束、關鍵突破指標", c_cyan_core, c_navy, c_navy)
    ]
    
    cw = Inches(2.78)
    cg = Inches(0.2)
    for idx, (c_name, c_hex, c_desc, bg_col, tx_col, bd_col) in enumerate(colors):
        cx = Inches(0.8) + idx * (cw + cg)
        box = s5.shapes.add_shape(MSO_SHAPE.RECTANGLE, cx, Inches(1.7), cw, Inches(4.8))
        box.fill.solid()
        box.fill.fore_color.rgb = bg_col
        box.line.color.rgb = bd_col
        box.line.width = Pt(2)
        
        bt = box.text_frame
        bt.margin_left = Inches(0.2)
        bt.margin_right = Inches(0.2)
        bt.margin_top = Inches(0.3)
        
        bp1 = bt.paragraphs[0]
        bp1.text = c_name
        bp1.font.size = Pt(16)
        bp1.font.bold = True
        bp1.font.color.rgb = tx_col
        bp1.font.name = "Georgia"
        
        bp2 = bt.add_paragraph()
        bp2.text = c_hex
        bp2.font.size = Pt(13)
        bp2.font.bold = True
        bp2.font.color.rgb = tx_col
        bp2.font.name = "Consolas"
        
        bp3 = bt.add_paragraph()
        bp3.text = f"\n[ 應用角色說明 ]\n\n{c_desc}"
        bp3.font.size = Pt(11)
        bp3.font.color.rgb = tx_col
        bp3.font.name = "Arial"

    prs.save(output_path)
    print(f"[OK] Successfully built Aurelian Presentation: {output_path} ({os.path.getsize(output_path)} bytes)")

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "aurelian_template.pptx")
    build_aurelian_deck(out)
