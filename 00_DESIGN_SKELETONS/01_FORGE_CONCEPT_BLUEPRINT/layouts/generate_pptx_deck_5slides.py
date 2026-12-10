"""
PHANToM Grid :: Forge Master Deck Generator (6 Slides, Dual Dark/Light Artbook Theme)
Replicates the exact cover from user screenshot:
- CONCEPT ART SHEET // 概念設計圖鑑骨架 (Orange #E06A26)
- FORGE : 堡壘級鍛造戰艦 (Serif Bold White #FFFFFF)
- 槍鐵重裝 ✕ 鍛造黃銅 ✕ 熔爐熾橘 — 工業藍圖簡報模板骨架 (Gray #8892A0)
- Solid Orange Accent Rule
Followed by the 5 structured blueprint slides.
"""
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

def build_full_forge_deck(output_path: str):
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    
    # Color definitions
    c_dark_bg    = RGBColor(22, 25, 30)       # #16191E (Exact screenshot dark background)
    c_dark_card  = RGBColor(30, 34, 42)       # #1E222A (Card background)
    c_white      = RGBColor(255, 255, 255)   # #FFFFFF
    c_orange     = RGBColor(224, 106, 38)     # #E06A26 (Orange accent)
    c_slate_gray = RGBColor(136, 146, 160)   # #8892A0 (Subtitle gray)
    c_brass      = RGBColor(197, 160, 89)     # #C5A059 (Gold accent)
    c_crimson    = RGBColor(180, 40, 40)      # #B42828 (S-tier rating)
    c_border     = RGBColor(50, 58, 70)       # #323A46 (Card borders)
    c_parchment  = RGBColor(235, 238, 242)    # #EBEEF2 (Blueprint paper)

    blank_layout = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: Cover Slide (Exact 1:1 match to user screenshot)
    # =========================================================================
    s1 = prs.slides.add_slide(blank_layout)
    bg1 = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg1.fill.solid()
    bg1.fill.fore_color.rgb = c_dark_bg
    bg1.line.fill.background()
    
    # Left Content Container
    left_x = Inches(1.2)
    start_y = Inches(2.3)
    
    # 1. Category Tag: CONCEPT ART SHEET // 概念設計圖鑑骨架
    cat_box = s1.shapes.add_textbox(left_x, start_y, Inches(10.5), Inches(0.45))
    cp = cat_box.text_frame.paragraphs[0]
    cp.text = "CONCEPT  ART  SHEET  //  概念設計圖鑑骨架"
    cp.font.size = Pt(13)
    cp.font.bold = True
    cp.font.color.rgb = c_orange
    cp.font.name = "Arial"
    
    # 2. Main Title: FORGE : 堡壘級鍛造戰艦
    title_box = s1.shapes.add_textbox(left_x, start_y + Inches(0.55), Inches(11.0), Inches(1.2))
    tp = title_box.text_frame.paragraphs[0]
    tp.text = "FORGE : 堡壘級鍛造戰艦"
    tp.font.size = Pt(46)
    tp.font.bold = True
    tp.font.color.rgb = c_white
    tp.font.name = "Georgia"
    
    # 3. Subtitle: 槍鐵重裝 ✕ 鍛造黃銅 ✕ 熔爐熾橘 — 工業藍圖簡報模板骨架
    sub_box = s1.shapes.add_textbox(left_x, start_y + Inches(1.85), Inches(11.0), Inches(0.5))
    sp = sub_box.text_frame.paragraphs[0]
    sp.text = "槍鐵重裝 ✕ 鍛造黃銅 ✕ 熔爐熾橘 — 工業藍圖簡報模板骨架"
    sp.font.size = Pt(17)
    sp.font.color.rgb = c_slate_gray
    sp.font.name = "Arial"
    
    # 4. Orange Accent Underline
    rule = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, left_x, start_y + Inches(2.55), Inches(1.4), Inches(0.08))
    rule.fill.solid()
    rule.fill.fore_color.rgb = c_orange
    rule.line.fill.background()

    # Base Helper for Dark Slides 2-6
    def setup_dark_slide(title_en, title_zh, category="CONCEPT ART SHEET // 概念設計圖鑑骨架"):
        sl = prs.slides.add_slide(blank_layout)
        # Background
        bg = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
        bg.fill.solid()
        bg.fill.fore_color.rgb = c_dark_bg
        bg.line.fill.background()
        
        # Subtle Top Border Line
        top_line = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(0.6), Inches(11.733), Inches(0.02))
        top_line.fill.solid()
        top_line.fill.fore_color.rgb = c_border
        top_line.line.fill.background()
        
        # Top Category Tag
        tag = sl.shapes.add_textbox(Inches(0.8), Inches(0.7), Inches(11.733), Inches(0.35))
        tp_g = tag.text_frame.paragraphs[0]
        tp_g.text = category
        tp_g.font.size = Pt(11)
        tp_g.font.color.rgb = c_orange
        tp_g.font.bold = True
        tp_g.font.name = "Arial"
        
        # Title Box
        t_box = sl.shapes.add_textbox(Inches(0.8), Inches(1.05), Inches(11.733), Inches(0.6))
        tp_h = t_box.text_frame.paragraphs[0]
        tp_h.text = f"{title_en} : {title_zh}"
        tp_h.font.size = Pt(24)
        tp_h.font.bold = True
        tp_h.font.color.rgb = c_white
        tp_h.font.name = "Georgia"
        
        # Footer
        foot = sl.shapes.add_textbox(Inches(0.8), Inches(6.8), Inches(11.733), Inches(0.35))
        fp = foot.text_frame.paragraphs[0]
        fp.text = "PHANTOM GRID SOVEREIGN DESIGN SYSTEM // FORGE SPECIFICATION v1.1 // ZERO RESIDUAL (0.00MB)"
        fp.font.size = Pt(10)
        fp.font.color.rgb = c_slate_gray
        fp.font.name = "Consolas"
        return sl

    # =========================================================================
    # SLIDE 2: 主視覺總覽 (Hero Overview)
    # =========================================================================
    s2 = setup_dark_slide("HERO OVERVIEW", "立體主視覺與陣營宣言")
    # Left Card: Faction & Lore
    l_box = s2.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.7), Inches(4.6), Inches(4.8))
    l_box.fill.solid()
    l_box.fill.fore_color.rgb = c_dark_card
    l_box.line.color.rgb = c_border
    l_box.line.width = Pt(1.5)
    lt = l_box.text_frame
    lt.margin_left = Inches(0.3)
    lt.margin_right = Inches(0.3)
    lt.margin_top = Inches(0.3)
    
    p = lt.paragraphs[0]
    p.text = "陣營核心信條 // COVENANT MOTTO"
    p.font.size = Pt(13)
    p.font.color.rgb = c_orange
    p.font.bold = True
    
    p2 = lt.add_paragraph()
    p2.text = "鋼鐵鑄連萬界  •  STEEL UNITES WORLDS"
    p2.font.size = Pt(18)
    p2.font.color.rgb = c_white
    p2.font.bold = True
    p2.font.name = "Georgia"
    
    p3 = lt.add_paragraph()
    p3.text = "\n「在無垠虛空的烈焰與重壓之中，唯鋼鐵永恆不朽。鋼鐵不僅是被鍛造，更是被神聖祝聖。堡壘級鍛造戰艦踏過星海，是一座承載信仰、重鐵與不可阻擋力量的移動要塞。」\n\n• 艦型代號：BASTION-CLASS（堡壘級）\n• 艦體全長：1,245.0 METERS\n• 排水總量：8.4 MEGATONS\n• 重型外殼：4.2m TC4 鈦合金與哥德暗鐵複合裝甲"
    p3.font.size = Pt(12)
    p3.font.color.rgb = c_slate_gray
    p3.font.name = "Arial"
    
    # Right Card: Hero 3/4 Render Viewport
    r_box = s2.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(5.6), Inches(1.7), Inches(6.933), Inches(4.8))
    r_box.fill.solid()
    r_box.fill.fore_color.rgb = RGBColor(14, 16, 20)
    r_box.line.color.rgb = c_brass
    r_box.line.width = Pt(2)
    rt = r_box.text_frame
    rp = rt.paragraphs[0]
    rp.text = "\n\n\n\n[ 3/4 ISOMETRIC HERO PERSPECTIVE VIEWPORT ]\n前側 45 度立體戰艦主視覺渲染視窗\n\n• 氣勢磅礡之體積光與熔爐橘焰光效\n• 重裝加固型破艦撞角與雙聯蒸汽鍋爐排氣煙囪\n• 哥德式大教堂裝甲壁板與古典黃銅飾邊"
    rp.font.size = Pt(13)
    rp.font.color.rgb = c_slate_gray
    rp.alignment = PP_ALIGN.CENTER

    # =========================================================================
    # SLIDE 3: 四維戰力指標 (Tactical Ratings Matrix)
    # =========================================================================
    s3 = setup_dark_slide("COMBAT RATINGS", "四維戰力指標與戰術規格")
    
    # Left Specs List
    id_card = s3.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.7), Inches(4.8), Inches(4.8))
    id_card.fill.solid()
    id_card.fill.fore_color.rgb = c_dark_card
    id_card.line.color.rgb = c_border
    id_card.line.width = Pt(1.5)
    it = id_card.text_frame
    it.margin_left = Inches(0.3)
    it.margin_top = Inches(0.3)
    
    ip1 = it.paragraphs[0]
    ip1.text = "戰術規格檔案 // SPECIFICATION"
    ip1.font.size = Pt(13)
    ip1.font.color.rgb = c_orange
    ip1.font.bold = True
    
    ip2 = it.add_paragraph()
    ip2.text = "BASTION-CLASS BATTLESHIP"
    ip2.font.size = Pt(20)
    ip2.font.color.rgb = c_white
    ip2.font.bold = True
    ip2.font.name = "Georgia"
    
    ip3 = it.add_paragraph()
    ip3.text = "\n• 註冊編號：FC-BB-0941\n• 動力核心：雙聯核聚變反應熔爐\n• 編制乘員：14,200 名虛空陸戰隊與工程祭司\n• 護航艦載：48 架重裝攔截機 / 12 艘突擊空降艇\n• 防禦護盾：三重複合式偏向力場電容陣列\n• 續航里程：180,000 光年超光速躍遷半徑"
    ip3.font.size = Pt(12)
    ip3.font.color.rgb = c_slate_gray
    ip3.font.name = "Arial"

    # Right Stat Bars
    ratings = [
        ("FIREPOWER (攻城重砲火力)", "98%", "S", 0.98, c_crimson),
        ("ARMOR (TC4 鈦合金裝甲)", "95%", "S", 0.95, c_crimson),
        ("TARGETING RANGE (軌道打擊射程)", "88%", "A+", 0.88, c_orange),
        ("MOBILITY (亞光速推進機動)", "62%", "B", 0.62, c_brass)
    ]
    bar_x = Inches(5.9)
    bar_w = Inches(5.8)
    for i, (r_name, r_pct, r_grade, ratio, col) in enumerate(ratings):
        by = Inches(1.7) + i * Inches(1.2)
        # Text Label
        lb = s3.shapes.add_textbox(bar_x, by, Inches(6.0), Inches(0.35))
        lp = lb.text_frame.paragraphs[0]
        lp.text = f"{r_name} — {r_pct}"
        lp.font.size = Pt(13)
        lp.font.bold = True
        lp.font.color.rgb = c_white
        lp.font.name = "Arial"
        
        # Track Background
        tr = s3.shapes.add_shape(MSO_SHAPE.RECTANGLE, bar_x, by + Inches(0.4), bar_w, Inches(0.35))
        tr.fill.solid()
        tr.fill.fore_color.rgb = RGBColor(14, 16, 20)
        tr.line.color.rgb = c_border
        tr.line.width = Pt(1)
        
        # Track Fill
        fl = s3.shapes.add_shape(MSO_SHAPE.RECTANGLE, bar_x, by + Inches(0.4), bar_w * ratio, Inches(0.35))
        fl.fill.solid()
        fl.fill.fore_color.rgb = col
        fl.line.fill.background()
        
        # Grade Stamp Badge
        gd = s3.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(11.9), by + Inches(0.3), Inches(0.65), Inches(0.5))
        gd.fill.solid()
        gd.fill.fore_color.rgb = col
        gd.line.color.rgb = c_white
        gp = gd.text_frame.paragraphs[0]
        gp.text = r_grade
        gp.font.size = Pt(14)
        gp.font.bold = True
        gp.font.color.rgb = c_white
        gp.alignment = PP_ALIGN.CENTER

    # =========================================================================
    # SLIDE 4: 正交三視圖 (Orthographic Projection)
    # =========================================================================
    s4 = setup_dark_slide("ORTHOGRAPHIC VIEWS", "正交比例圖與工程三視圖")
    
    # Side View
    box_side = s4.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.7), Inches(11.733), Inches(2.2))
    box_side.fill.solid()
    box_side.fill.fore_color.rgb = c_dark_card
    box_side.line.color.rgb = c_border
    box_side.line.width = Pt(1.5)
    bsp = box_side.text_frame.paragraphs[0]
    bsp.text = "[ 正交視圖 01：標準側視圖 SIDE ELEVATION (1:5000 SCALE) ]\n\n(高精度工程藍圖側視造型投影與分層裝甲線)\n\n< ---------------------------------- 全長標註 OVERALL LENGTH: 1,245.0 METERS ---------------------------------- >"
    bsp.font.size = Pt(12)
    bsp.font.color.rgb = c_slate_gray
    bsp.alignment = PP_ALIGN.CENTER
    
    # Top View
    box_top = s4.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(4.2), Inches(11.733), Inches(2.3))
    box_top.fill.solid()
    box_top.fill.fore_color.rgb = c_dark_card
    box_top.line.color.rgb = c_border
    box_top.line.width = Pt(1.5)
    btp = box_top.text_frame.paragraphs[0]
    btp.text = "[ 正交視圖 02：艦體俯視圖 TOP PLAN VIEW (1:5000 SCALE) ]\n\n(甲板主砲塔配置、煙囪散熱格柵與副裝甲佈局)\n\n< ---------------- 最大艦寬 MAXIMUM BEAM: 380.0 METERS ---------------- >"
    btp.font.size = Pt(12)
    btp.font.color.rgb = c_slate_gray
    btp.alignment = PP_ALIGN.CENTER

    # =========================================================================
    # SLIDE 5: 局部結構工程特寫 (Structural Callouts)
    # =========================================================================
    s5 = setup_dark_slide("STRUCTURAL CALLOUTS", "艦首撞角與推進系統局部特寫")
    
    # Callout 1: Prow Ram
    c1 = s5.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.7), Inches(5.7), Inches(4.8))
    c1.fill.solid()
    c1.fill.fore_color.rgb = c_dark_card
    c1.line.color.rgb = c_brass
    c1.line.width = Pt(2)
    c1_t = c1.text_frame
    c1_t.margin_left = Inches(0.3)
    c1_t.margin_top = Inches(0.3)
    
    cp1 = c1_t.paragraphs[0]
    cp1.text = "局部特寫 01 // PROW DETAIL"
    cp1.font.size = Pt(13)
    cp1.font.color.rgb = c_orange
    cp1.font.bold = True
    
    cp2 = c1_t.add_paragraph()
    cp2.text = "加固型哥德破艦撞角"
    cp2.font.size = Pt(20)
    cp2.font.color.rgb = c_white
    cp2.font.bold = True
    cp2.font.name = "Georgia"
    
    cp3 = c1_t.add_paragraph()
    cp3.text = "\n• 構造材質：三重硬化 TC4 鈦合金與回火哥德暗鐵礦石疊層。\n• 戰術機能：用於在亞光速攔截交會時執行穿透撞擊，可直接粉碎敵方主力艦骨架而不傷及自身力場電容。\n• 應力導向：內建縱向加強龍骨，可將衝擊動能安全分流至艦體中央吸震液壓環。\n• 偏向防護：前端內嵌專用動能偏向電容，在破艦瞬間產生局部重力偏折。"
    cp3.font.size = Pt(12)
    cp3.font.color.rgb = c_slate_gray
    cp3.font.name = "Arial"
    
    # Callout 2: Engine
    c2 = s5.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(6.8), Inches(1.7), Inches(5.733), Inches(4.8))
    c2.fill.solid()
    c2.fill.fore_color.rgb = c_dark_card
    c2.line.color.rgb = c_brass
    c2.line.width = Pt(2)
    c2_t = c2.text_frame
    c2_t.margin_left = Inches(0.3)
    c2_t.margin_top = Inches(0.3)
    
    ep1 = c2_t.paragraphs[0]
    ep1.text = "局部特寫 02 // ENGINE DETAIL"
    ep1.font.size = Pt(13)
    ep1.font.color.rgb = c_orange
    ep1.font.bold = True
    
    ep2 = c2_t.add_paragraph()
    ep2.text = "四聯裝聚變蒸汽鍋爐推進矩陣"
    ep2.font.size = Pt(20)
    ep2.font.color.rgb = c_white
    ep2.font.bold = True
    ep2.font.name = "Georgia"
    
    ep3 = c2_t.add_paragraph()
    ep3.text = "\n• 動力輸出：持續產生超過 1,200 萬千牛頓之恆定亞光速推力。\n• 排氣機構：透過艦脊雙聯裝哥德煙囪排出過熱等離子廢氣與高壓蒸汽。\n• 散熱阻尼：外層包覆古典黃銅散熱格柵，避免熱力信號積聚於艦體核心。\n• 緊急洩壓：具備毫秒級快速洩壓管道，在躍遷過載時可防止熔爐超溫殉爆。"
    ep3.font.size = Pt(12)
    ep3.font.color.rgb = c_slate_gray
    ep3.font.name = "Arial"

    # =========================================================================
    # SLIDE 6: 四大關鍵模組卡片 (Component Strip)
    # =========================================================================
    s6 = setup_dark_slide("COMPONENT STRIP", "四大關鍵武裝與結構模組卡片")
    
    modules = [
        ("01 SIEGE CANNON", "前舷雙聯攻城重砲", "發射 1,200mm 貧鈾穿甲動能彈頭，具備行星軌道轟炸與艦隊決戰擊穿護盾能力。", c_crimson),
        ("02 BOILER STACK", "雙聯高壓蒸汽鍋爐", "向上排放等離子冷卻蒸汽，耐熱黃銅格柵抑制紅外線特徵，維護深空隱蔽。", c_brass),
        ("03 MANUFACTURING BAY", "艦載全自動製造艙", "具備 3D 金屬裝配生產線，在交戰間隙維修護衛無人機與空降穿梭機。", c_slate_gray),
        ("04 PISTON TURRET", "液壓活塞近防砲塔", "側舷高壓液壓阻尼活塞驅動，提供 360 度半球防空掩護，攔截來襲導彈。", c_orange)
    ]
    
    col_w = Inches(2.78)
    col_gap = Inches(0.2)
    for i, (m_id, m_zh, m_desc, border_c) in enumerate(modules):
        mx = Inches(0.8) + i * (col_w + col_gap)
        m_card = s6.shapes.add_shape(MSO_SHAPE.RECTANGLE, mx, Inches(1.7), col_w, Inches(4.8))
        m_card.fill.solid()
        m_card.fill.fore_color.rgb = c_dark_card
        m_card.line.color.rgb = border_c
        m_card.line.width = Pt(2)
        
        mt = m_card.text_frame
        mt.margin_left = Inches(0.2)
        mt.margin_right = Inches(0.2)
        mt.margin_top = Inches(0.3)
        
        mp1 = mt.paragraphs[0]
        mp1.text = m_id
        mp1.font.size = Pt(15)
        mp1.font.bold = True
        mp1.font.color.rgb = c_white
        mp1.font.name = "Georgia"
        
        mp2 = mt.add_paragraph()
        mp2.text = m_zh
        mp2.font.size = Pt(13)
        mp2.font.bold = True
        mp2.font.color.rgb = border_c
        mp2.font.name = "Arial"
        
        mp3 = mt.add_paragraph()
        mp3.text = f"\n[ 模組機能說明 ]\n\n{m_desc}"
        mp3.font.size = Pt(11)
        mp3.font.color.rgb = c_slate_gray
        mp3.font.name = "Arial"

    prs.save(output_path)
    print(f"[OK] Successfully built 6-slide Master Forge Deck: {output_path} ({os.path.getsize(output_path)} bytes)")

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "forge_template.pptx")
    build_full_forge_deck(out)
