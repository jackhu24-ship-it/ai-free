# MOD_AUTOCAD_COMPONENT_ENGINE (AutoCAD 零件模組與顯示最佳化引擎)

> **全軍編號**：`PG-MOD-36-COMPONENT` / `MOD_AUTOCAD_COMPONENT_ENGINE`  
> **版本**：`v2.0.0` (Component Engine & Display Optimization Suite)  
> **最高統帥**：🎖️ Jack Hu (霸丸哥)  
> **中樞指揮**：👩‍💼 指揮官小米 (Commander Xiaomi)  
> **安全等級**：ASIL-D 零腦裂合規 / ZDR (Zero Data Retention)  
> **技術標準**：CNS / ISO 國際工程零件與高解析度顯示標準  

---

## 模組簡介
本模組為 PHANToM Grid 級別的 Level 2 功能模組，完整整合了 AutoCAD 標準零件定義、LISP 批次自動化插入、Python BOM 屬性萃取，以及針對高解析度螢幕與多螢幕環境的字型、Nerd Fonts 轉譯、GPU 渲染最佳化設定。

## 核心功能與執行指令
1. **LISP 批次圖塊插入**: 於 AutoCAD 中載入 `scripts/batch_blocks.lsp` 並執行 `BATCH-INSERT-PARTS`。
2. **Python BOM 萃取**: 執行 `python scripts/extract_bom.py` 產出結構化零件清單（JSON / CSV）。
3. **單元測試驗證**: 執行 `python tests/test_engine.py` 確保模組算子完整性。
4. **Level 4 CLI 控制台**: 於終端機執行 `cad_component`（支援 `status`、`bom --csv`、`bom --json` 與 1-5 互動選單）。

---

## 🏛️ 一、AutoCAD 零件四大核心區別

| 功能類型 | 定義與特性 | 適用場景 | 相關指令 |
| :--- | :--- | :--- | :--- |
| **圖塊 (Blocks)** | 具有獨立定義的物件集合。修改圖塊定義時，圖面中所有相同的圖塊實例會同步更新，支援屬性文字 (Attributes)。 | 標準化零件（螺絲、軸承、標準接頭、電氣符號）。 | `BLOCK` (建立), `INSERT` (插入), `BEDIT` (編輯) |
| **群組 (Groups)** | 僅將多個物件綁定為單一選取單位，沒有獨立的定義檔。解散或編輯極為靈活，不具備圖塊的記憶體優化與同步更新特性。 | 暫時需要一起移動、複製的非標準組合。 | `GROUP`, `UNGROUP` |
| **外部參照 (Xrefs)** | 將獨立的 `.dwg` 圖檔作為子組件參照載入主圖面中。主圖面隨時讀取外部檔案的最新變更。 | 大型機械裝配圖、多人協同設計的次系統。 | `XREF`, `XATTACH` |
| **圖層 (Layers)** | 依功能、材質、製程或線型區分物件屬性（顏色、線寬、開關狀態），而非幾何物件的實體結合。 | 管理整張圖面中不同類別的圖元（中心線、輪廓線、標註）。 | `LAYER` |

---

## 🖥️ 二、高解析度螢幕與多螢幕顯示最佳化矩陣 (`config/module_config.yaml`)

```yaml
display_and_rendering_optimization:
  hardware_acceleration: false  # 設為 false 避免傳統 CAD 軟體文字模糊
  dpi_scaling_override: "Application"
  font_family: "'JetBrainsMono Nerd Font', 'FiraCode Nerd Font', Consolas, 'Segoe UI Emoji', monospace"
  terminal_default_profile: "Command Prompt"
```

* **ClearType 與文字銳利化**：啟用 Windows ClearType 消除次像素鋸齒。
* **高 DPI 縮放覆寫**：針對傳統 CAD 軟體指定「由應用程式執行縮放 (Application)」，杜絕點陣圖插補模糊。
* **Nerd Fonts 降級鏈 (Font Fallback)**：`JetBrainsMono Nerd Font` $\to$ `FiraCode` $\to$ `Consolas` $\to$ `Segoe UI Emoji`，徹底根絕符號方框亂碼。

---

## 🏛️ 三、四圖一表架構白皮書

### 1. 架構圖 (System Topology Diagram)
```mermaid
graph TD
    CAD_User["AutoCAD 工程師 / Agent"] --> BlockDef["1. BLOCK 定義 (幾何+ATTDEF 屬性)"]
    BlockDef --> LispBatch["2. AutoLISP 批次插入 (scripts/batch_blocks.lsp)"]
    LispBatch --> DwgCanvas["AutoCAD 實體圖面 (實例化圖元矩陣)"]
    DwgCanvas --> Extractor["3. BOM 屬性萃取器 (scripts/extract_bom.py)"]
    Extractor --> Aggregation["4. 零件料號與數量聚合 (SUM Qty / Total Cost)"]
    Aggregation --> OutputJSON["輸出標準 JSON / CSV BOM 清單"]
    Aggregation --> WORMHash["WORM SHA-256 密碼學審計指紋"]
    WORMHash --> ZDRPurge["ZDR 記憶體物理清零 (0.00MB)"]
```

### 2. 時序圖 (Sequence Flow Diagram)
```mermaid
sequenceDiagram
    autonumber
    actor Caller as 呼叫方 (Agent/CLI)
    participant LISP as AutoLISP 批次腳本
    participant CAD as AutoCAD 核心環境
    participant Extractor as BOMExtractor (Python)
    participant ZDR as ZDR 清零閘道

    Caller->>LISP: 執行 c:BATCH-INSERT-PARTS (名稱, 數量, 比例)
    LISP->>CAD: (tblsearch "BLOCK" blockName) 檢查符號表
    alt 符號存在
        LISP->>CAD: 迴圈執行 _.-INSERT 計算等距坐標
        CAD-->>LISP: 成功插入實體圖塊
    else 符號不存在
        LISP-->>Caller: 報警中止，防止空插入
    end
    Caller->>Extractor: 傳入圖塊屬性陣列 (load_instances)
    Extractor->>Extractor: 料號規格聚合 (aggregate_bom)
    Extractor->>Extractor: 計算 WORM SHA-256 雜湊
    Extractor-->>Caller: 產出 JSON / CSV 零件清單
    Caller->>ZDR: purge_zdr()
    ZDR->>ZDR: 就地擦除記憶體快取 (0.00MB)
```

### 3. 表一：系統資源調配、臨界邊界與防禦矩陣表
| 階段 (Stage) | 監控指標與項目 | 臨界邊界 (Critical Boundary) | 觸發條件 (Trigger Condition) | 回退防禦機制 (Fallback Action) |
| :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Def** | Pydantic 屬性標籤合約 | `PART_NO` 存在且非空、數量 $\ge 1$、單價 $\ge 0$ | 欄位缺失或負值 | 拋出 `ValidationError` 並拒絕定義 |
| **Phase 2: Staging** | 批次插入陣列規模 | 單次批次上限 $\le 10,000$、縮放比 $> 0.001$ | 數量 $> 10,000$ 或比例 $\le 0$ | 自動截斷至安全邊界並警報 |
| **Phase 3: Compute** | AutoLISP 符號表檢驗 | `(tblsearch "BLOCK" name) == TRUE` | 圖面無此圖塊定義 | 立即中斷插入迴圈，防止髒資料注入 |
| **Phase 4: Egress** | BOM 聚合、WORM SHA-256、ZDR | 聚合料號 100% 正確、雜湊值 64 字元、快取 $0.00\text{MB}$ | 雜湊校驗失敗或記憶體殘留 | 強制快取物理擦除並鎖死輸出憑證 |
