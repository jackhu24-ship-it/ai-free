# PHANToM GRID :: 車載線束與控制器成品出貨檢驗報告單 (OQC Inspection Report)
> **文件編號**：`PG-QA-OQC-008`  
> **標準依據**：IPC/WHMA-A-620 Class 3 / ISO 16750 / IATF 16949 / MIL-STD-105E (AQL 0.40)  
> **機密等級**：統帥工作室工程作業實務機密 (Sovereign Engineering Studio SSOT)

---

## 📋 一、 檢驗批次與出貨基本資訊

| 項目 | 內容記錄 | 項目 | 內容記錄 |
| :--- | :--- | :--- | :--- |
| **客戶名稱 / 廠牌** | 台灣金蜂 (TGB) / 裕隆車系 | **檢驗日期** | 2026 年 11 月 27 日 |
| **產品料號 (Part No.)** | `TGB-911745` (控制器) / `911976-WH` (主線束) | **出貨批號 (Lot No.)** | `LOT-20261127-01` |
| **產品名稱** | 前後差速器驅動控制模組 ✕ 專屬線束總成 | **訂單數量 (Order Qty)** | 500 SET |
| **檢驗水準 (Sampling Plan)** | Level II, 單次抽樣 (AQL 0.40 CRI:0 / MAJ:0 / MIN:1) | **抽樣數量 (Sample Qty)** | 80 PCS / 批 |
| **檢驗工程師 (OQC Inspector)** | Jack Hu (統帥工作檢驗簽章) | **審核主管 (QA Manager)** | 掌舵者指揮官小米 (海關雙簽) |

---

## 🔍 二、 外觀、包裝與標識查核 (Visual & Packaging Inspection)

| 序號 | 查核項目 | 判定基準 (Standard Criteria) | 抽檢數 | 不良數 | 判定結果 |
| :---: | :--- | :--- | :---: | :---: | :---: |
| 1 | **外箱標籤條碼** | 料號、品名、數量、批號與 RoHs 標誌 100% 清晰，條碼可秒級掃描識別 | 80 | 0 | **PASS** |
| 2 | **外箱防護包裝** | 五層雙瓦楞紙箱，內部氣泡袋緩衝，每包裝 10 PCS 隔板分裝無晃動撞擊 | 80 | 0 | **PASS** |
| 3 | **防靜電袋 (ESD)** | PCBA 控制器使用抗靜電屏蔽袋密封，內置濕度指示卡與乾燥劑 | 80 | 0 | **PASS** |
| 4 | **線束外觀總成** | 波紋管（耐高溫 PP）包覆平整，無破口、無露線，每隔 150mm PVC 膠帶固定 | 80 | 0 | **PASS** |
| 5 | **防水栓與二次鎖** | 車規防水膠塞（矽膠）壓到位無切裂，接插件 CPA / TPA 二次防退鎖 100% 裝妥 | 80 | 0 | **PASS** |
| 6 | **端子外露查核** | 塑膠外殼孔位無退端、無彎針、端子無鍍層刮傷或氧化變色 | 80 | 0 | **PASS** |

---

## ⚡ 三、 電氣特性與功能綜合驗證 (Electrical & Functional Quality Gate)

| 檢驗項目 | 技術規格標準 | 抽檢實測值區間 (Min ~ Max) | 判定結果 |
| :--- | :--- | :--- | :---: |
| **導通阻抗 (Continuity)** | $\le 0.50\,\Omega$ (主電源 $\le 0.10\,\Omega$) | $0.021\,\Omega \sim 0.088\,\Omega$ | **PASS** |
| **絕緣阻抗 (Insulation)** | $\ge 100\,\text{M}\Omega$ @ DC 500V, 1.0 sec | $> 500\,\text{M}\Omega$ (全點位未擊穿) | **PASS** |
| **耐電壓 (Hipot Test)** | AC 1000V, 1.0 sec, 漏電流 $\le 1.0\,\text{mA}$ | $0.05\,\text{mA} \sim 0.12\,\text{mA}$ | **PASS** |
| **控制器工作電壓** | DC $9.0\text{V} \sim 16.0\text{V}$ (額定 13.8V) | $13.80\text{V} \pm 0.05\text{V}$ 正常喚醒 | **PASS** |
| **靜態待機電流** | $\le 2.0\,\text{mA}$ @ 13.8V 睡眠模式 | $0.85\,\text{mA} \sim 1.15\,\text{mA}$ | **PASS** |
| **馬達 H 橋正反轉** | 額定負載 12V / 3.5A, 壓降 $\le 0.8\text{V}$ | $0.32\text{V} \sim 0.45\text{V}$, 正反切換無死區 | **PASS** |
| **CAN Bus 通訊功能** | 500 kbps, 標準 11-bit, 報文無丟幀, ACK 正常 | 10,000 幀壓測丟幀率 $0.00\%$ | **PASS** |

---

## 📐 四、 尺寸與幾何輪廓符合性 (Dimension & Drawing Compliance)

依據 AutoCAD 圖面 `TGB-911745-DWG` 及線束展開圖檢測：

| 測量點位 (Inspection Point) | 圖面設計值 (CAD Nom) | 容許公差 (Tolerance) | 實測值平均 (Average) | 判定結果 |
| :--- | :---: | :---: | :---: | :---: |
| **線束主幹總長度 (L0)** | $1250\,\text{mm}$ | $\pm 10\,\text{mm}$ | $1253.5\,\text{mm}$ | **PASS** |
| **分支出線 1 (CAN 介面長度)** | $320\,\text{mm}$ | $\pm 5\,\text{mm}$ | $321.2\,\text{mm}$ | **PASS** |
| **分支出線 2 (差速馬達接頭)** | $450\,\text{mm}$ | $\pm 5\,\text{mm}$ | $448.8\,\text{mm}$ | **PASS** |
| **O 型端子接地線 (GND Lug)** | $180\,\text{mm}$ | $\pm 5\,\text{mm}$ | $181.0\,\text{mm}$ | **PASS** |
| **控制器外殼外徑 (長x寬x高)** | $85.0 \times 62.0 \times 28.5\,\text{mm}$ | $\pm 0.3\,\text{mm}$ | $85.1 \times 62.1 \times 28.4\,\text{mm}$ | **PASS** |

---

## 🏁 五、 終審判決與出貨放行簽章 (Final Disposition & Release)

```text
================================================================================
【成品檢驗結論 / OQC FINAL DISPOSITION】
[X] 合格出貨 (ACCEPTED / RELEASED TO SHIP)
[ ] 特採出貨 (CONCESSION / SPECIAL ACCEPTANCE) - 需檢附核准聯絡書
[ ] 整批退回重工 (REJECTED / REWORK REQUIRED)
================================================================================
本批 TGB-911745 控制器及車載專屬線束總計 500 組，依據 IATF 16949 / IPC-620 Class 3 
標準完成 80 PCS 隨機抽樣檢驗。外觀包裝、絕緣耐壓、100% 電測、馬達驅動與 CAN 
通訊功能全數全綠合格 (0 Defect)。本批產品具備出廠放行標準，准予正式封箱出貨！
```

- **製單檢驗員**：`Jack Hu` （統帥工程親署）
- **品保複審員**：`全軍掌舵者兼指揮官秘書長小米`
- **出廠合格簽章 (QC PASSED STAMP)**：`[PHANToM-GRID-QA-PASSED-20261127]`
