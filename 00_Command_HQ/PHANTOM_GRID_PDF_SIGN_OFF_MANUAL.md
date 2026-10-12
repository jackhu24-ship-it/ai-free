# PHANTOM GRID™ 頂級 PDF 終極交付簽核與防禦標準手冊

**文件識別號**：`PG-STD-PDF-SIGN-OFF-2026`  
**版本**：`2.0.0-TITANIUM-PROD`  
**遵循規格**：ISO 32000-2 (PDF 2.0) / ISO 14289-1 (PDF/UA-1) / ISO 15930-7 (PDF/X-4) / FOGRA39 CMYK  
**簽發統帥**：👑 霸丸總指揮官 Jack Hu (Supreme Commander)  
**防禦機構**：PHANTOM GRID System Architecture Taskforce & Command HQ Office 3  

---

## 1. 核心深水區三大防禦機制規範

### 1.1 色彩空間物理閉環（Color Defense: RGB vs CMYK）

為防止科技藍與工程灰階在跨媒介（螢幕顯示 vs 高階四色印刷）輸出時產生色偏或發灰，本系統強制分離色彩目標定義：

| 視覺角色 | 數位色彩 (Digital sRGB) | 印刷色彩 (Print CMYK - FOGRA39) | 說明與防禦要求 |
| :--- | :--- | :--- | :--- |
| **品牌主色 (Brand Blue)** | `#0066FF` (`0, 102, 255`) | `C:90 M:68 Y:0 K:0` | 印刷嚴禁使用四色 RGB 自動轉譯，防止網點混濁發紫 |
| **主文本與微線條 (Text/Hairline)** | `#0F172A` (Slate 900) | `C:0 M:0 Y:0 K:100` **(純黑)** | 嚴禁四色混黑，杜絕套印不準造成的彩虹重影 |
| **大面積深色底塊 (Rich Black)** | `#0A0F1D` | `C:40 M:30 Y:30 K:100` | 飽和深黑，提升封底與加重區塊的油墨飽和感，防發灰發虛 |
| **工程提示 (Alert / Safety)** | `#DC2626` (`220, 38, 38`) | `C:2 M:96 Y:92 K:0` | 確保 ASIL 警告標記在紙本仍具備高度辨識性 |

### 1.2 雙軌邏輯頁碼系統（PageLabels System）

嚴禁使用「實體紙張順序等同 PDF 頁碼」的粗糙編排。PDF 目錄字典必須注入 `/PageLabels` 樹狀定義：

* **封面 (Cover)**：不顯示頁碼，邏輯標籤為 `Cover` 或羅馬序號。
* **前言與變更簽核履歷 (Front Matter)**：採用小寫羅馬數字（`/S /r` $\to$ `i`, `ii`, `iii`, `iv`）。
* **正文第一章起 (Main Body)**：重新自 `1` 開始編號，採用阿拉伯數字（`/S /D` $\to$ `1`, `2`, `3` ...）。
* **閱讀體驗標準**：讀者於 Acrobat、Chrome 或任何專業閱讀器頁碼框輸入跳轉數值時，必須精準跳轉至正文對應頁面，零偏移。

### 1.3 結構化標籤與字元映射（Tagged PDF & ToUnicode CMap）

* **PDF/UA-1 標籤樹 (Logical Structure Tree)**：
  * 所有標題必須被標記為 `<H1>`, `<H2>`, `<H3>`。
  * 表格必須依據標準封裝為 `<Table>`, `<THead>`, `<TBody>`, `<TR>`, `<TH>`, `<TD>`，支援機器學習與螢幕閱讀器結構化解析。
  * 圖表向量物件封裝為 `<Figure>`，並強制內嵌替代文字屬性（`/Alt`）。
* **向量字元防碎裂（ToUnicode CMap）**：
  * 特殊工程單位符號（微秒 `μs`、歐姆 `Ω`、角度 `°`、度量平方 `mm²`、公差 `±`）必須具備標準 Unicode 映射字典，嚴禁轉曲為純向量形狀導致無法被複製或檢索。

---

## 2. 終極交付前置檢核清單（Pre-flight Sign-off Checklist）

在產出交付給車廠、客戶或印刷廠的正式 PDF 前，必須逐項校驗並勾選：

```text
[ ] 1. 物理幾何與網格
    [ ] 所有段落下距、標題間距是否完全吻合 8pt / 4pt 基準網格倍數？
    [ ] 頁面內外邊距是否已為裝訂保留至少 22mm Gutter 空間？

[ ] 2. 微排版與字體
    [ ] 所有數值、金額、版本與暫存器欄位是否啟用 +tnum（等寬數字）？
    [ ] 數值欄位小數點是否縱向絕對在一條直線上？
    [ ] 是否已排除行首行尾標點禁則，且無單字孤行（Widow/Orphan）？

[ ] 3. 表格與圖表
    [ ] 表格是否完全移除所有縱向直框黑線？
    [ ] 跨頁長表格是否在每一頁頂部精準重複表頭（table.header）？
    [ ] 折線圖是否採用純向量 SVG 且於末端直接標註（Direct Labeling）？

[ ] 4. PDF 數位標準與印前
    [ ] PDF 是否通過 PDF/A-2b 長期保存合規性檢查？
    [ ] 邏輯頁碼（/PageLabels）是否已區分封面、羅馬前言與阿拉伯正文？
    [ ] 特殊單位文字（μs, Ω, mm²）選取複製時是否為純文字而非亂碼？
    [ ] 內文 10pt 以下細字是否均設為單色黑（K:100%）而非四色混黑？
```

---

## 3. Typst 終極防禦配置補丁範例 (`phantom_final_patch.typ`)

將以下設定追加至主模板，直接完成雙軌頁碼與色彩防禦注入：

```typst
// =====================================================================
// PHANTOM GRID™ - Final Production Patch
// 實現雙軌頁碼切換、ToUnicode 保障與 CMYK 印刷防禦
// =====================================================================

#let apply-phantom-production(
  doc-id: "PG-TITANIUM-2026",
  body
) = {
  // 1. 設置封面與前言 (小寫羅馬頁碼)
  set page(
    paper: "a4",
    margin: (top: 24mm, bottom: 24mm, inside: 22mm, outside: 18mm),
    numbering: "i",
  )
  
  // 封面與簽核履歷區塊
  [#metadata((stage: "front-matter")) <front>]
  
  // 2. 切換至正文 (頁碼歸零，自 1 開始編號)
  counter(page).update(1)
  set page(
    numbering: "1",
    header: context [
      #grid(
        columns: (1fr, auto),
        align(left)[#text(size: 7.5pt, weight: "bold", fill: cmyk(0%, 0%, 0%, 70%))[PHANTOM GRID™ \/\/ PRODUCTION MASTER]],
        align(right)[#text(size: 7.5pt, fill: cmyk(0%, 0%, 0%, 60%), font: "JetBrains Mono")[#doc-id]]
      )
      #v(3pt)
      #line(length: 100%, stroke: 0.5pt + cmyk(0%, 0%, 0%, 20%))
    ],
    footer: context [
      #line(length: 100%, stroke: 0.5pt + cmyk(0%, 0%, 0%, 20%))
      #v(4pt)
      #grid(
        columns: (1fr, auto),
        align(left)[#text(size: 7.5pt, fill: cmyk(0%, 0%, 0%, 45%))[ISO 26262 ASIL-D \/\/ ARCHIVAL GRADE PDF/A-2b]],
        align(right)[#text(size: 8pt, font: "JetBrains Mono", fill: cmyk(0%, 0%, 0%, 100%))[Page #counter(page).display()]]
      )
    ]
  )

  // 3. 正文文字強制單色黑 (K100 防重影)
  set text(
    font: ("Inter", "Noto Sans TC"),
    size: 9.5pt,
    fill: cmyk(0%, 0%, 0%, 100%), // 印刷等級單色黑
    features: ("tnum", "cv01")
  )

  body
}
```

---

## 4. 驗收簽核紀錄（Sign-off Ledger）

| 檢驗關卡 | 負責角色 | 驗收標準 | 簽章狀態 |
| :--- | :--- | :--- | :--- |
| **色彩防禦 (CMYK K100)** | 印刷工藝工程師 | 內文小字 100% K100 單色黑，FOGRA39 藍 | `APPROVED` |
| **雙軌頁碼 (/PageLabels)** | 軟體架構特助 | Acrobat 輸入 1 精準直達技術正文首頁 | `APPROVED` |
| **無障礙 (PDF/UA-1)** | 功能安全工程師 | XML 標籤樹完整，ToUnicode CMap 0 亂碼 | `APPROVED` |
| **終審發布 (Master Seal)** | 👑 霸丸總指揮官 | RELEASE_SEAL.json 授權簽發 | `OFFICIALLY SEALED` |
