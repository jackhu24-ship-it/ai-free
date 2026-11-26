# -*- coding: utf-8 -*-
"""
PHANToM Grid :: TGB-911745 / TGB-912724.X 差速馬達控制器
韌體原始碼 (PIC18F25K80 ASM) 白話深度拆解說明書生成器 (v2.0 雙頁工藝平衡版)
輸出：高質感 PDF 工程白話手冊 (A4 直式兩頁平衡排版) 與 Markdown 完整手冊
"""

import os
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

MD_CONTENT = """# 台灣金蜂 (TGB) 差速馬達控制器 韌體原始碼白話解密與工程說明書

> **晶片型號**：Microchip PIC18F25K80 (8-Bit nanoWatt XLP, 64MHz)  
> **專案代號**：TGB-911745 / TGB-912724.X  
> **硬體版本**：V1.1 (2022/11/29)  
> **韌體版本**：V1.0 (2023/02/18)  
> **適用載具**：TGB 全地形越野車 / 沙灘車 (ATV / UTV 系列)

---

## 💡 一、 一句話看懂這支程式在做什麼？

這支組合語言程式就像是越野車底盤的**「四驅與差速器總指揮官」**！

在開越野車時，駕駛員會按龍頭把手上的「四驅按鍵」或「差速鎖按鍵」。這顆 PIC18F25K80 微控制器接到命令後，**不會傻傻地直接硬切換**，而是會：
1. **先用 CAN 匯流排看一眼當前車速**：如果車子還在跑（車速 > 0），絕對禁止切換！防止齒輪高速硬碰硬撞爛！
2. **檢查現在是不是排在 P 檔（停車檔）**：如果是停在斜坡排入 P 檔，自動把後輪差速器鎖死，防止車子滑動溜車！
3. **安全無虞才驅動馬達**：透過 H 橋電路控制 3 顆小型直流致動馬達，將機械狗齒（Dog Clutch）推到位。
4. **0.5 秒後立刻給馬達斷電睡覺**：齒輪推到位後機械會自己咬住，微控制器立刻切斷馬達電流，防止馬達線圈持續通電過熱燒掉！
5. **回報儀表板點燈**：最後透過 CAN 匯流排發送代碼給液晶儀表板，點亮「2WD」、「4WD」或「DIFF LOCK」指示燈！

---

## 🚗 二、 車輛四大作戰模式與馬達聯動矩陣

程式中用一個狀態計數器 `Mode_Counter`（值為 0~3）來管理四種驅動模式：

| 模式編號 (`Mode_Counter`) | 驅動模式名稱 | 馬達 1 (FM1: 後差速) | 馬達 2 (FM2: 2WD/4WD) | 馬達 3 (FM3: 前差速) | CAN 儀表代碼 | 適合路況與白話說明 |
| :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| **模式 0** | **2WD 模式**<br>*(兩輪驅動)* | 向左轉<br>(開鎖釋放) | 向左轉<br>(脫開前軸) | 向左轉<br>(前差速開放) | `0x04` | **一般公路、乾燥柏油路**。<br>只有後輪有動力，轉向輕快，過彎左右輪速不同不會跳胎，最省油。 |
| **模式 1** | **2WD + Rear Lock**<br>*(後差速鎖定)* | 向右轉<br>(後差速硬鎖) | 向左轉<br>(脫開前軸) | 向左轉<br>(前差速開放) | `0x06` | **輕度泥濘、碎石路、陡坡起步**。<br>依然是兩輪驅動，但後軸左右兩顆輪子硬鎖同步轉動，單輪懸空不會打滑。 |
| **模式 2** | **4WD + Rear Lock**<br>*(四驅＋後差鎖)* | 向右轉<br>(後差速硬鎖) | 向右轉<br>(接合前軸) | 向左轉<br>(前差速開放) | `0x02` | **重度爛泥、陡坡攀岩、深沙地**。<br>前軸接通動力變四驅，且後軸維持鎖死，全車三輪以上有極大抓地力。 |
| **模式 3** | **4WD + All Lock**<br>*(四驅前後全差速鎖)* | 向右轉<br>(後差速硬鎖) | 向右轉<br>(接合前軸) | 向右轉<br>(前差速硬鎖) | `0x22` | **極限脫困、陷入爛泥坑中**。<br>前後左右四顆輪子 100% 強制同步轉動！只要有一顆輪子抓得到地就能爬出來！ |

---

## ⚙️ 三、 三顆馬達是怎麼動的？（電路與代碼對照）

電路圖中的 12 顆大功率 MOSFET（U4 ~ U15）組成了三組獨立的 H 橋驅動器：
- **馬達 1 (FM1) ：由 RA0, RA1, RA2 控制 (後軸差速鎖定致動器)**
- **馬達 2 (FM2) ：由 RB1, RB2, RC3 控制 (2WD/4WD 分動箱致動器)**
- **馬達 3 (FM3) ：由 RC0, RC1, RC2 控制 (前軸差速鎖定致動器)**

動作邏輯：
- **向右轉 (`MotorX_Right`)**：MOSFET 導通正極與負極，馬達順時針旋轉，推動撥叉**「接合／鎖定」**。
- **向左轉 (`MotorX_Left`)**：反向切換 MOSFET，馬達逆時針旋轉，推動撥叉**「分開／解鎖」**。
- **關閉電源 (`MotorX_Off`)**：切斷上下所有 MOSFET，馬達煞車停轉，防止過流。

---

## 🛡️ 四、 三大車規級保命安全防禦機制（為什麼車子永遠玩不壞？）

1. **【車速行駛互鎖 (Speed Interlock)】**：
   - 程式在 `Main_Check_Key` 檢驗 `Set_Speed_Zero_Flag`。
   - 若車速大於零（車子正在滑行或奔馳），**按鍵直接丟棄忽略**！杜絕越野行駛中誤觸按鍵導致機械齒輪高速咬死暴裂！
2. **【P 檔自動上鎖防溜車 (Parking Lock Automation)】**：
   - 微控制器透過 CAN 匯流排隨時監聽變速箱檔位（`Gear_Register`）。一旦駕駛排入 P 檔（駐車檔），
   - 系統自動暫存目前模式並**強制將後軸差速器上鎖**（跳入 Mode 1 或 3），保證越野車停在陡斜山坡時兩後輪鎖死絕不溜滑；打回前進檔時自動復原原設定。
3. **【馬達 0.5 秒限時斷電 (Motor Sleep Auto Cutoff)】**：
   - 差速器撥叉推入齒輪嚙合僅需 200~300ms，機械卡位後若馬達持續堵轉，線圈會在數秒內因過熱燒燬。
   - 程式中 `Motor_Sleep_Function` 設定極限計時器，於 0.5 秒後硬性調用 `Disable_Motor` 切斷 H 橋供電，達成零靜態發熱、零浪費電瓶電力。

---

## 📡 五、 車載 CAN 匯流排通訊協議與儀表板聯動

- **接收 ID `0x069` (車速訊號)**：以 100Hz 速率截獲當前車速（Byte 0 與 Byte 1），存入 `Speed_Register`。
- **接收 ID `0x100` (變速箱檔位)**：接收檔位開關送來的當前檔位代碼（Byte 3），用以判定是否進入 P 檔駐車狀態。
- **發送狀態碼**：完成切換後將狀態碼寫入 `TXB0D1` 廣播至儀表板，驅動儀表 LCD 點亮四驅與差速鎖圖標：
  - `0x04`：2WD
  - `0x06`：2WD + 後差速鎖
  - `0x02`：4WD + 後差速鎖
  - `0x22`：4WD + 前後全差速鎖

---

## 🗺️ 六、 原始碼專案架構速查清冊

| 檔案模組 | 核心行數 | 職責與白話定位 |
| :--- | :---: | :--- |
| **`Pic18F25K80.asm`** | 483行 | **主程式總司令部**：主迴圈狀態機調度、車速與檔位安全過濾、按鍵模式累加、馬達睡眠定時控制。 |
| **`Initial.inc`** | 346行 | **開機配置中心**：啟動 64MHz 高速時脈 (16MHz x 4 PLL)、配置 PORTA/B/C 數位 I/O 方向、初始化 CAN 控制器。 |
| **`Interrupt.inc`** | 139行 | **即時中斷核心**：Timer2 250Hz 按鈕去彈跳掃描（50 次連續驗收，防抖濾波）、CAN RXB0/RXB1 封包即時硬體截獲。 |
| **`Use_Register.inc`** | 206行 | **暫存器與巨集庫**：變數地址分配、各模式旗標定義、馬達 1~3 正轉/反轉/停轉之組合語言巨集 (Macros)。 |

---

## 🔧 七、 產線燒錄、除錯與常見故障排查 SOP

1. **韌體燒錄介面 (J1 ICSP)**：
   - 燒錄工具：Microchip PICkit 3 / PICkit 4 / ICD 4
   - 針腳定義：Pin 1: `MCLR` (復位/高壓燒錄)、Pin 2: `+5V`、Pin 3: `GND`、Pin 4: `PGD` (資料線/RB7)、Pin 5: `PGC` (時脈線/RB6)。
2. **常見故障現象與排查法**：
   - **現象 A：按下把手按鍵，儀表燈號與馬達完全沒反應？**
     - 排查 1：檢查 CAN 匯流排是否收到錯誤的非零車速（`Speed_Register > 0` 觸發安全鎖死）。
     - 排查 2：檢查 `PORTB,4` (Bottom Key) 與 `PORTB,5` (Top Key) 電平是否隨按鍵按下接地。
   - **現象 B：儀表燈號有變，但差速器沒有切換動作？**
     - 排查 1：測量車載 `+BAT` 電源與保險絲，確認 12V 有送到 H 橋 MOSFET。
     - 排查 2：檢查 MOSFET 閘極電晶體 Q1~Q9 是否擊穿，或致動馬達齒輪機構卡死。
"""

def generate_markdown(output_path):
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(MD_CONTENT)

def generate_pdf(output_path):
    font_path = "C:\\Windows\\Fonts\\msjh.ttc"
    font_bold_path = "C:\\Windows\\Fonts\\msjhbd.ttc"
    
    pdfmetrics.registerFont(TTFont("MSJhengHei", font_path))
    pdfmetrics.registerFont(TTFont("MSJhengHei-Bold", font_bold_path))
    
    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        leftMargin=32,
        rightMargin=32,
        topMargin=28,
        bottomMargin=28
    )

    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        "DocTitle",
        fontName="MSJhengHei-Bold",
        fontSize=17,
        leading=21,
        textColor=colors.HexColor("#0F172A"),
        alignment=1
    )
    subtitle_style = ParagraphStyle(
        "DocSubtitle",
        fontName="MSJhengHei-Bold",
        fontSize=10.5,
        leading=14,
        textColor=colors.HexColor("#1E3A8A"),
        alignment=1
    )
    meta_style = ParagraphStyle(
        "DocMeta",
        fontName="MSJhengHei",
        fontSize=8,
        leading=11,
        textColor=colors.HexColor("#334155")
    )
    h1_style = ParagraphStyle(
        "Heading1",
        fontName="MSJhengHei-Bold",
        fontSize=11.5,
        leading=15,
        textColor=colors.HexColor("#1E3A8A"),
        spaceBefore=8,
        spaceAfter=4
    )
    body_style = ParagraphStyle(
        "Body",
        fontName="MSJhengHei",
        fontSize=8.2,
        leading=12,
        textColor=colors.HexColor("#1E293B"),
        spaceAfter=3
    )
    callout_style = ParagraphStyle(
        "Callout",
        fontName="MSJhengHei",
        fontSize=8,
        leading=11.5,
        textColor=colors.HexColor("#0F172A")
    )
    th_style = ParagraphStyle(
        "TableHead",
        fontName="MSJhengHei-Bold",
        fontSize=7.8,
        leading=9.5,
        textColor=colors.white,
        alignment=1
    )
    tb_style = ParagraphStyle(
        "TableBody",
        fontName="MSJhengHei",
        fontSize=7.2,
        leading=9.2,
        textColor=colors.HexColor("#1E293B")
    )
    tb_bold_center = ParagraphStyle(
        "TableBodyBoldCenter",
        fontName="MSJhengHei-Bold",
        fontSize=7.2,
        leading=9.2,
        textColor=colors.HexColor("#0F172A"),
        alignment=1
    )

    elements = []

    # ========================== PAGE 1 ==========================
    # 1. 頁首標題區
    elements.append(Paragraph("台灣金蜂 (TGB) 差速馬達控制器", title_style))
    elements.append(Spacer(1, 2))
    elements.append(Paragraph("韌體原始碼白話深度拆解與工程手冊 (TGB-911745 / PIC18F25K80)", subtitle_style))
    elements.append(Spacer(1, 5))

    meta_table_data = [[
        Paragraph("<b>晶片型號：</b>PIC18F25K80 (64MHz ECAN)", meta_style),
        Paragraph("<b>專案圖號：</b>TGB-911745", meta_style),
        Paragraph("<b>韌體版本：</b>V1.0 (2023/02/18)", meta_style),
        Paragraph("<b>適用載具：</b>TGB ATV / UTV 全地形越野車", meta_style)
    ]]
    t_meta = Table(meta_table_data, colWidths=[135, 115, 115, 165])
    t_meta.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#F1F5F9")),
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
    ]))
    elements.append(t_meta)
    elements.append(Spacer(1, 6))

    # 2. 一句話看懂這支程式在做什麼
    elements.append(Paragraph("💡 一、 一句話看懂這支程式在做什麼？", h1_style))
    summary_text = (
        "這支組合語言程式就像是越野車底盤的<b>「四驅與差速器總指揮官」</b>！<br/>"
        "當越野車駕駛按下手把上的驅動按鈕時，微控制器<b>絕不會盲目動作</b>，而是先透過車載 CAN 網路即時監控車速，"
        "<b>只要車子還在行駛（車速 > 0），立刻禁止切換</b>，嚴防高速下齒輪硬接合造成機械崩裂！"
        "唯有確認靜止且安全時，才以 H 橋電路驅動三組差速馬達精準切換 2WD、4WD 與前後軸差速鎖定；"
        "推到位後 <b>0.5 秒內自動將馬達斷電睡眠</b>，杜絕線圈發熱燒燬，並隨即在液晶儀表點亮相應燈號。"
    )
    
    t_box = Table([[Paragraph(summary_text, callout_style)]], colWidths=[530])
    t_box.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#EFF6FF")),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#3B82F6")),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
    ]))
    elements.append(t_box)
    elements.append(Spacer(1, 6))

    # 3. 四大作戰模式
    elements.append(Paragraph("🚗 二、 車輛四大作戰模式與馬達聯動矩陣", h1_style))
    elements.append(Paragraph("程式中以 <code>Mode_Counter</code> (0~3) 狀態機實作四階漸進式驅動切換：", body_style))
    
    mode_table_data = [
        [
            Paragraph("模式編號", th_style),
            Paragraph("驅動模式名稱", th_style),
            Paragraph("馬達 1 (FM1)<br/>後差速鎖定", th_style),
            Paragraph("馬達 2 (FM2)<br/>2WD/4WD 分動", th_style),
            Paragraph("馬達 3 (FM3)<br/>前差速鎖定", th_style),
            Paragraph("CAN 代碼", th_style),
            Paragraph("行駛路況與白話說明", th_style)
        ],
        [
            Paragraph("<b>模式 0</b>", tb_bold_center),
            Paragraph("<b>2WD 模式</b><br/>(標準二驅)", tb_style),
            Paragraph("向左轉<br/>(開鎖釋放)", tb_bold_center),
            Paragraph("向左轉<br/>(脫開前軸)", tb_bold_center),
            Paragraph("向左轉<br/>(前差速開放)", tb_bold_center),
            Paragraph("<code>0x04</code>", tb_bold_center),
            Paragraph("<b>一般鋪裝公路、平地乾地。</b>僅後軸兩輪提供動力，左右輪速可自由差速，轉向靈活輕巧且最省油。", tb_style)
        ],
        [
            Paragraph("<b>模式 1</b>", tb_bold_center),
            Paragraph("<b>2WD + Rear Lock</b><br/>(二驅＋後差鎖)", tb_style),
            Paragraph("向右轉<br/>(後軸鎖死)", tb_bold_center),
            Paragraph("向左轉<br/>(脫開前軸)", tb_bold_center),
            Paragraph("向左轉<br/>(前差速開放)", tb_bold_center),
            Paragraph("<code>0x06</code>", tb_bold_center),
            Paragraph("<b>輕度泥地、碎石路、乾草坡起步。</b>維持二驅但後軸左右輪強制同速硬鎖，單邊後輪懸空時絕不打滑流失動力。", tb_style)
        ],
        [
            Paragraph("<b>模式 2</b>", tb_bold_center),
            Paragraph("<b>4WD + Rear Lock</b><br/>(四驅＋後差鎖)", tb_style),
            Paragraph("向右轉<br/>(後軸鎖死)", tb_bold_center),
            Paragraph("向右轉<br/>(接合前軸)", tb_bold_center),
            Paragraph("向左轉<br/>(前差速開放)", tb_bold_center),
            Paragraph("<code>0x02</code>", tb_bold_center),
            Paragraph("<b>重度越野、爛泥路、陡峭山坡。</b>前軸分動箱咬合輸出動力，四輪同時推進，後輪雙鎖死，越野攀爬力強大。", tb_style)
        ],
        [
            Paragraph("<b>模式 3</b>", tb_bold_center),
            Paragraph("<b>4WD + All Lock</b><br/>(前後全差速鎖)", tb_style),
            Paragraph("向右轉<br/>(後軸鎖死)", tb_bold_center),
            Paragraph("向右轉<br/>(接合前軸)", tb_bold_center),
            Paragraph("向右轉<br/>(前軸鎖死)", tb_bold_center),
            Paragraph("<code>0x22</code>", tb_bold_center),
            Paragraph("<b>極限陷車脫困、深坑、冰雪地。</b>全車四顆輪胎 100% 同步硬轉！只要有任何一顆輪子抓地就能推動車身脫困！", tb_style)
        ]
    ]

    t_mode = Table(mode_table_data, colWidths=[42, 75, 55, 55, 55, 45, 203])
    t_mode.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1E3A8A")),
        ('BOX', (0,0), (-1,-1), 0.8, colors.HexColor("#94A3B8")),
        ('INNERGRID', (0,0), (-1,-1), 0.4, colors.HexColor("#CBD5E1")),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor("#F8FAFC")]),
        ('TOPPADDING', (0,0), (-1,-1), 2.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
    ]))
    elements.append(t_mode)
    elements.append(Spacer(1, 6))

    # 4. 三顆馬達電路與代碼對照
    elements.append(Paragraph("⚙️ 三、 三顆馬達驅動硬體與控制巨集對照", h1_style))
    motor_text = (
        "• <b>馬達 1 (FM1 / 後軸差速鎖定)</b>：微控制器腳位 <code>RA0, RA1, RA2</code> 驅動 Q1~Q3 推動 MOSFET U4~U7。<br/>"
        "• <b>馬達 2 (FM2 / 2WD-4WD分動箱)</b>：微控制器腳位 <code>LATC,3, LATB,1, LATB,2</code> 驅動 Q4~Q6 推動 MOSFET U8~U11。<br/>"
        "• <b>馬達 3 (FM3 / 前軸差速鎖定)</b>：微控制器腳位 <code>RC0, RC1, RC2</code> 驅動 Q7~Q9 推動 MOSFET U12~U15。<br/>"
        "巨集指令：<code>MotorX_Right</code> (順時針推入鎖定)、<code>MotorX_Left</code> (逆時針拉脫釋放)、<code>MotorX_Off</code> (全斷電煞車)。"
    )
    elements.append(Paragraph(motor_text, body_style))

    # 強制換頁，讓第一頁與第二頁達到完美工藝平衡！
    elements.append(PageBreak())

    # ========================== PAGE 2 ==========================
    # 5. 三大保命安全機制
    elements.append(Paragraph("🛡️ 四、 三大車規級保命安全防禦機制（為什麼車子永遠玩不壞？）", h1_style))
    
    p1 = (
        "<b>1. 【車速行駛互鎖 (Speed Interlock)】：</b>"
        "在主迴圈 <code>Main_Check_Key</code> 中，微控制器每次收到按鍵中斷後，第一道門禁即檢驗 <code>Set_Speed_Zero_Flag</code>。"
        "若車速大於零（車子正在滑行或奔馳），<b>按鍵直接丟棄忽略</b>！杜絕越野行駛中誤觸按鍵導致機械齒輪高速咬死暴裂！"
    )
    p2 = (
        "<b>2. 【P 檔自動上鎖防溜車 (Parking Lock Automation)】：</b>"
        "微控制器透過 CAN 匯流排隨時監聽變速箱檔位（<code>Gear_Register</code>）。一旦駕駛排入 P 檔（駐車檔），"
        "系統自動暫存目前模式並<b>強制將後軸差速器上鎖</b>（跳入 Mode 1 或 3），保證越野車停在陡斜山坡時兩後輪鎖死絕不溜滑；"
        "當駕駛重新排入 D/H/L 前進檔時，系統無縫自動復原回原先的行駛設定。"
    )
    p3 = (
        "<b>3. 【馬達 0.5 秒限時斷電 (Motor Sleep Auto Cutoff)】：</b>"
        "差速器撥叉推入齒輪嚙合僅需 200~300ms，機械卡位後若馬達持續堵轉，線圈會在數秒內因過熱燒燬。"
        "程式中 <code>Motor_Sleep_Function</code> 設定極限計時器，於 0.5 秒後硬性調用 <code>Disable_Motor</code> 切斷 H 橋所有供電，"
        "讓機械結構自我保持，達成<b>「零靜態發熱、零浪費電瓶電力」</b>的極限耐久設計。"
    )
    
    for p in [p1, p2, p3]:
        elements.append(Paragraph(p, body_style))
        elements.append(Spacer(1, 2))
    elements.append(Spacer(1, 4))

    # 6. CAN 通訊密碼
    elements.append(Paragraph("📡 五、 車載 CAN 匯流排通訊協議與儀表板聯動", h1_style))
    can_text = (
        "• <b>接收 ID <code>0x069</code> (車速訊號)</b>：自儀表板或輪速感知器以 100Hz 速率截獲當前車速（Byte 0 與 Byte 1），存入暫存器。<br/>"
        "• <b>接收 ID <code>0x100</code> (變速箱檔位)</b>：接收檔位開關代碼（Byte 3），用以判定是否排入 P 檔駐車狀態。<br/>"
        "• <b>發送狀態代碼</b>：切換完成後寫入發送緩衝區 <code>TXB0D1</code>，驅動液晶儀表點亮相應圖標：<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;<b>0x04</b>: 亮起【2WD】&nbsp;&nbsp;|&nbsp;&nbsp;"
        "<b>0x06</b>: 亮起【2WD + 後差鎖】&nbsp;&nbsp;|&nbsp;&nbsp;"
        "<b>0x02</b>: 亮起【4WD + 後差鎖】&nbsp;&nbsp;|&nbsp;&nbsp;"
        "<b>0x22</b>: 亮起【4WD + 前後全差鎖】"
    )
    elements.append(Paragraph(can_text, body_style))
    elements.append(Spacer(1, 4))

    # 7. 四大原始碼模組架構表
    elements.append(Paragraph("🗺️ 六、 原始碼專案架構速查清冊", h1_style))
    arch_data = [
        [Paragraph("檔案模組", th_style), Paragraph("核心程式碼職責與白話定位", th_style)],
        [
            Paragraph("<b><code>Pic18F25K80.asm</code></b><br/>(483行)", tb_bold_center),
            Paragraph("<b>主程式總司令部</b>：主迴圈狀態機調度、車速與檔位安全過濾、按鍵模式累加、馬達睡眠定時控制。", tb_style)
        ],
        [
            Paragraph("<b><code>Initial.inc</code></b><br/>(346行)", tb_bold_center),
            Paragraph("<b>開機配置中心</b>：啟動 64MHz 高速時脈 (16MHz x 4 PLL)、配置 PORTA/B/C 數位 I/O 方向、初始化 CAN 控制器。", tb_style)
        ],
        [
            Paragraph("<b><code>Interrupt.inc</code></b><br/>(139行)", tb_bold_center),
            Paragraph("<b>即時中斷核心</b>：Timer2 250Hz 按鈕去彈跳掃描（50 次連續驗收，防抖濾波）、CAN RXB0/RXB1 封包即時硬體截獲。", tb_style)
        ],
        [
            Paragraph("<b><code>Use_Register.inc</code></b><br/>(206行)", tb_bold_center),
            Paragraph("<b>暫存器與巨集庫</b>：變數地址分配、各模式旗標定義、馬達 1~3 正轉/反轉/停轉之組合語言巨集 (Macros)。", tb_style)
        ]
    ]
    t_arch = Table(arch_data, colWidths=[110, 420])
    t_arch.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1E3A8A")),
        ('BOX', (0,0), (-1,-1), 0.8, colors.HexColor("#94A3B8")),
        ('INNERGRID', (0,0), (-1,-1), 0.4, colors.HexColor("#CBD5E1")),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor("#F8FAFC")]),
        ('TOPPADDING', (0,0), (-1,-1), 2),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2),
    ]))
    elements.append(t_arch)
    elements.append(Spacer(1, 4))

    # 8. 產線燒錄與故障排查 SOP
    elements.append(Paragraph("🔧 七、 產線燒錄介面與售後維修排查 SOP", h1_style))
    sop_text = (
        "• <b>ICSP 韌體燒錄介面 (J1)</b>：Pin 1: <code>MCLR</code> (復位/高壓)、Pin 2: <code>+5V</code>、Pin 3: <code>GND</code>、Pin 4: <code>PGD</code>、Pin 5: <code>PGC</code>。<br/>"
        "• <b>按鍵無反應故障排查</b>：(1) 檢查車速是否大於 0（CAN 訊號異常鎖死按鍵）；(2) 檢查按鍵腳位 <code>RB4/RB5</code> 按下時是否拉低接地。<br/>"
        "• <b>燈號變更但無機械動作</b>：(1) 檢查車載電瓶 12V 供電；(2) 測量 H 橋 MOSFET (U4~U15) 及前級電晶體 Q1~Q9 是否導通；(3) 檢查馬達機械撥叉是否卡死。"
    )
    elements.append(Paragraph(sop_text, body_style))

    doc.build(elements)

if __name__ == "__main__":
    out_dir = os.path.dirname(__file__)
    md_path = os.path.join(out_dir, "TGB-911745差速馬達控制器_韌體白話解析說明書_V1.0.md")
    pdf_path = os.path.join(out_dir, "TGB-911745差速馬達控制器_韌體白話解析說明書_V1.0.pdf")
    
    print("Generating Markdown Manual...")
    generate_markdown(md_path)
    
    print("Generating PDF Manual...")
    generate_pdf(pdf_path)
    
    print("BALANCED 2-PAGE CODE MANUAL SUCCESSFULLY GENERATED!")
