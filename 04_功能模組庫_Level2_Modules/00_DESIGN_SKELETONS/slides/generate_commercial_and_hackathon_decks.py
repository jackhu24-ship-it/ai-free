import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

def hex_to_rgb(hex_str):
    hex_str = hex_str.lstrip('#')
    return RGBColor(*(int(hex_str[i:i+2], 16) for i in (0, 2, 4)))

def build_commercial_12_deck():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]
    
    # Page definitions
    pages_data = [
        {"p": 1, "ch": "COVER", "mode": "dark", "bg": "#111318", "card": "#1E222B", "title_col": "#F8FAFC", "acc": "#C5A059", "title": "FLAGSHIP COMMERCIAL PROPOSAL", "sub": "Enterprise Architectural Blueprint & Value Delivery", "detail": "P01 · 旗艦封面：深色黑曜金 (#111318) ✕ 皇家金框 (#C5A059)，建立第一權威印象。"},
        {"p": 2, "ch": "PROBLEM", "mode": "light", "bg": "#F4F3EF", "card": "#FFFFFF", "title_col": "#1F2428", "acc": "#EA580C", "title": "INDUSTRY BOTTLENECK & PAIN POINTS", "sub": "High Latency, Architectural Fragility & Scalability Ceiling", "detail": "P02 · 市場痛點：羊皮白底 (#F4F3EF) ✕ 工業熾橘警示 (#EA580C)，清晰揭示產業現狀。"},
        {"p": 3, "ch": "SOLUTION", "mode": "light", "bg": "#F8FAFC", "card": "#FFFFFF", "title_col": "#0F172A", "acc": "#B48A4E", "title": "OUR SOVEREIGN SOLUTION OVERVIEW", "sub": "Deterministic, High-Availability Multi-Agent Ecosystem", "detail": "P03 · 解決方案：聖殿陶瓷白 (#F8FAFC) ✕ 皇家金線 (#B48A4E)，乾淨明亮展示頂層架構。"},
        {"p": 4, "ch": "FEATURES", "mode": "light", "bg": "#F8FAFC", "card": "#FFFFFF", "title_col": "#0F172A", "acc": "#38BDF8", "title": "CORE PRODUCT MODULES & ENGINE", "sub": "Micro-Kernel Acceleration, Memory Hardening & Zero-Defect", "detail": "P04 · 核心功能：多欄不透明白卡片 (#FFFFFF) ✕ 電漿藍強調 (#38BDF8)，Padding 充裕。"},
        {"p": 5, "ch": "MOAT & ARCHITECTURE", "mode": "light", "bg": "#F4F3EF", "card": "#FFFFFF", "title_col": "#1F2428", "acc": "#EA580C", "title": "TECHNICAL MOAT & SPEC-FIRST DESIGN", "sub": "Formal Verification, Zero-Conflict State Machine & ZDR Guard", "detail": "P05 · 技術護城河：繼承 01 工程藍圖灰橘，強調系統硬核防禦與確定性。"},
        {"p": 6, "ch": "LIVE DEMO & CASES", "mode": "light", "bg": "#F8FAFC", "card": "#FFFFFF", "title_col": "#0F172A", "acc": "#B48A4E", "title": "LIVE DEMONSTRATION & USE CASES", "sub": "Enterprise Mission Command Dashboard & Real-World Deployments", "detail": "P06 · 實機展示：純白背板襯托高精產品截圖與 1440P UI 視效。"},
        {"p": 7, "ch": "THE TURNING POINT", "mode": "dark", "bg": "#111318", "card": "#1E222B", "title_col": "#C5A059", "acc": "#38BDF8", "title": "PEAK AWE: THE STRATEGIC LEAP", "sub": "Unmatched Performance Ceiling & Industry-Defining Breakthrough", "detail": "P07 · 核心轉折：切換黑曜金 (#111318) ✕ 電漿藍 (#38BDF8)，打破疲勞，拉高全場情緒！"},
        {"p": 8, "ch": "BUSINESS MODEL", "mode": "light", "bg": "#F8FAFC", "card": "#FFFFFF", "title_col": "#0F172A", "acc": "#D97706", "title": "BUSINESS MODEL & MONETIZATION", "sub": "Predictable SaaS & Enterprise Licensing Tier Structure", "detail": "P08 · 商業模式：三欄定價表，旗艦方案加粗巴洛克金框 (#D97706)。"},
        {"p": 9, "ch": "TAM & GROWTH", "mode": "light", "bg": "#FAF8F5", "card": "#FFFFFF", "title_col": "#0F766E", "acc": "#B48A4E", "title": "MARKET SIZE & GROWTH TRAJECTORY", "sub": "Capturing Global TAM with Exponential Expansion Multipliers", "detail": "P09 · 市場規模：04 生態祖母綠 (#0F766E)，傳遞綠色增長與健康獲利曲線。"},
        {"p": 10, "ch": "COMPETITORS", "mode": "light", "bg": "#F4F3EF", "card": "#FFFFFF", "title_col": "#0F172A", "acc": "#10B981", "title": "COMPETITIVE ADVANTAGE MATRIX", "sub": "Dimensional Superiority Over Legacy Fragmented Alternatives", "detail": "P10 · 競品分析：清晰對比矩陣，翡翠綠 (#10B981) 勾勒我方壓倒性全項指標。"},
        {"p": 11, "ch": "TEAM & ROADMAP", "mode": "light", "bg": "#F8FAFC", "card": "#FFFFFF", "title_col": "#0F172A", "acc": "#B48A4E", "title": "CORE LEADERSHIP & MILESTONES", "sub": "Proven Execution Track Record & Multi-Year Strategic Road", "detail": "P11 · 團隊與里程碑：黃金時間軸節點，展現全軍穩健交付實力。"},
        {"p": 12, "ch": "OUTRO & CTA", "mode": "dark", "bg": "#111318", "card": "#1E222B", "title_col": "#F8FAFC", "acc": "#C5A059", "title": "PARTNERSHIP INVITATION & NEXT STEPS", "sub": "Architecting the Future of Sovereign Autonomous Intelligence", "detail": "P12 · 封底 CTA：首尾呼應，以黑曜金尊榮收尾，宣告最高合作邀請！"}
    ]
    
    for page in pages_data:
        s = prs.slides.add_slide(blank_layout)
        is_dark = page["mode"] == "dark"
        
        # Canvas Background
        bg_shape = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
        bg_shape.fill.solid()
        bg_shape.fill.fore_color.rgb = hex_to_rgb(page["bg"])
        bg_shape.line.fill.background()
        
        # Header Box
        tb = s.shapes.add_textbox(Inches(0.8), Inches(0.5), Inches(11.733), Inches(1.3))
        tf = tb.text_frame
        tf.word_wrap = True
        
        p = tf.paragraphs[0]
        p.text = f"PHANTOM GRID COMMERCIAL DECK // {page['ch']} (PAGE {page['p']:02d}/12)"
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = hex_to_rgb(page["acc"])
        
        p = tf.add_paragraph()
        p.text = page["title"]
        p.font.size = Pt(22)
        p.font.bold = True
        p.font.color.rgb = hex_to_rgb(page["title_col"])
        p.space_before = Pt(4)
        
        p = tf.add_paragraph()
        p.text = page["sub"]
        p.font.size = Pt(12)
        p.font.color.rgb = hex_to_rgb("#94A3B8" if is_dark else "#475569")
        p.space_before = Pt(4)
        
        # Solid Card Container (Anti-bleed Opaque Surface)
        card_box = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(2.1), Inches(11.733), Inches(4.7))
        card_box.fill.solid()
        card_box.fill.fore_color.rgb = hex_to_rgb(page["card"])
        card_box.line.color.rgb = hex_to_rgb(page["acc"] if is_dark else "#E2E8F0")
        card_box.line.width = Pt(1.5 if is_dark else 1)
        
        # Card inner content
        tb_c = s.shapes.add_textbox(Inches(1.2), Inches(2.4), Inches(10.9), Inches(4.1))
        tf_c = tb_c.text_frame
        tf_c.word_wrap = True
        
        p = tf_c.paragraphs[0]
        p.text = "【章節色彩調性與視覺功能規範】"
        p.font.size = Pt(15)
        p.font.bold = True
        p.font.color.rgb = hex_to_rgb(page["acc"])
        
        p = tf_c.add_paragraph()
        p.text = page["detail"]
        p.font.size = Pt(12)
        p.font.color.rgb = hex_to_rgb("#F8FAFC" if is_dark else "#0F172A")
        p.space_before = Pt(10)
        
        p = tf_c.add_paragraph()
        p.text = f"• 基底色彩模式：{'深色黑金尊榮模式 (Dark-Mode Transition)' if is_dark else '亮色潔淨高信任模式 (Light-Mode Trust Base)'}"
        p.font.size = Pt(11)
        p.font.color.rgb = hex_to_rgb("#94A3B8" if is_dark else "#64748B")
        p.space_before = Pt(14)
        
        p = tf_c.add_paragraph()
        p.text = f"• 卡片背板規格：不透明實心防穿透背板 ({page['card']})，杜絕線條穿透切字。"
        p.font.size = Pt(11)
        p.font.color.rgb = hex_to_rgb("#94A3B8" if is_dark else "#64748B")
        p.space_before = Pt(6)
        
        p = tf_c.add_paragraph()
        p.text = f"• 高亮輔助信號：{page['acc']}，精準鎖定核心指標與關鍵數據。"
        p.font.size = Pt(11)
        p.font.color.rgb = hex_to_rgb("#94A3B8" if is_dark else "#64748B")
        p.space_before = Pt(6)

    out_file = os.path.join(os.path.dirname(__file__), "commercial_12_template.pptx")
    prs.save(out_file)
    print(f"Commercial 12-page deck successfully saved to: {out_file}")

def build_hackathon_10_deck():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]
    
    pages_data = [
        {"p": 1, "ch": "COVER", "bg": "#0B0E14", "acc": "#38BDF8", "gold": "#C89D54", "title": "PROJECT CODENAME & HOOK", "sub": "Autonomous Multi-Agent Combat Operating System", "detail": "P01 · 戰艦金框 (#C89D54) ✕ 離子核心光 (#38BDF8)，第一秒釋放硬核極客氣場。"},
        {"p": 2, "ch": "THE PROBLEM", "bg": "#0B0E14", "acc": "#DC2626", "gold": "#C89D54", "title": "THE CRITICAL BOTTLENECK", "sub": "Single-Thread Stalls, Unbounded Context & Memory Leaks", "detail": "P02 · 帝國血紅警報 (#DC2626)，直擊現行系統致命延遲與崩潰痛點。"},
        {"p": 3, "ch": "THE SOLUTION", "bg": "#111318", "acc": "#38BDF8", "gold": "#C89D54", "title": "THE AUTONOMOUS ENGINE", "sub": "Sub-Microsecond Deterministic Swarm Orchestration", "detail": "P03 · 離子冷藍 (#38BDF8) ✕ 金色幾何線，一句話定義徹底解決方案。"},
        {"p": 4, "ch": "SYSTEM ARCHITECTURE", "bg": "#111318", "acc": "#38BDF8", "gold": "#C89D54", "title": "SPEC-FIRST ZERO-DEFECT TOPOLOGY", "sub": "Four-Figure-One-Table Structural Rigor & Memory Isolation", "detail": "P04 · 實心背板 (#161B26) ✕ 電漿藍節點，嚴格保證架構連線絕不切字。"},
        {"p": 5, "ch": "CORE INNOVATION", "bg": "#0B0E14", "acc": "#EA580C", "gold": "#C89D54", "title": "UNDER THE HOOD: KERNEL & ALGORITHMS", "sub": "Zero-Copy Tensor Flow, SRAM Acceleration & ZDR Guard", "detail": "P05 · 反應爐熾橘 (#EA580C) ✕ 聖殿金，拆解底層微內核硬核壁壘。"},
        {"p": 6, "ch": "LIVE DEMO", "bg": "#0B0E14", "acc": "#10B981", "gold": "#C89D54", "title": "REAL-TIME EXECUTION (LIVE)", "sub": "Mission Command HUD Telemetry & Autonomous Self-Healing", "detail": "P06 · 翡翠綠 LIVE 狀態燈 (#10B981)，全屏展示實機終端，大字標 ≥ 48px。"},
        {"p": 7, "ch": "BENCHMARKS", "bg": "#111318", "acc": "#EA580C", "gold": "#C89D54", "title": "LATENCY & THROUGHPUT BENCHMARKS", "sub": "Empirical Proof: 10,000x Stress Test & Microsecond Latency", "detail": "P07 · 熾橘戰力條 (#EA580C) ✕ 翡翠綠勝出 (#10B981)，S / A+ 量化跑分對比。"},
        {"p": 8, "ch": "SECURITY & VERIFICATION", "bg": "#0B0E14", "acc": "#10B981", "gold": "#8B1E24", "title": "ZERO-DEFECT ASIL-D VERIFICATION", "sub": "2-Pass Physical Memory Zeroing (0.00MB) & Chaos Defense", "detail": "P08 · 綠色驗證 PASS (#10B981) ✕ 血紅防禦盾 (#8B1E24)，零缺陷硬門禁。"},
        {"p": 9, "ch": "SCALABILITY & ROADMAP", "bg": "#111318", "acc": "#38BDF8", "gold": "#C89D54", "title": "MULTI-TRACK SCALABILITY ROADMAP", "sub": "From Hackathon Sprint to Industrial-Grade Production Core", "detail": "P09 · 聖殿金時間軸 (#C89D54) ✕ 離子藍，展現賽後落地商業潛力。"},
        {"p": 10, "ch": "ENDGAME & CTA", "bg": "#0B0E14", "acc": "#A5F3FC", "gold": "#C89D54", "title": "REPO, LIVE DEMO URL & FINAL PITCH", "sub": "Explore Code, Inspect Audits & Deploy Autonomous Swarms", "detail": "P10 · 放大展示 GitHub Repo、Live URL 與戰艦終局視覺，氣派收尾！"}
    ]
    
    for page in pages_data:
        s = prs.slides.add_slide(blank_layout)
        
        # 100% Dark Canvas
        bg_shape = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
        bg_shape.fill.solid()
        bg_shape.fill.fore_color.rgb = hex_to_rgb(page["bg"])
        bg_shape.line.fill.background()
        
        # Header Box
        tb = s.shapes.add_textbox(Inches(0.8), Inches(0.5), Inches(11.733), Inches(1.3))
        tf = tb.text_frame
        tf.word_wrap = True
        
        p = tf.paragraphs[0]
        p.text = f"PHANTOM GRID DARK-OPS // {page['ch']} (SLIDE {page['p']:02d}/10)"
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = hex_to_rgb(page["gold"])
        
        p = tf.add_paragraph()
        p.text = page["title"]
        p.font.size = Pt(22)
        p.font.bold = True
        p.font.color.rgb = hex_to_rgb("#F8FAFC")
        p.space_before = Pt(4)
        
        p = tf.add_paragraph()
        p.text = page["sub"]
        p.font.size = Pt(12)
        p.font.color.rgb = hex_to_rgb(page["acc"])
        p.space_before = Pt(4)
        
        # Dark Cyber Terminal Card (#161B26, Opaque Surface)
        card_box = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(2.1), Inches(11.733), Inches(4.7))
        card_box.fill.solid()
        card_box.fill.fore_color.rgb = hex_to_rgb("#161B26")
        card_box.line.color.rgb = hex_to_rgb("#2A3241")
        card_box.line.width = Pt(1.5)
        
        # Card inner content
        tb_c = s.shapes.add_textbox(Inches(1.2), Inches(2.4), Inches(10.9), Inches(4.1))
        tf_c = tb_c.text_frame
        tf_c.word_wrap = True
        
        p = tf_c.paragraphs[0]
        p.text = "【DARK-OPS 賽博終端排版與攻防語義信號】"
        p.font.size = Pt(15)
        p.font.bold = True
        p.font.color.rgb = hex_to_rgb(page["acc"])
        
        p = tf_c.add_paragraph()
        p.text = page["detail"]
        p.font.size = Pt(13)
        p.font.color.rgb = hex_to_rgb("#F8FAFC")
        p.space_before = Pt(10)
        
        p = tf_c.add_paragraph()
        p.text = f"• 核心高亮信號 (Semantic Neon Accent) : {page['acc']}"
        p.font.size = Pt(11)
        p.font.color.rgb = hex_to_rgb("#38BDF8")
        p.space_before = Pt(14)
        
        p = tf_c.add_paragraph()
        p.text = "• 防穿透背板規範 : 100% 不透明 #161B26，邊框 1px solid #2A3241，杜絕線路干擾。"
        p.font.size = Pt(11)
        p.font.color.rgb = hex_to_rgb("#94A3B8")
        p.space_before = Pt(6)
        
        p = tf_c.add_paragraph()
        p.text = "• 評審穿透度標準 : 高飽和螢光色標在昏暗評審現場具備極致閱讀舒適度。"
        p.font.size = Pt(11)
        p.font.color.rgb = hex_to_rgb("#94A3B8")
        p.space_before = Pt(6)

    out_file = os.path.join(os.path.dirname(__file__), "hackathon_10_template.pptx")
    prs.save(out_file)
    print(f"Hackathon 10-page deck successfully saved to: {out_file}")

if __name__ == "__main__":
    build_commercial_12_deck()
    build_hackathon_10_deck()
