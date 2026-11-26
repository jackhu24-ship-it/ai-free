# PHANToM Grid :: MOD_TYPOGRAPHY_BRIDGE 技術白皮書與架構規格書

> **模組名稱**：`MOD_TYPOGRAPHY_BRIDGE` (跨可視區文書天卷字體響應與多端排版中介橋樑)  
> **版本**：`v2.0.0` (Extended)  
> **主責將領**：指揮官小米 ✕ 首席工程先鋒官小開  
> **最高立憲原則**：100% 依循國際標準（W3C / WCAG 2.2 / Apple HIG / Google Material 3）✕ 純英文交付合約天條 ✕ 7 吋視網膜穿透律 ✕ 好萊塢 80% 安全框

---

## 🏛️ 一、模組定位與雙軌規格合約 (Dual-Track Spec Sheet)

### 1. 模組定位
`MOD_TYPOGRAPHY_BRIDGE` 作為 PHANToM Grid 系統與「文書天卷 (`MOD-SCROLL-01`)」之間的跨可視區字體響應、排版解析、多端比例縮放與國際化無中文合約驗證之中介橋樑。

### 2. 四階段合約職責 (Four-Phase Lifecycle Contract)
1. **Phase 1 (Ingress & Gate Validation)**：
   - 驗證輸入文字流，強制過濾中文字元合約（`\u4e00` ~ `\u9fff` 嚴格攔截拋出 `ValueError`）。
   - 驗證視口尺寸 `viewport_width` 與螢幕尺寸 `screen_inch` 參數合法性。
2. **Phase 2 (Staging & Modular Scaling)**：
   - 依據 7 吋（小型平板/半屏 600px~768px）、9 吋（中型平板 768px~1024px）及 12 吋+ 桌面端動態對齊模組系數（Modular Scale）。
   - 自適應預分配行高（1.45 ~ 1.7）、字距（Kerning 0.2px ~ 0.4px）與卡片留白。
3. **Phase 3 (Core Compute & Audio Pacing Engine)**：
   - 執行自動化每行字元數限制（CPL 40 ~ 72 字元/行），限制最大寬度（Max-width 72ch），消滅閱讀疲勞。
   - 內文雙軌風格精確切換：傳統精裝風格（`traditional_2em`）✕ 現代數位卡片風格（`modern_block` 0 縮排 + 12px~16px 段距）。
   - 標題零縮排原則（Flush Left 靠左對齊，無首行縮排）。
   - 影音導讀時間軸標記計算（-14 LUFS 廣播級語音標準，150 wpm 零延遲對齊）。
4. **Phase 4 (Governance & ZDR Memory Scrub)**：
   - 輸出標準化渲染參數，執行 2-Pass ZDR 物理銷毀（`clear()` + `gc.collect()`）與不可篡改 SHA-256 審計雜湊。

---

## 📊 二、滿血四圖一表架構白皮書

### 圖一：系統總體架構與拓撲圖 (graph TD)
```mermaid
graph TD
    A["Solo HITL Sovereign (Jack Hu)"] -->|Document Scroll Payload| B("MOD_TYPOGRAPHY_BRIDGE Gateway")
    B --> C{"Phase 1: Ingress & Validation"}
    C -->|Violation: Contains Chinese| E["Abort & Raise ValueError"]
    C -->|Valid English Text Payload| D["Phase 2: Adaptive Staging & Kerning"]
    D -->|Screen <= 7.0 inch / <= 768px| F1["Compact 7-inch Scale (H1: 24px, Body: 16px, LH: 1.45)"]
    D -->|7.0 < Screen <= 9.0 inch| F2["Balanced 9-inch Scale (H1: 30px, Body: 16.5px, LH: 1.6)"]
    D -->|Screen > 9.0 inch / > 1024px| F3["Desktop Large Scale (H1: 38px, Body: 18px, LH: 1.7)"]
    F1 --> G["Phase 3: Core Compute & -14 LUFS Pacing"]
    F2 --> G
    F3 --> G
    G --> H["Phase 4: Governance & ZDR Audit"]
    H --> I["SHA-256 Cryptographic Receipt [PASS]"]
```

### 圖二：全生命週期時序互動流向圖 (sequenceDiagram)
```mermaid
sequenceDiagram
    autonumber
    actor Sovereign as Jack Hu (Solo HITL)
    participant Gateway as MOD_TYPOGRAPHY_BRIDGE Gateway
    participant Engine as Layout Compute & Audio Engine
    participant ZDR as Zero-Data-Retention Guard

    Sovereign->>Gateway: Submit Document Scroll Payload & Viewport Spec
    Gateway->>Gateway: Phase 1: Assert No Chinese & Validate Viewport Schema
    Gateway->>Engine: Phase 2: Allocate Modular Scale, Line Height & Kerning
    Engine->>Engine: Phase 3: Compute Optimal Line Length & -14 LUFS Narration Timeline
    Engine->>ZDR: Phase 4: Wipe Intermediate Memory Slab & Purge Buffer
    ZDR-->>Sovereign: Return Cryptographic Audit Receipt (SHA-256) [READY]
```

### 圖三：動態數值與狀態轉移圖 (stateDiagram-v2)
```mermaid
stateDiagram-v2
    [*] --> IngressReceived
    IngressReceived --> Validated: English Only & Valid Schema
    IngressReceived --> Rejected: Chinese Detected (\u4e00-\u9fff)
    Validated --> Staged7Inch: Screen <= 7.0 inch (Width <= 768px)
    Validated --> Staged9Inch: 7.0 < Screen <= 9.0 inch (Width <= 1024px)
    Validated --> StagedDesktop: Screen > 9.0 inch (Width > 1024px)
    Staged7Inch --> PacingCompute: Compact Scale (24px/16px, Kerning 0.2px)
    Staged9Inch --> PacingCompute: Balanced Scale (30px/16.5px, Kerning 0.3px)
    StagedDesktop --> PacingCompute: Large Scale (38px/18px, Kerning 0.4px)
    PacingCompute --> ZDR_Wipe: Generate -14 LUFS Markers (150 wpm)
    ZDR_Wipe --> [*]: Purge Memory & Return SHA-256 Hash
```

### 圖四：安全邊界、顯存熔斷與防護隔離圖 (graph LR)
```mermaid
graph LR
    subgraph Sandbox_Isolation ["LAW-ENG-09 Mirror Sandbox Isolation"]
        A["Raw Document Payload Stream"] --> B{"Language Firewall (0% Chinese)"}
        B -->|Pass (Pure English)| C["Modular Scaling Arena (SRAM Tier)"]
        C --> D["50GB VRAM Meltdown Watchdog"]
        D --> E["-14 LUFS Pacing Estimator"]
        E --> F["2-Pass ZDR Physical Wipe (0.00MB Leak)"]
    end
```

### 表一：系統資源調配、臨界邊界與防禦矩陣表
| 階段 (Phase) | 核心職責 | 臨界邊界與硬指標 | 觸發條件與防禦機制 | Fallback / 異常處理 |
| :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | 請求架構與文字合約驗證 | 0% 容忍中文 (`\u4e00`-`\u9fff`)、Pydantic v2 嚴格校驗 | 偵測到任何中文字元或非法視窗尺寸 | 立即中斷並拋出 `ValueError` |
| **Phase 2: Staging** | 畫面尺寸與排版留白對齊 | 7 吋 / 9 吋 / 桌面端自適應階層 | 依據 `screen_inch` 與 `viewport_width` 選擇字型與行高 | 預設採用 9 吋黃金平衡參數 |
| **Phase 3: Compute** | 行寬、縮排與影音同步計算 | 40 至 72 字元/行限制、-14 LUFS 語音標準 (150 wpm) | 自動切換現代數位卡片與傳統精裝風格 | 動態折行與文字裁剪，防破框 |
| **Phase 4: Governance** | ZDR 物理銷毀與防篡改審計 | SHA-256 不可篡改雜湊、50GB 顯存硬熔斷、0.00MB 殘留 | 管線結束後強制 `clear()` 與 `gc.collect()` | 確保物理銷毀驗收 100% 通過 |

---

## 📐 三、跨可視區（7 吋、9 吋、桌面端）文書編排硬規範

### 1. 跨裝置字型大小與行高階層對照表 (Modular Scale)
| 樣式層級 (Hierarchy) | 7 吋小型視窗 (Width ~600px) | 9 吋平衡視窗 (Width ~800px) | 桌面旗艦端 (Width 1024px+) | 憲兵硬門禁裁決 (Hard Gate) |
| :--- | :--- | :--- | :--- | :--- |
| **主標題 (H1)** | **24px** (Bold 700, 行高 1.15) | **30px** (Bold 700, 行高 1.15) | **38px** (Bold 700, 行高 1.1) | 靠左對齊，嚴禁首行縮排 |
| **副標題 (H2)** | **18px** (SemiBold 600, 行高 1.2) | **22px** (SemiBold 600, 行高 1.2) | **26px** (SemiBold 600, 行高 1.15) | 階層粗細對比須分明 |
| **三級標題 (H3)** | **16px** (Medium 500, 行高 1.3) | **18px** (Medium 500, 行高 1.3) | **20px** (Medium 500, 行高 1.25) | 緊湊導航小標 |
| **內文 (Body Text)** | **16px** (Regular 400, 行高 1.45) | **16.5px** (Regular 400, 行高 1.6) | **18px** (Regular 400, 行高 1.7) | < 16px 絕對死線，嚴禁螞蟻字 |
| **核心指標 / TAM 數字** | **28px** (ExtraBold 800) | **32px** (ExtraBold 800) | **36px** (ExtraBold 800) | 強化大字視覺穿透感 |

### 2. 四大隱形破版危機防禦機制
1. **防禦性字體過小（蟻字災難）**：
   - 7 吋半屏視窗強制正文地板 $\ge 16\text{px}$（簡報投影片地板 $\ge 18\text{pt}$、主標 $\ge 40\text{pt}$），以物理級大字直接穿透評審視網膜。
2. **表格自動換行與管道符炸裂**：
   - 限制每行字元數 $\le 40$ 字元，強制執行 Markdown 表格垂直管道符（`|`）對齊與字數裁剪，支援水平滾動容器。
3. **首行縮排與區塊留白失控**：
   - 7 吋行動/分割視窗強制採用「現代數位卡片風格（0 縮排 + 12px 段距）」，杜絕 2em 縮排吞噬狹窄橫向空間。
4. **字幕與關鍵資訊遭遇平台遮擋**：
   - 全面導入好萊塢 80% Title Safe 安全框硬門禁，下三分字幕與關鍵資訊嚴格內縮 10%，杜絕播放器進度條與黑邊遮擋。
