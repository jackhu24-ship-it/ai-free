# -*- coding: utf-8 -*-
"""
PHANToM GRID :: 國際賽事級向量四圖一表白皮書 PDF 渲染引擎 (generate_world_class_pdf.py)
最高統帥：🎖️ 霸丸總指揮官 Jack Hu | 執行秘書：👩‍💼 小米
適用標準：IEEE / ISO 26262 ASIL-D / 國際頂級黑客松交付規格
"""

import sys
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.graphics.shapes import Drawing, Rect, String, Line, Polygon

# 強制設定 UTF-8 輸出
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        pass

def build_world_class_whitepaper(output_filename="PHANTOM_GRID_World_Class_Spec.pdf"):
    doc = SimpleDocTemplate(
        output_filename,
        pagesize=A4,
        rightMargin=36, leftMargin=36,
        topMargin=36, bottomMargin=36
    )
    
    styles = getSampleStyleSheet()
    
    # 定義國際級高反差科技風樣式
    title_style = ParagraphStyle(
        'WorldTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=colors.HexColor("#F59E0B"), # 琥珀金
        spaceAfter=10
    )
    
    h1_style = ParagraphStyle(
        'WorldH1',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=13,
        leading=16,
        textColor=colors.HexColor("#38BDF8"), # 科技青
        spaceBefore=12,
        spaceAfter=6
    )
    
    body_style = ParagraphStyle(
        'WorldBody',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13,
        textColor=colors.HexColor("#E2E8F0"), # 柔和淺灰
        spaceAfter=6
    )

    story = []

    # 1. 標題與法律落款
    story.append(Paragraph("PHANTOM GRID :: Autonomous Engine Technical Whitepaper", title_style))
    story.append(Paragraph("<b>RATIFIED & CO-SIGNED BY:</b> 🎖️ COMMANDER JACK HU ✕ 👩‍💼 EXECUTIVE SECRETARY XIAOMI", body_style))
    story.append(Paragraph("<b>Classification:</b> Military-Grade Autonomous Distributed Core | <b>Compliance:</b> ISO 26262 ASIL-D", body_style))
    story.append(Spacer(1, 10))

    # 2. 核心架構白皮書引言
    story.append(Paragraph("1. Executive Summary & Core Topology", h1_style))
    story.append(Paragraph(
        "PHANTOM GRID is engineered for ultra-low latency, deterministic zero-hallucination inference, "
        "and strict hardware boundary enforcement. The architecture adopts a 4-stage pipeline (Ingress, Staging, "
        "Compute, Governance) with zero-allocation memory pools and real-time geometric error dampening.", body_style
    ))

    # --- 向量圖一：系統總體拓撲圖 (Topology Vector Drawing) ---
    story.append(Paragraph("<b>Figure 1: System Topographical Architecture (Vector Render)</b>", h1_style))
    d1 = Drawing(524, 90)
    # 背景底板
    d1.add(Rect(0, 0, 524, 90, fillColor=colors.HexColor("#0B0F19"), strokeColor=colors.HexColor("#38BDF8"), strokeWidth=1, rx=6, ry=6))
    # 節點 1: Ingress
    d1.add(Rect(15, 25, 100, 40, fillColor=colors.HexColor("#1E293B"), strokeColor=colors.HexColor("#38BDF8"), strokeWidth=1, rx=4, ry=4))
    d1.add(String(65, 42, "1. Ingress Gate", fontName="Helvetica-Bold", fontSize=9, fillColor=colors.white, textAnchor="middle"))
    # 箭頭 1
    d1.add(Line(115, 45, 145, 45, strokeColor=colors.HexColor("#F59E0B"), strokeWidth=2))
    d1.add(Polygon([145, 48, 153, 45, 145, 42], fillColor=colors.HexColor("#F59E0B"), strokeColor=colors.HexColor("#F59E0B")))
    # 節點 2: Staging
    d1.add(Rect(153, 25, 100, 40, fillColor=colors.HexColor("#1E293B"), strokeColor=colors.HexColor("#38BDF8"), strokeWidth=1, rx=4, ry=4))
    d1.add(String(203, 42, "2. VRAM Staging", fontName="Helvetica-Bold", fontSize=9, fillColor=colors.white, textAnchor="middle"))
    # 箭頭 2
    d1.add(Line(253, 45, 283, 45, strokeColor=colors.HexColor("#F59E0B"), strokeWidth=2))
    d1.add(Polygon([283, 48, 291, 45, 283, 42], fillColor=colors.HexColor("#F59E0B"), strokeColor=colors.HexColor("#F59E0B")))
    # 節點 3: Compute
    d1.add(Rect(291, 25, 100, 40, fillColor=colors.HexColor("#1E293B"), strokeColor=colors.HexColor("#38BDF8"), strokeWidth=1, rx=4, ry=4))
    d1.add(String(341, 42, "3. Fused Compute", fontName="Helvetica-Bold", fontSize=9, fillColor=colors.white, textAnchor="middle"))
    # 箭頭 3
    d1.add(Line(391, 45, 421, 45, strokeColor=colors.HexColor("#F59E0B"), strokeWidth=2))
    d1.add(Polygon([421, 48, 429, 45, 421, 42], fillColor=colors.HexColor("#F59E0B"), strokeColor=colors.HexColor("#F59E0B")))
    # 節點 4: Governance
    d1.add(Rect(429, 25, 80, 40, fillColor=colors.HexColor("#1E293B"), strokeColor=colors.HexColor("#38BDF8"), strokeWidth=1, rx=4, ry=4))
    d1.add(String(469, 42, "4. ZDR Audit", fontName="Helvetica-Bold", fontSize=9, fillColor=colors.white, textAnchor="middle"))
    story.append(d1)
    story.append(Spacer(1, 8))

    # --- 向量圖二：全生命週期時序流向 (Sequence Diagram Vector) ---
    story.append(Paragraph("<b>Figure 2: Full Lifecycle Interaction Sequence</b>", h1_style))
    d2 = Drawing(524, 75)
    d2.add(Rect(0, 0, 524, 75, fillColor=colors.HexColor("#0B0F19"), strokeColor=colors.HexColor("#38BDF8"), strokeWidth=1, rx=6, ry=6))
    d2.add(String(20, 50, "[Client Request] ──> [API Gateway] ──> [Triton Fused Core] ──> [Critic Agent (1.35x Damping)] ──> [ZDR Shredder]", fontName="Helvetica", fontSize=8, fillColor=colors.HexColor("#38BDF8")))
    d2.add(String(20, 25, "Status: Deterministic Execution | VRAM Guard: < 50GB Hard Limit | Audit: SHA-256 Git Seal", fontName="Helvetica-Bold", fontSize=8, fillColor=colors.HexColor("#34D399")))
    story.append(d2)
    story.append(Spacer(1, 8))

    # --- 向量圖三：動態阻尼與狀態轉移 (State Machine Vector) ---
    story.append(Paragraph("<b>Figure 3: Dynamic Damping & State Transition Machine</b>", h1_style))
    d3 = Drawing(524, 60)
    d3.add(Rect(0, 0, 524, 60, fillColor=colors.HexColor("#0B0F19"), strokeColor=colors.HexColor("#38BDF8"), strokeWidth=1, rx=6, ry=6))
    d3.add(String(20, 38, "[Normal Flow (e <= 0.08)]  ==>  [Drift Detected]  ==>  [1.35x Rigid Damping Active]  ==>  [Anchor Freeze / ZDR]", fontName="Helvetica-Bold", fontSize=8, fillColor=colors.HexColor("#FACC15")))
    d3.add(String(20, 18, "Failure Recovery: Automatic Backoff Reclaim & Fallback Stream Routing.", fontName="Helvetica", fontSize=8, fillColor=colors.HexColor("#94A3B8")))
    story.append(d3)
    story.append(Spacer(1, 8))

    # --- 向量圖四：安全邊界與顯存熔斷 (Safety Boundary Vector) ---
    story.append(Paragraph("<b>Figure 4: Enclave Boundaries & VRAM Circuit Breaker</b>", h1_style))
    d4 = Drawing(524, 50)
    d4.add(Rect(0, 0, 524, 50, fillColor=colors.HexColor("#0B0F19"), strokeColor=colors.HexColor("#EF4444"), strokeWidth=1.5, rx=6, ry=6))
    d4.add(String(20, 20, "CRITICAL ENCLAVE: ||q|| = 1.0 | det(R) = 1.0 | Hard VRAM Fuse @ 50GB | Zero Data Retention (ZDR)", fontName="Helvetica-Bold", fontSize=8, fillColor=colors.HexColor("#EF4444")))
    story.append(d4)
    story.append(Spacer(1, 10))

    # --- 表一：系統資源調配與防禦矩陣表 (Matrix Table) ---
    story.append(Paragraph("<b>Table 1: System Resource Allocation & Defense Matrix</b>", h1_style))
    table_data = [
        ["Phase Code", "Core Monitoring Metric", "Normal Specification", "Automatic Defense / Fuse", "Fallback / Recovery Path"],
        ["Phase 1", "Tensor Continuity", "No NaN/Inf, det(R)=1.0", "Reject Invalid Ingress", "Trigger 400 Bad Request"],
        ["Phase 2", "VRAM Allocation", "Total VRAM < 50GB", "Backoff Reject on Overload", "Clear Cache, Fallback to CPU"],
        ["Phase 3", "Geometric Residual", "Residual e <= 0.08", "Apply 1.35x Rigid Damping", "Anchor Freeze & Rollback"],
        ["Phase 4", "Memory Retention", "0.00 MB Residual", "Local zero_() Override", "Forced Sector Overwrite & S3 Audit"]
    ]
    
    t = Table(table_data, colWidths=[55, 95, 95, 125, 154])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1E293B")),
        ('TEXTCOLOR', (0,0), (-1,0), colors.HexColor("#F59E0B")),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#334155")),
        ('BACKGROUND', (0,1), (-1,-1), colors.HexColor("#0F172A")),
        ('TEXTCOLOR', (0,1), (-1,-1), colors.HexColor("#E2E8F0")),
    ]))
    
    story.append(KeepTogether([t]))
    
    doc.build(story)
    print(f"✔ [WORLD-CLASS PDF GENERATED] Successfully built {output_filename}")

if __name__ == "__main__":
    build_world_class_whitepaper()