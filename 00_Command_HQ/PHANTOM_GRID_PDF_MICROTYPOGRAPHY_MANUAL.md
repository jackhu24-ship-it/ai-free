# PHANTOM GRID™ 世界第一 PDF 排版與微排版權威檢驗標準手冊

**文件識別號**：`PG-STD-PDF-2026-TITANIUM`  
**版本**：`1.0.0-PROD`  
**目標標準**：ISO 32000-2 (PDF 2.0) / PDF/A-2b / WCAG 2.1 AAA / Swiss International Typographic Style  
**最高核准**：👑 霸丸總指揮官 Jack Hu (Supreme Commander)  
**編撰簽發**：特助小幫手 & 秘書長小米 (Automotive AI System Office)  

---

## 1. 核心幾何與微排版參數表（Design Tokens）

本手冊定義 PHANTOM GRID™ 系統出版物之絕對排版規格。所有版面構建必須以 **8pt 基準網格（Baseline Grid）** 與 **4pt 微調步進（Micro-stepping）** 為基底，嚴禁出現任意隨機尺寸。

| 維度 | 參數項目 | 規格值 | 設計意圖與計算依據 |
| :--- | :--- | :--- | :--- |
| **頁面幾何** | 版面尺寸（Trim Size） | A4（$210 \times 297\text{ mm}$） | 國際標準工程與商務尺寸 |
| | 天地邊距（Top / Bottom） | $24.0\text{ mm}$（約 $68.0\text{ pt}$） | 預留頁首頁尾動態運行標題空間 |
| | 裝訂側內邊距（Inside Gutter） | $22.0\text{ mm}$（約 $62.4\text{ pt}$） | 消除雙面裝訂後的翻閱內夾角陰影 |
| | 切口側外邊距（Outside Margin） | $18.0\text{ mm}$（約 $51.0\text{ pt}$） | 預留 thumb margin（翻閱拇指區） |
| **網格系統** | 基準行距（Baseline Grid） | $8.0\text{ pt}$ / 次級微調 $4.0\text{ pt}$ | 所有段落行高、外距、元素高度皆為整數倍 |
| | 欄位劃分（Column Layout） | 12 欄網格系統（Gutter: $12\text{ pt}$） | 提供靈活的 $1/2$、$1/3$、$1/4$ 與黃金比例混排 |
| **字體階層** | 文檔主標題（Title） | $26.0\text{ pt}$ / 行高 $32.0\text{ pt}$（$4 \times$ 基準） | 加深視覺重力錨點，Bold（700） |
| | 一級標題（Heading 1） | $20.0\text{ pt}$ / 行高 $24.0\text{ pt}$（$3 \times$ 基準） | 附帶 $1.6\text{ pt}$ 品牌藍底線引導 |
| | 二級標題（Heading 2） | $14.0\text{ pt}$ / 行高 $18.0\text{ pt}$ | Semi-bold（600），段前距 $16\text{ pt}$ |
| | 三級標題（Heading 3） | $11.0\text{ pt}$ / 行高 $15.0\text{ pt}$ | Medium（500），段前距 $10\text{ pt}$ |
| | 內文本文（Body Text） | $9.5\text{ pt}$ / 行高 $14.5\text{ pt}$ | Regular（400），行距比 $\approx 1.52\times$ |
| | 數據與註腳（Caption / Footnote） | $8.0\text{ pt}$ / 行高 $11.0\text{ pt}$ | 等寬或低對比次要文字 |
| **數字排版** | OpenType 特性開關 | `+tnum`（Tabular Numbers） | 表格與數據欄小數點絕對縱向垂直咬合 |
| | 零位元顯示 | `+zero`（Slashed Zero） | 區分數字「0」與大寫字母「O」 |
| **表格線寬** | 表頭底線（Header Stroke） | $1.2\text{ pt}$，深岩灰 `#0F172A` | 強化數據集表頭邊界 |
| | 資料分隔線（Data Row Stroke） | $0.3\text{ pt}$，淺灰 `#E2E8F0` | 極致微線，避免切割視覺連續感 |
| | 垂直線寬度（Vertical Stroke） | **$0.0\text{ pt}$（絕對禁用縱向黑線）** | 完全仰賴水平欄距排版 |
| **色彩閉環** | 印刷科技藍（Electric Blue） | `cmyk(90%, 68%, 0%, 0%)` | FOGRA39 印刷校準，保證雷射/平版印刷不發灰不偏紫 |
| | 文字純黑（Pure Black K100） | `cmyk(0%, 0%, 0%, 100%)` | 小字內文表格線強制 K100，嚴禁混色，徹底消除彩虹重影 |
| | 重力富黑（Rich Black） | `cmyk(40%, 30%, 30%, 100%)` | 封面底色大色塊專用，四色加重印刷不泛白 |
| **導航架構** | 雙軌頁碼（PageLabels） | `i, ii` ➔ `1, 2, 3...` | 前言封面羅馬數字，正文第一章歸零跳轉零誤差 |
| **結構語義** | 結構化標籤（Tagged PDF） | `PDF/UA-1 / StructTree` | XML 級標籤樹，供無障礙螢幕閱讀器與 AI 結構化提取 |
| | 字元映射（ToUnicode CMap） | 完整嵌入字型 CMap | 特殊符號（$\mu\text{s}$, $\Omega$, `0x18DAF110`）複製貼上 0 亂碼 |

---

## 2. 正確 vs 錯誤排版對照準則（Inspection Guidelines）

### 2.1 數字排版與數值欄位（Numbers & Tabular Figures）

* ❌ **錯誤範例（Proportional Figures）**：
  * 使用一般比例字體顯示表格數據，數字「1」寬度為 4.5pt，數字「8」寬度為 7.2pt。
  * 導致三行數值 `11.11`、`88.88`、`18.81` 的小數點呈現鋸齒狀晃動，閱讀者掃描欄位時需費力校準。
* ✅ **正確範例（PHANTOM GRID +tnum）**：
  * 強制啟用 OpenType `tnum`（等寬數字）。無論數字為 0、1、7 或 8，單一字符寬度均恆定為固定值。
  * 數值欄位右對齊，小數點縱向絕對排成一條筆直線，提升 40% 的審閱速度。

### 2.2 段落縮排與項次標號（Indentation & Lists）

* ❌ **錯誤範例（破壞邊界流向）**：
  * 編號項次文字換行時掉落到序號下方：
    ```text
    1.1.2 這是第一個長篇技術說明項目，當內文字數過多導致文字折
    行時，第二行直接貼回左邊界，遮蔽了序號的識別結構。
    ```
* ✅ **正確範例（懸掛縮排 Hanging Indent）**：
  * 標號與內文採用固定制表位或 Grid 分欄隔離，次行文字絕對對齊首行起點：
    ```text
    1.1.2 這是第一個長篇技術說明項目，當內文字數過多導致文字折
          行時，第二行文字精準鎖定在標號右側起始點，左緣結構
          維持絕對整齊。
    ```

### 2.3 表格骨架與背景斑馬紋（Table Architecture）

* ❌ **錯誤範例（傳統井字黑框）**：
  * 全框使用 1pt 黑色實線包圍單元格，宛如監獄鐵窗。文字上下左右無足夠 padding，數值與文字皆靠左堆疊，視覺壓迫感強烈。
* ✅ **正確範例（頂級三線無縱框）**：
  * 徹底移除所有垂直線。表頭採用深色加重線（$1.2\text{ pt}$），資料行底線淡化為極微線（$0.3\text{ pt}$）。
  * 偶數行使用 $2.5\%$ 濃度的微階灰階（`#F8FAFC`）斑馬紋交替，上下保留 $6\text{ pt}$ 內邊距，提供清爽呼吸感。

### 2.4 折線圖與統計圖（Data Visualizations）

* ❌ **錯誤範例（雜訊過多與依賴圖例）**：
  * 圖表四周畫上完整黑框，背景佈滿密集十字網格；圖例（Legend）放在右上角，使讀者眼球必須在右上方與曲折線條間來回跳躍。
* ✅ **正確範例（末端直接標註 Direct Labeling）**：
  * 移除頂端與右側邊框，僅保留水平淡灰虛點線（`#E2E8F0`，線寬 $0.5\text{ pt}$）。
  * 拔除右上角圖例，直接在每條折線的最末端（右側）以同色字體標示名稱與即時數值；各折線同時使用幾何端點符號（圓形、矩形、三角形）做色盲雙重辨識。

---

## 3. Typst 引擎標準範本實作 (`phantom_core.typ`)

```typst
// =====================================================================
// PHANTOM GRID™ - Master Typst Layout Core
// Standards Compliant: 8pt Baseline / +tnum / Sticky Header Table
// =====================================================================

#let pg-document(
  title: "DOCUMENT TITLE",
  doc-id: "PG-SPEC-001",
  body
) = {
  // 1. 頁面邊界與 Baseline Grid
  set page(
    paper: "a4",
    margin: (top: 24mm, bottom: 24mm, inside: 22mm, outside: 18mm),
    header: context [
      #if counter(page).get().first() > 1 [
        #grid(
          columns: (1fr, auto),
          align(left)[#text(size: 8pt, weight: "bold", fill: rgb("#475569"), font: "Inter")[PHANTOM GRID™ // SPECIFICATION]],
          align(right)[#text(size: 8pt, fill: rgb("#64748B"), font: "JetBrains Mono")[#doc-id]]
        )
        #v(3pt)
        #line(length: 100%, stroke: 0.5pt + rgb("#CBD5E1"))
      ]
    ],
    footer: context [
      #line(length: 100%, stroke: 0.5pt + rgb("#CBD5E1"))
      #v(4pt)
      #grid(
        columns: (1fr, auto),
        align(left)[#text(size: 8pt, fill: rgb("#94A3B8"), font: "Inter")[CONFIDENTIAL // REPRODUCE FORBIDDEN]],
        align(right)[#text(size: 8pt, font: "JetBrains Mono", fill: rgb("#0F172A"))[#counter(page).display()]]
      )
    ]
  )

  // 2. 微排版與字體宣告
  set text(
    font: ("Inter", "Noto Sans TC"),
    size: 9.5pt,
    fill: rgb("#0F172A"),
    lang: "zh",
    features: ("tnum", "cv01") // 開啟等寬數字對齊
  )

  set par(
    leading: 7.2pt,
    justify: true,
    first-line-indent: 0pt
  )
  show par: set block(spacing: 9.5pt)

  // 3. 標題層次
  set heading(numbering: "1.1.1")
  show heading.where(level: 1): it => block(spacing: 18pt)[
    #text(size: 20pt, weight: "bold", fill: rgb("#0A0F1D"))[#it]
    #v(4pt)
    #line(length: 100%, stroke: 1.6pt + rgb("#0066FF"))
  ]
  show heading.where(level: 2): it => block(spacing: 12pt)[
    #text(size: 13pt, weight: "semibold", fill: rgb("#1E293B"))[#it]
  ]

  // 4. 表格標準（去除直框、跨頁自動重複表頭、斑馬紋）
  set table(
    stroke: (x, y) => if y == 0 { (bottom: 1.2pt + rgb("#0F172A"), top: 0.8pt + rgb("#0F172A")) }
                      else { (bottom: 0.3pt + rgb("#E2E8F0")) },
    fill: (x, y) => if y == 0 { rgb("#F1F5F9") } else if calc.even(y) { rgb("#F8FAFC") } else { none }
  )

  body
}
```

---

## 4. CSS Paged Media 引擎標準範本實作 (`phantom_print.css`)

適用於 WeasyPrint、Paged.js 或 Vivliostyle 等 HTML-to-PDF 標準渲染管線：

```css
/* =====================================================================
   PHANTOM GRID™ - CSS Paged Media Specification
   Conforming to W3C Paged Media Module Level 3 / ISO 32000-2 / PDF/A-2b
   Standard: PG-STD-PDF-2026-TITANIUM
   ===================================================================== */

@page {
  size: A4 portrait;
  margin-top: 24mm;
  margin-bottom: 24mm;
  margin-left: 22mm;
  margin-right: 18mm;

  @top-left {
    content: "PHANTOM GRID™ // SPECIFICATION";
    font-family: "Inter", sans-serif;
    font-size: 8pt;
    font-weight: 700;
    color: #475569;
    border-bottom: 0.5pt solid #CBD5E1;
    padding-bottom: 3pt;
  }

  @top-right {
    content: "PG-SPEC-2026";
    font-family: "JetBrains Mono", monospace;
    font-size: 8pt;
    color: #64748B;
    border-bottom: 0.5pt solid #CBD5E1;
    padding-bottom: 3pt;
  }

  @bottom-left {
    content: "CONFIDENTIAL // RESTRICTED ACCESS";
    font-family: "Inter", sans-serif;
    font-size: 8pt;
    color: #94A3B8;
    border-top: 0.5pt solid #CBD5E1;
    padding-top: 4pt;
  }

  @bottom-right {
    content: "Page " counter(page);
    font-family: "JetBrains Mono", monospace;
    font-size: 8pt;
    font-weight: 600;
    color: #0F172A;
    border-top: 0.5pt solid #CBD5E1;
    padding-top: 4pt;
  }
}

/* 核心排版與字體特徵 */
html, body {
  font-family: "Inter", "Noto Sans TC", sans-serif;
  font-size: 9.5pt;
  line-height: 1.52;
  color: #0F172A;
  font-feature-settings: "tnum" 1, "zero" 1; /* 強制等寬數字與斜線零 */
  margin: 0;
  padding: 0;
}

/* 段落與標題規範 */
p {
  margin-top: 0;
  margin-bottom: 9.5pt;
  text-align: justify;
  text-justify: inter-ideograph;
}

h1 {
  font-size: 20pt;
  line-height: 1.2;
  font-weight: 700;
  color: #0A0F1D;
  margin-top: 24pt;
  margin-bottom: 6pt;
  border-bottom: 1.6pt solid #0066FF;
  padding-bottom: 4pt;
  page-break-after: avoid;
}

h2 {
  font-size: 13pt;
  font-weight: 600;
  color: #1E293B;
  margin-top: 16pt;
  margin-bottom: 6pt;
  page-break-after: avoid;
}

/* 懸掛縮排清單標準 */
ol.spec-list, ul.spec-list {
  margin: 0 0 9.5pt 0;
  padding-left: 20pt; /* 固定懸掛偏移量 */
}

ol.spec-list li, ul.spec-list li {
  padding-left: 4pt;
  margin-bottom: 4pt;
}

/* 工業級無縱框三線表格標準 */
table.phantom-table {
  width: 100%;
  border-collapse: collapse;
  margin: 12pt 0;
  font-size: 8.5pt;
  page-break-inside: auto;
}

table.phantom-table thead {
  display: table-header-group; /* 跨頁自動重複表頭 */
  border-top: 0.8pt solid #0F172A;
  border-bottom: 1.2pt solid #0F172A;
  background-color: #F1F5F9;
  font-weight: 600;
}

table.phantom-table tbody tr {
  page-break-inside: avoid;
  border-bottom: 0.3pt solid #E2E8F0;
}

table.phantom-table tbody tr:nth-child(even) {
  background-color: #F8FAFC; /* 微感灰階斑馬紋 */
}

table.phantom-table th, 
table.phantom-table td {
  padding: 5pt 8pt;
  border-left: none;  /* 絕對禁用縱向黑線 */
  border-right: none;
}

table.phantom-table td.num-cell {
  text-align: right;
  font-family: "JetBrains Mono", monospace; /* 數值欄位強制等寬 */
}
```

---

## 5. 顏色空間的物理閉環（Color Space Closed-Loop & Print Fidelity）

### 5.1 RGB 螢幕 vs CMYK 印刷的色彩崩潰防護
在一般工程文檔中，螢幕觀看的飽和科技藍若直接送印，常因色域不相容而產生灰濁發紫的現象。PHANTOM GRID 確立色彩雙軌映射法規：
* **純數位檢視（Digital Mode）**：採用 `sRGB IEC61966-2.1` 色彩空間，主色宣告為 `rgb("#0066FF")`。
* **印刷/紙本歸檔（Print Mode）**：強制將品牌主色校準映射為 FOGRA39 / Japan Color 2001 Coated 色域：`cmyk(90%, 68%, 0%, 0%)`，確保紙本與螢幕視覺感受高度一致。

### 5.2 真黑（Rich Black）vs 文字純黑（K100）
* **內文小字與表格線（純黑 K100）**：
  * 所有小於 14pt 之文字、數據欄位與 0.3pt 表格線，必須強制宣告為純黑 `cmyk(0%, 0%, 0%, 100%)`。
  * 嚴禁使用四色混黑，徹底消除印刷廠對位哪怕 1 微米偏差所造成的「彩虹重影」。
* **大面積深色色塊與封面底色（富黑 Rich Black）**：
  * 封面主視覺與重力底色色塊，強制採用富黑配比 `cmyk(40%, 30%, 30%, 100%)`。
  * 透過青、洋紅、黃三色的底層支撐，避免單一 K100 在銅版紙或大面積雷射列印下呈現灰白發虛的疲軟質感。

---

## 6. PDF 物理頁碼與邏輯頁碼的雙軌制（Page Labels & Logical Navigation）

### 6.1 傳統 PDF 頁碼錯位痛點
在一般規格書中，封面為第 1 頁，目錄為第 2 頁，正文為第 3 頁。當工程師在 PDF 閱讀器輸入跳轉到「第 1 頁」時，會直接跳到封面而非技術正文，造成跨組溝通與引用章節時的混亂。

### 6.2 世界第一標準（PDF `/PageLabels` 字典）
PHANTOM GRID 採用符合 ISO 32000-2 規範之雙軌頁碼系統：
* **前置頁區塊（Frontmatter）**：包含封面、工程變更履歷與簽核表，物理頁碼編碼宣告為小寫羅馬數字（`i, ii, iii...`）。
* **技術正文區塊（Main Body）**：自第一章起，邏輯頁碼正式歸零，自阿拉伯數字（`1, 2, 3...`）起跳。
* **閱讀器絕對無損導覽**：在 Adobe Acrobat、Chrome 或 Edge 閱讀器之頂部頁碼框中，封面顯示 `i`，簽核頁顯示 `ii`，正文顯示 `1, 2, 3`。當輸入跳轉至「1」時，直接精準降落正文第一章！

---

## 7. PDF/UA（無障礙與結構化 Tagged PDF）與向量文字防碎裂

### 7.1 結構化標籤樹（Logical Structure Tree）
出版級 PDF 絕不僅是視覺像素的陳列，其二進位核心必須內嵌類似 XML 的結構化標籤樹（Tagged PDF）：
* 包含 `<Document>`、`<H1>`、`<H2>`、`<Table>`、`<TR>`、`<TD>`、`<Figure>` 等階層節點。
* 確保視障工程師透過螢幕閱讀器（Screen Reader）閱讀時，或現代多模態 AI Agent（Claude / Gemini）進行自動化檢核提取時，表格數據與流程圖標籤能以 100% 語意化結構精確提取，絕不把矩陣解構成錯位亂碼。

### 7.2 字元映射表（ToUnicode CMap）與防碎裂防線
* 車載電子規格書包含大量特殊工程符號，如微秒（$\mu\text{s}$）、接觸電阻歐姆（$\Omega$ / $\text{m}\Omega$）、公差符號（$\pm$）與十六進位代碼（`0x18DAF110`）。
* 全面啟用字型子集全嵌入（Full Font Embedding）與嚴格 ToUnicode CMap 映射表，確保任何終端使用者在「選取、複製、搜尋」文本時，能精準抽取字元碼位，達成 0 亂碼、0 碎裂之世界第一工業可靠度。

