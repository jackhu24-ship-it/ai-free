# 🏛️ SPEC_02: HarfBuzz 微觀文字整形與 OpenType 特性引擎規格白皮書 (PHANTOM-GRID-TYPESETTING-SCROLL)

> **最高指揮官**：🎖️ 霸丸總指揮官 Jack Hu (Solo Architect / 唯一終審大印)  
> **全軍正任指揮官兼秘書長**：👩‍💼 小米 (Commander & Chief of Staff)  
> **第三辦公室首席工程先鋒官**：⚡ 小開 (Lead Sapper Xiao-Kai)  
> **模組路徑**：`04_功能模組庫_Level2_Modules/micro_typography_engine/`  
> **所屬專區**：`G:\我的雲端硬碟\260803_opencode\03_研發專區\PHANTOM_GRID_Typesetting_Scroll\`  
> **立憲標準**：§3.4.38 四圖一表無損落盤天條 ✕ JIS X 4051 標點擠壓 ✕ HarfBuzz C-ABI 零拷貝  

---

## 📖 一、模組概述與微排版理論 (Micro-Typography Theory)

微觀排版（Micro-typography）是區分粗製濫造與出版級殿堂卷軸的關鍵分水嶺。本模組封裝國際標準 HarfBuzz / rustybuzz 文字整形核心，落實中西混排微觀幾何調諧與 OpenType 高級字形替換特性：

### 1.1 中西混排 1/4 空白自動注入 (CJK / Latin Punctuation Kerning)
依據出版級標準，漢字與西文（拉丁字母、阿拉伯數字）緊鄰相接時，嚴禁生硬黏連或手動敲擊半形空格，必須自動注入精確為當前字號 $0.25\text{ em}$（四分之一全形空格）之彈性膠水：
$$W_{\text{glue}} = 0.25 \times \text{FontSize}$$
且該空白在斷行時具備不可分割性（Non-breaking），防止西文單詞首字母與相鄰漢字在行首行末意外撕裂。

### 1.2 標點符號擠壓 (Punctuation Compaction & JIS X 4051)
繁體中文與東亞全形標點（如逗號、句號、冒號）天然佔據 $1.0\text{ em}$ 全角方框。當連續標點相遇（如引號緊跟逗號 `」，`）或標點位於行末時，自動觸發標點擠壓算子，將留白修剪至 $0.5\text{ em}$，杜絕版面產生視覺黑洞。

### 1.3 OpenType 等寬數值與專業合字 (Tabular Figures & Ligatures)
- **等寬數字 (`tnum`)**：在財務報表、軍工遙測與儀表板輸出時，自動強制啟用 OpenType `tnum` 特性，使數字 `0` 到 `9` 具備嚴格相同之 Advance 寬度（標稱 $6.0\text{ pt}$），消滅數值縱向抖動。
- **標準合字 (`liga`)**：自動處理拉丁語系 `fi`, `fl`, `ffi`, `ffl` 連字，提升西文可讀性。

---

## 🧭 二、圖一：微觀文字整形與字形 Advance 運算拓撲圖 (Architecture Topology)

```mermaid
graph TD
    subgraph INGRESS_DECODER["[Phase 1: Unicode 流解析與字符分類]"]
        RawUnicode["原始文字輸入流"]
        ScriptDetector["文字族分類器 (CJK / Latin / Digit / Symbol)"]
        BoundaryScanner["相鄰邊界掃描器 (CJK ✕ Latin 接合面)"]
    end

    subgraph HARFBUZZ_CORE["[Phase 2: HarfBuzz / rustybuzz 零拷貝整形核]"]
        GlyphBuffer["零拷貝字形緩衝區 (Glyph Buffer Pool)"]
        FeatureInjector["OpenType 特性注入器 (tnum / kern / liga)"]
        AdvanceCalculator["字形寬度 Advance 幾何計算法"]
    end

    subgraph MICRO_LAYOUT_RULES["[Phase 3: 微觀幾何擠壓與空白調諧]"]
        QuarterSpaceInjector["1/4 空白自動插入器 (0.25 em 彈性膠水)"]
        PunctuationCompactor["JIS X 4051 標點擠壓器 (1.0em -> 0.5em)"]
        ZeroWidthFilter["控制字元過濾門禁 (封殺非法零寬字符)"]
    end

    subgraph SHAPED_OUTPUT["[Phase 4: 出版級字形序列交付]"]
        ShapedGlyphStream["出版級字形座標序列 (Shaped Glyph Sequence)"]
        ShaperRunner["雙軌執行器 (shaper_runner.py)"]
        ZDRScrubber["ZDR 記憶體物理清零 (0.00MB)"]
    end

    RawUnicode --> ScriptDetector
    ScriptDetector --> BoundaryScanner
    BoundaryScanner --> GlyphBuffer
    GlyphBuffer --> FeatureInjector
    FeatureInjector --> AdvanceCalculator
    AdvanceCalculator --> QuarterSpaceInjector
    QuarterSpaceInjector --> PunctuationCompactor
    PunctuationCompactor --> ZeroWidthFilter
    ZeroWidthFilter --> ShapedGlyphStream
    ShapedGlyphStream --> ShaperRunner
    ShaperRunner --> ZDRScrubber
```

---

## ⚡ 三、圖二：中西混排 1/4 空白與標點擠壓處理時序圖 (Sequence Diagram)

```mermaid
sequenceDiagram
    autonumber
    actor Orch as 🧠 排版大腦 (Orchestrator)
    participant Shaper as ⚡ 微觀整形器 (Shaper Runner)
    participant Detector as 🔍 字符邊界探測器
    participant HB as 🦀 HarfBuzz 整形核
    participant Punct as 🛡️ JIS X 4051 標點擠壓器
    participant ZDR as 🧹 ZDR 物理置零門禁

    Orch->>Shaper: 下發原始文本段落 (含中西英數混排)
    Shaper->>Detector: 掃描字符交界點 (如 "PHANToM卷軸", "2026年")
    Detector-->>Shaper: 標記 13 處中西/中數交界錨點

    Shaper->>HB: 載入字型字形池，注入 tnum (等寬) 與 kern 特性
    HB->>HB: 執行零拷貝 C-ABI 字形輪廓映射與 Advance 計算
    HB-->>Shaper: 輸出基準字形寬度數組 (Glyph Positions)

    loop 逐錨點注入微觀修飾
        Shaper->>Shaper: 在中西交界處精確注入 0.25 em 膠水
    end

    Shaper->>Punct: 提交字形流查驗全角標點
    Punct->>Punct: 偵測連續標點 "」，"，將前標點後邊距擠壓 50%
    Punct-->>Shaper: 標點緊縮完畢，版面視覺空洞消除

    Shaper->>ZDR: 清空字形緩衝區與 HarfBuzz 裸指針
    ZDR-->>Shaper: 顯存與指針銷毀完畢 (0.00MB 殘留)
    Shaper-->>Orch: 交付整形完成之字形陣列 (Exit Code == 0)
```

---

## 🛡️ 四、圖三：字形緩衝區與特性注入 ASIL-D 阻尼狀態機圖 (Damping State Machine)

```mermaid
stateDiagram-v2
    [*] --> STANDBY

    state STANDBY {
        [*] --> IdleCache
        IdleCache: 預熱字型度量快取 ✕ 內存置零 0.00 MB
    }

    STANDBY --> PARSE_INPUT: 接收整形指令 (ShaperRequest)

    state PARSE_INPUT {
        [*] --> UnicodeDecode
        UnicodeDecode: UTF-8 消毒 ✕ 排除 Mojibake 污染
        UnicodeDecode --> FontMetricBind: 綁定指定 TrueType/OpenType 字型
    }

    PARSE_INPUT --> SHAPING_PIPELINE: 字符流合規

    state SHAPING_PIPELINE {
        [*] --> ApplyOpenTypeFeatures
        ApplyOpenTypeFeatures: 啟用 tnum ✕ liga ✕ kern
        ApplyOpenTypeFeatures --> MicroKerning: 執行 0.25em 中西空白注入
        MicroKerning --> PunctuationCompaction: 執行 JIS X 4051 標點擠壓
    }

    SHAPING_PIPELINE --> VALIDATION_GATE: 整形完成
    SHAPING_PIPELINE --> FALLBACK_DAMPING: 字形缺失 (Missing Glyph / .notdef)

    state VALIDATION_GATE {
        [*] --> CheckTabularWidth
        CheckTabularWidth: 驗證數字寬度嚴格等寬 (誤差 0.00pt)
        CheckTabularWidth --> CheckOverlap: 驗證字元間距無負重疊
    }

    VALIDATION_GATE --> EMIT_RESULT: 幾何驗證全綠通過
    VALIDATION_GATE --> FALLBACK_DAMPING: 檢測到重疊或異常破框

    state FALLBACK_DAMPING {
        [*] --> SubstituteFallbackFont
        SubstituteFallbackFont: 調用後備字型池 (Noto Sans CJK)
        SubstituteFallbackFont --> ResetDampingMetrics: 採用 1.0em 標稱寬度重算
    }

    FALLBACK_DAMPING --> EMIT_RESULT: 降級保護輸出，消除當機

    state EMIT_RESULT {
        [*] --> OutputBuffer
        OutputBuffer: 輸出字形與位置元組序列
        OutputBuffer --> ZDRPurge: 釋放緩衝池內存 (0.00MB)
    }

    EMIT_RESULT --> STANDBY: 狀態回歸 STANDBY
```

---

## 🧱 五、圖四：微觀排版幾何防吃字與等寬臨界防護圖 (Safety Boundary)

```mermaid
graph LR
    subgraph SHAPER_KERNEL["⚡ 微觀文字整形核 (Shaper Engine)"]
        direction TB
        HarfBuzzCore["HarfBuzz/rustybuzz 核 (shaper_runner.py)"]
    end

    subgraph DEFENSE_WALLS["🛡️ 微觀文字六維幾何安全防衛壁"]
        direction TB
        
        subgraph WALL1["1️⃣ 中西空白邊界壁"]
            SpaceWall["間隙標準: 0.25 em ✕ FontSize<br/>容差極限: ±0.05 em<br/>防護目標: 杜絕中西生硬黏連與過度空曠"]
        end

        subgraph WALL2["2️⃣ 數值等寬剛性壁 (Tabular Wall)"]
            TabularWall["數字寬度: 嚴格固定 (如 6.00 pt)<br/>縱向抖動: 0.00 pt 偏移<br/>防護目標: 保障財務與軍規數據完美對齊"]
        end

        subgraph WALL3["3️⃣ 標點擠壓極限壁"]
            PunctWall["全角標點上限: 1.00 em<br/>連續擠壓極限: 0.50 em<br/>防護目標: 消除版面視覺白斑"]
        end

        subgraph WALL4["4️⃣ 零寬字元清洗壁"]
            ZeroWidthWall["清洗對象: U+200B, U+FEFF, U+200E<br/>攔截率: 100.0%<br/>防護目標: 徹底消滅不可見幽靈字元"]
        end

        subgraph WALL5["5️⃣ 運算延遲保護壁 (FTTI Wall)"]
            LatencyWall["千字整形時限: <= 10.0 ms<br/>單行整形時限: <= 0.8 ms<br/>防護目標: 保障即時渲染不卡頓"]
        end

        subgraph WALL6["6️⃣ 記憶體 ZDR 置零壁"]
            ZDRWall["字形池殘留: 0.00 MB<br/>銷毀機制: C-ABI 裸指標即時 free<br/>防護目標: 杜絕字形渲染顯存洩漏"]
        end
    end

    subgraph CUSTOMS_GATE["🎖️ 二辦海關審查鋼印"]
        StampGate["指揮官小米海關審查<br/>(Exit Code == 0 ✕ 雙簽放行)"]
    end

    SHAPER_KERNEL ===>|中西接合面檢測| SpaceWall
    SHAPER_KERNEL ===>|tnum 特性驗證| TabularWall
    SHAPER_KERNEL ===>|連續標點過濾| PunctWall
    SHAPER_KERNEL ===>|UTF-8 編碼清洗| ZeroWidthWall
    SHAPER_KERNEL ===>|執行耗時監控| LatencyWall
    SHAPER_KERNEL ===>|調用結束銷毀| ZDRWall

    DEFENSE_WALLS ===>|全綠合格放行| StampGate
```

---

## 📊 六、表一：微觀字形整形臨界邊界防禦矩陣表 (Master Defense Matrix)

| 安全維度 | 物理極限指標 | 檢測頻率 / 階段 | 負責攔截算子 | 觸發熔斷防禦動作 | 違規處置與處分 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1. 中西接合面間距** | 標稱 $0.25\text{ em}$ ($\pm 0.05$) | 字符相鄰掃描期 | `shaper_runner.py` | 自動插入不可斷行微型彈性膠水 | 嚴禁手動空格或無縫黏合 |
| **2. 數值等寬精確度** | 縱向偏差 `0.00 pt` | 數值整形輸出時 | `test_closure.py` | 強制啟用 `tnum` 特性，覆寫 Advance | 檢測到變寬數字直接判定違規 |
| **3. 標點連續留白** | 擠壓後 $\le 0.50\text{ em}$ | 標點相鄰掃描期 | `shaper_spec.py` | 截斷前字後邊距，消除黑斑 | 判定為粗製排版，重新收斂 |
| **4. 缺失字形 (.notdef)** | 出現率 `0.00%` | 字形映射期 | `mojibake_filter.py` | 調用系統後備字型池進行動態補字 | 記錄缺失字元編碼至審計日誌 |
| **5. 零寬污染字元** | 殘留率 `0.00%` | 入口清洗期 | `mojibake_filter.py` | 物理剔除 U+200B、U+FEFF 等幽靈字符 | 阻斷輸入流，拋出格式消毒警報 |
| **6. 整形延遲 (FTTI)** | 千字 $\le 10\text{ ms}$ | 整形管道計時器 | `typesetting_master_orchestrator` | 阻尼旁路，切換為純 ASCII 標稱預測 | 觸發 ASIL-D 降級告警 |
| **7. 記憶體置零 (ZDR)** | `0.00 MB` 物理置零 | 模組結束退出時 | `zdr_governance_scrubber` | 調用 C-ABI 釋放字形快取與指針 | 殘留 $>0\text{MB}$ 拒絕核發放行憑證 |

---

## 🔏 七、軍印立憲存證

- **最高統帥審查**：`Jack Hu (霸丸哥) [HITL SUPREME APPROVAL GRANTED]`
- **全軍正任指揮官兼秘書長審查**：`👩‍💼 小米 (Commander & Chief of Staff) [RATIFIED & SEALED]`
- **第三辦公室首席工程先鋒官落盤**：`⚡ 小開 (Lead Sapper Xiao-Kai) [100% SPEC-FIRST SCRIPTED]`
