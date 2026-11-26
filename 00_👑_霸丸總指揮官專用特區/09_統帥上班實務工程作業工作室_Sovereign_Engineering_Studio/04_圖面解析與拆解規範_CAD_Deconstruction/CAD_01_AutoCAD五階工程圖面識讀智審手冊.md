# PHANToM GRID :: AutoCAD 五階工程圖面識讀、解構與智審稽核手冊
> **手冊編號**：`PG-CAD-MAN-001`  
> **遵循憲章**：小腦 01 (`AGENTS1.md`) Rule 98 / Rule 100 / Rule 102  
> **編撰主管**：最高統帥 Jack Hu (物理本質總導師 ✕ Solo Architect)  
> **審查發行**：全軍掌舵者兼指揮官秘書長小米 (海關雙簽)

---

## 📐 一、 五階工程識圖心法與審查維度 (The Five-Stage Deconstruction)

AutoCAD 汽車線束與控制器工程圖面絕非一般的線條塗鴉，而是包含了電氣拓撲、空間幾何、材料清冊與裝配工藝的世界級工程合約！審圖必須按部就班，遵循五階智審法：

```text
  [第 1 階：圖框標題欄與工程變更欄 (Title Block & Rev Block)]
                        │
                        ▼
  [第 2 階：圖層拆解與非列印隔離 (Layer Separation & Non-Print Audit)]
                        │
                        ▼
  [第 3 階：模型空間 vs 圖紙配置空間核對 (Model vs Layout Viewports)]
                        │
                        ▼
  [第 4 階：技術要求、表面處理與 GD&T 公差 (General Notes & Tolerancing)]
                        │
                        ▼
  [第 5 階：尺寸鏈閉環、球標索引與 BOM 表 100% 雙向對位 (BOM & Cross-Check)]
```

---

## 🔍 二、 各階實務識讀與防呆稽核標準

### 第 1 階：圖框標題欄與工程變更欄 (Title Block Audit)
- **圖號料號唯一性**：核對圖號是否為官方標準格式（例如：`TGB-911745-DWG` / `911976-WH-REV-C`），嚴禁出現自造或臨時編號。
- **投影視角確認**：確認第三角投影 (Third Angle Projection) 或第一角投影標誌，汽車配線圖絕不允許視角混淆。
- **工程變更 (ECN) 追溯**：確認當前圖面版本（Rev）與變更歷史欄每一筆 ECN 編號、修改日期、變更內容（如：*變更 Pin 4 線徑由 0.5 改為 0.85*）及核准人簽名。

### 第 2 階：圖層拆解與非列印隔離 (Layer Deconstruction)
- **標準圖層清單規範**：
  - `0_BORDER`：圖框、標題欄與公司 LOGO。
  - `E_WIRE_MAIN`：線束主幹中心線、輪廓線（線寬 $0.50\,\text{mm}$）。
  - `E_WIRE_BRANCH`：各分支出線與雙絞線（線寬 $0.35\,\text{mm}$）。
  - `E_CONN_BLOCK`：連接器標準零件圖塊（BLOCK 封裝，帶屬性標籤）。
  - `DIM_HARNESS`：長度尺寸標註線與箭頭（顏色 Green，尺寸文字高度 3.5mm）。
  - `TEXT_NOTES`：技術要求備註文字（顏色 Cyan，ISOCP 字型）。
  - `Defpoints`：非列印輔助圖層，**僅能放置定位輔助點，嚴禁將任何零件實體或尺寸誤繪於此！**
- **防呆禁忌**：嚴禁所有物件全部放在 `Layer 0` 或線寬設為 `Default`！

### 第 3 階：模型空間 vs 圖紙配置空間核對 (Model vs Layout Viewports)
- **1:1 真實世界幾何 (Model Space Invariant)**：
  - 模型空間（Model Space）中繪製的導線實體長度必須為 $1:1$ 實際毫米數（例如 $1250\,\text{mm}$ 線束繪製線長必須剛好為 1250 單位），嚴禁在模型空間粗暴放大縮小幾何圖形！
- **圖紙配置視口 (Layout Viewports)**：
  - 圖紙配置空間（Layout Space）建立 A1/A2/A3 標準圖框，視口比例鎖定（如 1:2 或 1:5），設定 `PSLTSCALE = 1` 確保虛線與中心線比例一致。

### 第 4 階：技術要求與車規規範 (Technical Notes & Standards)
- **技術說明欄必備要素**：
  1. 適用標準：`IPC/WHMA-A-620 Class 3` / `SAE J1128`。
  2. 耐溫等級：工作溫度範圍 $-40^\circ\text{C} \sim +105^\circ\text{C}$ (發動機艙區域 $+125^\circ\text{C}$)。
  3. 未注公差：自由長度未注公差依據等級表（$\pm 5\,\text{mm}$ / $\pm 10\,\text{mm}$）。
  4. 防護要求：波紋管開口向下，端子鍍錫層厚度 $\ge 1.0\,\mu\text{m}$。

### 第 5 階：尺寸鏈閉環、球標與 BOM 表核對 (BOM Cross-Alignment)
- **球標 (Item Balloon) 一致性**：圖面上每一個零件符號引出的圓形球標（①、②、③...），必須在右側或上方 BOM 表中找到完全對應的項次。
- **三向互鎖核對**：
  $$\text{圖面接頭標記 (Conn A)} \iff \text{接線表 Pin 配線} \iff \text{BOM 表連接器與端子料號數量}$$
- 數量閉環：BOM 表中端子數量必須精確等於各連接器總 Pin 數加上接地端子數，**一個都不能多，一個都不能少！**
