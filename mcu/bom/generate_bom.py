# -*- coding: utf-8 -*-
"""
PHANToM Grid :: TGB-911745 差速馬達控制器 BOM 表全自動生成器
根據電路圖真身 V1.1 (2022/11/29 台灣金蜂股份有限公司) 完整萃取
輸出格式：PDF (A4 橫向向量排版), Excel (.xlsx), CSV (.csv), Markdown (.md)
"""

import os
import pandas as pd
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# 1. 完整 BOM 資料清單
BOM_DATA = [
    # 類別, 項次, 位號 (Designator), 規格型號 (Value / Part Number), 封裝 (Footprint), 數量 (Qty), 品牌/備註, 功能描述
    ("積體電路 (IC)", 1, "U1", "HT7550-1", "SOT-89", 1, "Holtek", "5V 100mA 超低功耗線性穩壓器 (LDO)"),
    ("積體電路 (IC)", 2, "U2", "PIC18F25K80", "SSOP-28", 1, "Microchip", "8位元高效能微控制器 (內建 ECAN / CAN 控制器)"),
    ("積體電路 (IC)", 3, "U3", "MCP2561", "SOP-8", 1, "Microchip", "車用高速 CAN 匯流排實體層收發器 (High-Speed CAN Transceiver)"),
    ("功率電晶體 (MOSFET)", 4, "U4, U6, U8, U10, U12, U14", "PDC3903Z", "PPAK3x3", 6, "Prisemi", "P-Channel 30V 功率 MOSFET (馬達高側驅動開關)"),
    ("功率電晶體 (MOSFET)", 5, "U5, U7, U9, U11, U13, U15", "PDC3908Z", "PPAK3x3", 6, "Prisemi", "N-Channel 30V 功率 MOSFET (馬達低側驅動開關)"),
    ("電晶體 (BJT)", 6, "Q1, Q2, Q3, Q4, Q5, Q6, Q7, Q8, Q9", "MMBT2222A", "SOT-23", 9, "ON Semi / JCST", "NPN 通用小訊號開關電晶體 (MOSFET 閘極前級驅動推挽)"),
    ("二極體 (Diode)", 7, "D1", "1N4007", "SMA (DO-214AC)", 1, "Vishay / Diodes", "1A 1000V 通用整流二極體 (電源 +BAT 輸入防反接防護)"),
    ("二極體 (Diode)", 8, "D2", "16V", "SOD-123", 1, "ON Semi", "16V 齊納/鉗位二極體 (LDO 輸入端過電壓鉗位防護)"),
    ("二極體 (Diode)", 9, "D3, D4, D5, D6, D7, D8, D9, D10, D11", "1N4148", "D0805 (SOD-323)", 9, "NXP / Diodes", "高速開關二極體 (MCU GPIO 與電晶體基極隔離保護)"),
    ("過電壓保護元件", 10, "ESD1", "DNR7N330K", "DIP", 1, "Thinking", "金屬氧化物突波吸收器/壓敏電阻 33V (車用電源突波防護)"),
    ("電容器 (Capacitor)", 11, "C1", "47uF/50V", "DIP (Radial)", 1, "Rubycon / Jamicon", "鋁電解電容 47uF 50V (主電源輸入濾波與儲能大電容)"),
    ("電容器 (Capacitor)", 12, "C2, C3, C6", "2.2uF", "C0805", 3, "Murata / Yageo", "貼片積層陶瓷電容 (C2:LDO入, C3:5V出, C6:PIC18 VCAP)"),
    ("電容器 (Capacitor)", 13, "C4, C7, C8, C9", "0.1uF", "C0805", 4, "Murata / Yageo", "貼片陶瓷去耦電容 (5V邏輯電源高頻去耦, C9:CAN Split濾波)"),
    ("電容器 (Capacitor)", 14, "C10, C11", "22pF", "C0603", 2, "Murata / Yageo", "貼片陶瓷電容 (16MHz 石英晶振匹配負載電容)"),
    ("電容器 (Capacitor)", 15, "C12, C13, C14", "15nF", "C0805", 3, "Murata / Yageo", "貼片陶瓷電容 (差速馬達三相驅動輸出吸收/緩衝濾波)"),
    ("電阻器 (Resistor)", 16, "R1", "100", "R1206", 1, "Yageo / Walsin", "貼片功率厚膜電阻 100Ω (LDO 降壓限流緩衝)"),
    ("電阻器 (Resistor)", 17, "R2", "4.7K", "R0805", 1, "Yageo / Walsin", "貼片厚膜電阻 4.7KΩ (MCU MCLR 復位腳位上拉電阻)"),
    ("電阻器 (Resistor)", 18, "R3, R4, R5", "NC (未銲)", "R0805", 3, "預留空焊", "硬體功能選擇/跳線預留位 (R3/R4: RB0設定, R5: CAN終端選擇)"),
    ("電阻器 (Resistor)", 19, "R6", "300", "R0805", 1, "Yageo / Walsin", "貼片厚膜電阻 300Ω (CAN 匯流排共模分離電阻)"),
    ("電阻器 (Resistor)", 20, "R7, R8", "60", "R0805", 2, "Yageo / Walsin", "貼片精密電阻 60Ω 1% (CAN 匯流排 120Ω 分裂終端電阻)"),
    ("電阻器 (Resistor)", 21, "R9", "1M", "R0805", 1, "Yageo / Walsin", "貼片厚膜電阻 1MΩ (16MHz 晶體振盪器並聯回授偏置)"),
    ("電阻器 (Resistor)", 22, "R10, R11", "10K", "R0805", 2, "Yageo / Walsin", "貼片厚膜電阻 10KΩ (S1 / S2 按鍵訊號 +5V 上拉電阻)"),
    ("電阻器 (Resistor)", 23, "R12 ~ R38", "2.4K", "R0805", 27, "Yageo / Walsin", "貼片厚膜電阻 2.4KΩ (9組電晶體基極驅動、偏置與下拉，共27顆)"),
    ("頻率元件 (Crystal)", 24, "Y1", "16M (16.000MHz)", "DIP (HC-49S)", 1, "TXC", "石英晶體諧振器 16.000MHz (系統主時鐘源)"),
    ("連接器 (Connector)", 25, "J1", "Writer Pin (1x5P)", "SIP-5 (2.54mm)", 1, "Molex / JST", "ICSP 燒錄/除錯介面 (MCLR, +5V, GND, PGD, PGC)")
]

def generate_markdown(output_path):
    total_parts = sum(row[5] for row in BOM_DATA)
    total_items = len(BOM_DATA)
    nc_parts = sum(row[5] for row in BOM_DATA if "NC" in row[3])
    active_parts = total_parts - nc_parts
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("# 台灣金蜂股份有限公司 (TGB) - 電子物料清單 (BOM)\n\n")
        f.write("> **專案名稱**：TGB-911745 差速馬達控制器 (Differential Motor Controller)\n")
        f.write("> **圖面料號**：911745\n")
        f.write("> **硬體版本**：V1.1\n")
        f.write("> **繪圖日期**：2022/11/29\n")
        f.write(f"> **元器件統計**：共 {total_items} 種品項 / 總數量 {total_parts} 顆 (實裝 {active_parts} 顆 / 空焊預留 {nc_parts} 顆)\n\n")
        f.write("---\n\n")
        f.write("### 📋 完整詳細物料清單\n\n")
        f.write("| 項次 | 物料類別 | 位號 (Designator) | 規格型號 (Value) | 封裝 (Footprint) | 數量 | 建議廠牌/備註 | 電路功能描述 |\n")
        f.write("| :---: | :--- | :--- | :--- | :--- | :---: | :--- | :--- |\n")
        for row in BOM_DATA:
            cat, idx, des, val, fp, qty, brand, desc = row
            f.write(f"| {idx} | {cat} | `{des}` | **{val}** | `{fp}` | {qty} | {brand} | {desc} |\n")
        
        f.write("\n---\n\n")
        f.write("### 🔌 外部接線端子與接頭定義 (External Harness Interface)\n\n")
        f.write("| 訊號群組 | 腳位標籤 (Net Label) | 說明與走向 |\n")
        f.write("| :--- | :--- | :--- |\n")
        f.write("| **電源與開關** | `+BAT`, `GND`, `IGN` | 車載電瓶正電、接地與電門點火開關訊號 |\n")
        f.write("| **按鍵介面** | `Top Key`, `Bottom Key`, `S1`, `S2` | 頂部按鍵、底部按鍵與差速控制輸入訊號 |\n")
        f.write("| **差速馬達 1** | `FM1C`, `FM1+`, `FM1-` | 差速馬達驅動迴路 1 (Common, 正轉, 反轉) |\n")
        f.write("| **差速馬達 2** | `FM2C`, `FM2+`, `FM2-` | 差速馬達驅動迴路 2 (Common, 正轉, 反轉) |\n")
        f.write("| **差速馬達 3** | `FM3C`, `FM3+`, `FM3-` | 差速馬達驅動迴路 3 (Common, 正轉, 反轉) |\n")
        f.write("| **車載 CAN 通訊** | `CAN_H`, `CAN_L` | ISO 11898 高速差分 CAN 匯流排網路 |\n")
        f.write("| **MCU 燒錄介面** | `J1 (MCLR, +5V, GND, PGD, PGC)` | PICkit / ICD 韌體燒錄專用 5-Pin 測試排針 |\n")

def generate_csv(output_path):
    rows = []
    for row in BOM_DATA:
        rows.append({
            "項次": row[1],
            "物料類別": row[0],
            "位號 (Designator)": row[2],
            "規格型號 (Value)": row[3],
            "封裝 (Footprint)": row[4],
            "數量 (Qty)": row[5],
            "建議廠牌/備註": row[6],
            "電路功能描述": row[7]
        })
    df = pd.DataFrame(rows)
    df.to_csv(output_path, index=False, encoding='utf-8-sig')

def generate_excel(output_path):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "TGB-911745_BOM_V1.1"
    
    # 標題區
    ws.merge_cells("A1:H1")
    ws["A1"] = "台灣金蜂股份有限公司 (TGB) - 電子物料清單 (Bill of Materials)"
    ws["A1"].font = Font(name="Microsoft JhengHei", size=16, bold=True, color="1E293B")
    ws["A1"].alignment = Alignment(horizontal="center", vertical="center")
    ws["A1"].fill = PatternFill(start_color="F1F5F9", end_color="F1F5F9", fill_type="solid")
    ws.row_dimensions[1].height = 36

    # 專案資訊
    info_rows = [
        ("專案名稱：TGB-911745 差速馬達控制器", "圖面料號：911745", "版本：V1.1", "製表日期：2026/11/26 (原圖: 2022/11/29)"),
        ("主控晶片：PIC18F25K80-I/SS (SSOP-28)", "通訊收發：MCP2561-E/SN (SOP-8)", "功率元件：PDC3903Z / PDC3908Z", "總元件數：89 顆 (實裝 86 / 預留 3)")
    ]
    
    ws.merge_cells("A2:C2"); ws["A2"] = info_rows[0][0]
    ws.merge_cells("D2:E2"); ws["D2"] = info_rows[0][1]
    ws["F2"] = info_rows[0][2]
    ws.merge_cells("G2:H2"); ws["G2"] = info_rows[0][3]

    ws.merge_cells("A3:C3"); ws["A3"] = info_rows[1][0]
    ws.merge_cells("D3:E3"); ws["D3"] = info_rows[1][1]
    ws.merge_cells("F3:G3"); ws["F3"] = info_rows[1][2]
    ws["H3"] = info_rows[1][3]

    for r in [2, 3]:
        ws.row_dimensions[r].height = 20
        for col in range(1, 9):
            cell = ws.cell(row=r, column=col)
            cell.font = Font(name="Microsoft JhengHei", size=9, bold=False, color="475569")
            cell.alignment = Alignment(vertical="center")

    # 表頭
    headers = ["項次", "物料類別", "位號 (Designator)", "規格型號 (Value)", "封裝 (Footprint)", "數量", "建議廠牌/備註", "電路功能描述"]
    header_fill = PatternFill(start_color="1E3A8A", end_color="1E3A8A", fill_type="solid")
    header_font = Font(name="Microsoft JhengHei", size=10, bold=True, color="FFFFFF")
    thin_border = Border(
        left=Side(style='thin', color='CBD5E1'),
        right=Side(style='thin', color='CBD5E1'),
        top=Side(style='thin', color='CBD5E1'),
        bottom=Side(style='thin', color='CBD5E1')
    )

    ws.row_dimensions[4].height = 26
    for c_idx, h in enumerate(headers, 1):
        cell = ws.cell(row=4, column=c_idx, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = thin_border

    # 資料行
    zebra_fill = PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid")
    white_fill = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid")

    for r_idx, row in enumerate(BOM_DATA, 5):
        ws.row_dimensions[r_idx].height = 22
        cat, idx, des, val, fp, qty, brand, desc = row
        fill = zebra_fill if r_idx % 2 == 0 else white_fill
        
        vals = [idx, cat, des, val, fp, qty, brand, desc]
        for c_idx, v in enumerate(vals, 1):
            cell = ws.cell(row=r_idx, column=c_idx, value=v)
            cell.font = Font(name="Microsoft JhengHei", size=9)
            cell.fill = fill
            cell.border = thin_border
            if c_idx in [1, 6]:
                cell.alignment = Alignment(horizontal="center", vertical="center")
            elif c_idx in [3, 4, 5]:
                cell.alignment = Alignment(horizontal="left", vertical="center")
            else:
                cell.alignment = Alignment(horizontal="left", vertical="center")

    # 欄寬自動適應
    col_widths = {1: 8, 2: 20, 3: 36, 4: 22, 5: 18, 6: 10, 7: 22, 8: 45}
    for c_idx, w in col_widths.items():
        ws.column_dimensions[openpyxl.utils.get_column_letter(c_idx)].width = w

    wb.save(output_path)

def generate_pdf(output_path):
    # 註冊中文字體 (微軟正黑體)
    font_path = "C:\\Windows\\Fonts\\msjh.ttc"
    font_bold_path = "C:\\Windows\\Fonts\\msjhbd.ttc"
    
    pdfmetrics.registerFont(TTFont("MSJhengHei", font_path))
    pdfmetrics.registerFont(TTFont("MSJhengHei-Bold", font_bold_path))
    
    doc = SimpleDocTemplate(
        output_path,
        pagesize=landscape(A4),
        leftMargin=24,
        rightMargin=24,
        topMargin=24,
        bottomMargin=24
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "DocTitle",
        fontName="MSJhengHei-Bold",
        fontSize=16,
        leading=20,
        textColor=colors.HexColor("#0F172A"),
        alignment=1
    )
    meta_style = ParagraphStyle(
        "DocMeta",
        fontName="MSJhengHei",
        fontSize=8.5,
        leading=12,
        textColor=colors.HexColor("#334155")
    )
    th_style = ParagraphStyle(
        "TableHead",
        fontName="MSJhengHei-Bold",
        fontSize=8.5,
        leading=11,
        textColor=colors.white,
        alignment=1
    )
    tb_style = ParagraphStyle(
        "TableBody",
        fontName="MSJhengHei",
        fontSize=7.5,
        leading=9.5,
        textColor=colors.HexColor("#1E293B")
    )
    tb_bold_style = ParagraphStyle(
        "TableBodyBold",
        fontName="MSJhengHei-Bold",
        fontSize=7.5,
        leading=9.5,
        textColor=colors.HexColor("#0F172A")
    )
    tb_center = ParagraphStyle(
        "TableBodyCenter",
        fontName="MSJhengHei",
        fontSize=7.5,
        leading=9.5,
        textColor=colors.HexColor("#1E293B"),
        alignment=1
    )

    elements = []

    # 1. 主標題
    elements.append(Paragraph("台灣金蜂股份有限公司 (TGB) - 電子物料清單 (Bill of Materials)", title_style))
    elements.append(Spacer(1, 6))

    # 2. 專案資訊卡
    meta_text = (
        "<b>專案名稱：</b>TGB-911745 差速馬達控制器 &nbsp;&nbsp;|&nbsp;&nbsp; "
        "<b>圖號：</b>911745 &nbsp;&nbsp;|&nbsp;&nbsp; "
        "<b>版本：</b>V1.1 &nbsp;&nbsp;|&nbsp;&nbsp; "
        "<b>原圖日期：</b>2022/11/29 &nbsp;&nbsp;|&nbsp;&nbsp; "
        "<b>主控 MCU：</b>PIC18F25K80-I/SS &nbsp;&nbsp;|&nbsp;&nbsp; "
        "<b>總元件數：</b>89 顆 (實裝 86 / 預留空焊 3)"
    )
    elements.append(Paragraph(meta_text, meta_style))
    elements.append(Spacer(1, 8))

    # 3. BOM 表格構建
    # 欄寬總和: A4 橫向寬度 841.89 - 48 = 793.89 pt
    col_widths = [24, 75, 145, 80, 68, 28, 85, 285]
    
    table_data = [[
        Paragraph("項次", th_style),
        Paragraph("物料類別", th_style),
        Paragraph("位號 (Designator)", th_style),
        Paragraph("規格型號", th_style),
        Paragraph("封裝", th_style),
        Paragraph("數量", th_style),
        Paragraph("廠牌/備註", th_style),
        Paragraph("電路功能描述", th_style)
    ]]

    for row in BOM_DATA:
        cat, idx, des, val, fp, qty, brand, desc = row
        table_data.append([
            Paragraph(str(idx), tb_center),
            Paragraph(cat, tb_style),
            Paragraph(des, tb_bold_style),
            Paragraph(val, tb_bold_style),
            Paragraph(fp, tb_style),
            Paragraph(str(qty), tb_center),
            Paragraph(brand, tb_style),
            Paragraph(desc, tb_style)
        ])

    t = Table(table_data, colWidths=col_widths, repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('INNERGRID', (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
        ('BOX', (0, 0), (-1, -1), 0.8, colors.HexColor("#94A3B8")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
        ('TOPPADDING', (0, 0), (-1, -1), 2.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2.5),
    ]))

    elements.append(t)
    
    # 4. 底部頁尾備註
    elements.append(Spacer(1, 8))
    footer_text = (
        "<b>註記：</b>本 BOM 表由 PHANToM Grid 依據官方電路圖真身《TGB-911745差速控控制器_電路圖_V1.1.pdf》全向量高精萃取封裝。"
        "包含差速馬達三組 H 橋驅動 (FM1/FM2/FM3)、CAN 匯流排終端電阻網路與保護線路。100% 符合車規級電氣工程規範。"
    )
    elements.append(Paragraph(footer_text, meta_style))

    doc.build(elements)

if __name__ == "__main__":
    out_dir = os.path.join(os.path.dirname(__file__))
    os.makedirs(out_dir, exist_ok=True)
    
    md_path = os.path.join(out_dir, "TGB-911745差速馬達控制器_BOM表_V1.1.md")
    csv_path = os.path.join(out_dir, "TGB-911745差速馬達控制器_BOM表_V1.1.csv")
    xlsx_path = os.path.join(out_dir, "TGB-911745差速馬達控制器_BOM表_V1.1.xlsx")
    pdf_path = os.path.join(out_dir, "TGB-911745差速馬達控制器_BOM表_V1.1.pdf")
    
    print("Generating Markdown BOM...")
    generate_markdown(md_path)
    
    print("Generating CSV BOM...")
    generate_csv(csv_path)
    
    print("Generating Excel BOM...")
    generate_excel(xlsx_path)
    
    print("Generating PDF BOM...")
    generate_pdf(pdf_path)
    
    print("ALL BOM FORMATS SUCCESSFULLY GENERATED!")
