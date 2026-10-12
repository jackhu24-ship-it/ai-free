# TASK-005: PHANTOM GRID :: TITANIUM DOC ENGINE (CLI 全自動編譯工廠)

**任務編號**：`TASK-PG-2026-005`  
**分派對象**：特戰工兵 Bob (C:\ibm-bob\01_WORKSPACE)  
**最高指揮官指導**：「打造出來多是 PHANTOM GRID」——全世界第一套專屬車載與出版級 Doc-as-Code PDF 編譯引擎，統一烙印 PHANTOM GRID 品牌與軍事級終端介面！

---

## 1. 任務背景與目標
現有出版軟體（InDesign、LaTeX、HTML2PDF）無法實現車載工程、數據圖表與頂級出版微排版的單一閉環。
PHANTOM GRID 已制定世界第一 PDF 大憲章（`PG-ARCH-PDF-MANIFESTO-2026`）。
工兵 Bob 必須利用 50 Bobcoins 雲端 GPU 算力，將其封裝為一套完全零外部依賴、純本地運行的單一獨立 Python CLI 工具：
**`phantom_grid_doc.py`**（支援別名 `pg-doc`）及配套單元測試 `test_phantom_grid_doc.py`。

---

## 2. 核心架構與功能規格

### 2.1 終端 ASCII 戰袍與品牌烙印 (Visual Branding)
當執行 `python phantom_grid_doc.py` 或任何子指令時，首行必須輸出標準 PHANTOM GRID 戰隊 ASCII 標誌與版本資訊：
```text
================================================================================
██████╗ ██╗  ██╗ █████╗ ███╗   ██╗████████╗ ██████╗ ███╗   ███╗     ██████╗ ██████╗ ██╗██████╗ 
██╔══██╗██║  ██║██╔══██╗████╗  ██║╚══██╔══╝██╔═══██╗████╗ ████║    ██╔════╝ ██╔══██╗██║██╔══██╗
██████╔╝███████║███████║██╔██╗ ██║   ██║   ██║   ██║██╔████╔██║    ██║  ███╗██████╔╝██║██║  ██║
██╔═══╝ ██╔══██║██╔══██║██║╚██╗██║   ██║   ██║   ██║██║╚██╔╝██║    ██║   ██║██╔══██╗██║██║  ██║
██║     ██║  ██║██║  ██║██║ ╚████║   ██║   ╚██████╔╝██║ ╚═╝ ██║    ╚██████╔╝██║  ██║██║██████╔╝
╚═╝     ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝   ╚═╝    ╚═════╝ ╚═╝     ╚═╝     ╚═════╝ ╚═╝  ╚═╝╚═╝╚═════╝ 
================================================================================
              PHANTOM GRID™ :: TITANIUM DOC ENGINE v1.0.0
          Commanded by Jack Hu ✕ Offline Zero-Dependency Architecture
================================================================================
```

### 2.2 CLI 子指令規範 (Command Suite)
`phantom_grid_doc.py` 必須支援以下四大核心子命令：

1. **`build` (一鍵全鏈路編譯)**
   - 語法：`python phantom_grid_doc.py build [source.typ] [--out output.pdf] [--cmyk] [--pdfa]`
   - 功能：自動依序執行「資源與字體檢查 ➔ 向量圖表生成 ➔ 微排版靜態校驗 ➔ 官方 Typst 內核編譯 ➔ 生成 PDF/A-2b 規格書」。
   - 支援 `--cmyk` 參數注入 FOGRA39 科技藍與 K100 純黑色彩防禦補丁。
   - 支援雙卷同時編譯（規格書 + 微排版手冊）。

2. **`verify` (印前微排版自檢門禁)**
   - 語法：`python phantom_grid_doc.py verify [target_dir]`
   - 功能：執行 9 大維度印前自檢（8pt/4pt 網格、OpenType `+tnum`、三線表零縱框、避頭尾禁則、懸掛縮排公式、雙軌 `/PageLabels`、ToUnicode 防碎裂）。
   - 輸出全彩色檢驗報告（全綠即 PASS，任一紅燈即拒絕編譯）。

3. **`charts` (向量工程圖表引擎)**
   - 語法：`python phantom_grid_doc.py charts [--output-dir assets/images/]`
   - 功能：自動生成三大車載工程純向量 SVG：
     - `latency_benchmark.svg`（延遲折線圖，Direct Labeling）
     - `jitter_histogram.svg`（抖動直方圖，±1.25ns 確定性邊界）
     - `terminal_metallography.svg`（USCAR-21 / VW 60330 端子壓接 B-Crimp 金相截面向量圖）

4. **`version` / `info` (架構資訊反查)**
   - 語法：`python phantom_grid_doc.py info`
   - 輸出當前 PHANTOM GRID 系統狀態、編譯器核心版本、真身金庫指針、統帥授權大印指紋。

---

## 3. 安全與代碼規範 (Hard Requirements)
1. **零外部連線與零 Token 依賴**：所有圖表生成與靜態檢核必須純 Python 原生庫（標準庫 + typst-py）實現，不打任何外部 HTTP API。
2. **Windows UTF-8 兼容性**：在所有字串讀寫加上 `encoding="utf-8", errors="replace"`，杜絕 GBK/CP950 錯誤。
3. **單元測試全綠 (100% PASS)**：提供 `test_phantom_grid_doc.py`，覆蓋所有子命令、異常輸入與防禦分支。
4. **輸出目的地**：施工完成後，將模組與測試提交至 `C:\ibm-bob\02_OUTBOX\phantom_grid_doc\`。

---
**空投時間**：2026-10-02  
**發布節點**：PHANTOM GRID Command HQ ✕ 小米海關  
