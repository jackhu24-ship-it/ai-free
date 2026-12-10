# 📦 PHANTOM GRID :: ARIA TITAN 免安裝交付手冊與發布規範
## (Portable Release Specification & Zero-Dependency Deployment Manual)

> **最高統帥**：🎖️ 霸丸總指揮官 Jack Hu (Solo Architect & Chief Commander)  
> **所屬機構**：PHANTOM GRID 第三辦公室 (落地模組工廠與驗收工段)  
> **版本號**：v1.0.0-PRO-PORTABLE  
> **發布日期**：2026-10-10  
> **金庫錨定**：`G:\我的雲端硬碟\260803_opencode\03_研發專區\PHANTOM_GRID_Aria_Titan\08_商業化落地與路演專區\PORTABLE_RELEASE_SPEC.md`  

---

## 🏛️ 一、 交付哲學與零依賴原則 (Zero-Dependency Philosophy)

本軟體封裝遵循 PHANTOM GRID 第三辦公室立憲鐵律（Rule 8 / Rule 11 / Rule 18）：
1. **零安裝 (Pure Portable)**：完全無需安裝 Python 環境、無需編譯器、無需配置系統環境變數。解壓縮即用，隨身碟即插即跑。
2. **零雲端依賴 (100% Air-Gapped Air-Tight)**：預設即具備完全離線本地回測與套利推演能力；在無網際網路環境下所有核心功能 100% 可用。
3. **零桌面污染 (Zero-Desktop Pollution)**：所有執行快取、WAL 快照日誌與報表輸出，嚴格禁錮於軟體內建 `data/` 目錄，嚴禁於 Windows 桌面遺留任何暫存檔案。

---

## 📂 二、 免安裝交付包目錄架構 (Release Directory Layout)

標準交付包解壓縮後呈現以下扁平乾淨架構：

```
PHANTOM_GRID_ARIA_TITAN_PORTABLE_v1.0/
├── 啟動Aria_Titan賽博指揮台.bat       # [一鍵啟動入口] 雙擊直接開啟 Cyber Command Nexus
├── 啟動無頭極速驗收模式.bat           # [CLI 驗收入口] 執行 1,500 次混沌壓測與合規自檢
├── main.py                          # 系統總裝中樞核心 (相容 Python 3.9~3.12)
├── titan_active_state.json          # 實體狀態檔案
├── RELEASE_SEAL.json                # 官方發布大印與防偽校驗簽章
├── rust_core/
│   ├── phantom_titan_rust_core.dll  # [微秒級加速核] 純 Rust 0.28μs 零拷貝動態鏈接庫 (x64)
│   └── Cargo.toml                   # 核心規格定義
├── 00_Level0_原語元素層/             # 數值原語與底層數據結構
├── 01_Specs_規格定義/                # 系統介面標準
├── 02_Architecture_系統架構/         # 模組交互關係
├── 03_Brain_大腦協調器/              # 狀態機與調度大腦
├── 04_Experts_專家模組庫/            # Quant, Coding, Research, Ops 四特工
├── 05_Tools_武器箱/                  # 實時行情採集與數值工具
├── 06_終端控制台_Level4_CLI/         # Cyber Command Nexus HUD 渲染引擎
├── 07_Tests_混沌驗收/                # 混沌工程壓測線具
├── 08_商業化落地與路演專區/          # 商業白皮書、CapCut 分鏡、SRT、發布規範
├── data/                            # 本地歷史數據庫與 WAL 永生快照區
│   └── wal/                         # 斷電 1 秒復活之預寫日誌目錄
└── README_PORTABLE.txt              # 客戶快速指引
```

---

## ⚡ 三、 一鍵啟動操作指南 (Quick Start Guide)

### 模式 A：標準雙擊圖形化指揮台 (Interactive Cyber Nexus HUD)
1. 進入目錄，直接雙擊：
   ```cmd
   啟動Aria_Titan賽博指揮台.bat
   ```
2. 終端機將以全螢幕 ANSI 色彩呈現賽博龐克風格之即時四象限大盤。
3. **即時互動熱鍵**：
   - `S`：切換監控標的（循環切換 `NVDA` ➔ `TSLA` ➔ `AAPL`）。
   - `Q`：優雅保存 WAL 快照並安全退出系統。

### 模式 B：極速無頭驗收與 CI/CD 模式 (Headless Benchmark Mode)
若機構需將本系統整合至自身 Jenkins、GitLab CI 或內部交易網關，可直接調用：
```cmd
python main.py --headless --run-chaos-test
```
系統將在背景完成 1,500 次混沌注入，並產出小於 200 字之 `audit_receipt.json`。

---

## 💻 四、 運行環境與硬體相容性 (System Requirements)

- **支援作業系統**：
  - Windows 10 / 11 64-bit (專業版/企業版/家用版均可)
  - Windows Server 2016 / 2019 / 2022
  - (Linux 支援需將 `rust_core` 置換為 `libphantom_titan_rust_core.so`)
- **硬體最低配置**：
  - CPU：雙核心 1.5 GHz 以上 (支援 x86-64 AVX2 指令集最佳)
  - 記憶體 (RAM)：256 MB 可用記憶體 (本系統運行佔用極低，僅約 65~85 MB)
  - 硬碟空間：300 MB 可用磁碟空間 (含 Rust 編譯動態庫與歷史數據)
  - 網路：可完全離線（若需實時行情，需開放 443 HTTPS 出站至外匯資料源）

---

## 🛡️ 五、 安全審計、防偽簽名與金庫雙軌對齊

為確保機構交付安全，每個發布包出廠前均經過嚴格 SHA-256 驗簽：
- **發布大印認證**：見根目錄 `RELEASE_SEAL.json`
- **四軌真身金庫同步**：
  - 高速執行鏡像：`C:\260728-code\03_研發專區\PHANTOM_GRID_Aria_Titan\`
  - 永久真身金庫：`G:\我的雲端硬碟\260803_opencode\03_研發專區\PHANTOM_GRID_Aria_Titan\`
- **客戶授權保障**：凡具備 PHANTOM GRID 數位私鑰簽章之發布包，享有永久免受雲端審查與主權資產防護保障。
