# 🏛️ SPEC_00: 文書排版天卷系統全域完全體架構總綱白皮書 (PHANTOM-GRID-TYPESETTING-SCROLL)

> **最高指揮官**：🎖️ 霸丸總指揮官 Jack Hu (Solo Architect / 唯一終審大印)  
> **執行秘書處**：👩‍💼 小米海關安檢署  
> **專案位置**：`G:\我的雲端硬碟\260803_opencode\03_研發專區\PHANTOM_GRID_Typesetting_Scroll\`[cite: 1, 8]  
> **法定落款**：`[ RATIFIED & CO-SIGNED BY: 🎖️ COMMANDER JACK HU ✕ 👩‍💼 EXECUTIVE SECRETARY XIAOMI ]`[cite: 1, 8]  
> **立憲標準**：§3.6.1/Rule 55 雙簽定錨 ✕ §3.4.38 四圖一表無損落盤 ✕ §3.3 視覺幾何裝甲 ✕ ASIL-D 零容錯管線[cite: 1, 7, 8]  

---

### 📂 模組實體檔案結構樹狀圖 (方案 A: 架構抽屜宣告)

```text
G:\我的雲端硬碟\260803_opencode\03_研發專區\PHANTOM_GRID_Typesetting_Scroll\
├── handoff.md                                                  # 本專案唯一真理交接斷點 (記錄排版里程碑)[cite: 1, 3]
├── phantom_typesetting_config.yaml                             # 全域排版邊界 (行寬、覆蓋率、字型池配置)
├── Cargo.toml                                                  # Rust 高性能排版微內核 Workspace 根設定[cite: 3]
│
├── 00_System\Standards\                                        # 專項規範抽屜 (依需求外鏈調用，開機不載)[cite: 1, 3]
│   ├── STANDARDS_TYPESETTING_FIRST.md                          # 國際排印規範 (ISO/IEC 14496, JIS X 4051 CJK 禁則)
│   ├── TYPOGRAPHY_GEOMETRY_GUARD.md                            # §3.3 幾何天條 (覆蓋率 >= 78%, 懸掛縮排, 銘牌淨空)[cite: 7]
│   └── CORE_PITFALLS_LEDGER.md                                 # 避坑裝甲庫 (排版破框、Mojibake 亂碼、跨頁孤行孤字)[cite: 1, 3]
│
├── 01_頂層總綱與架構_Specs\                                     # 抽屜 1: 白皮書圖紙庫 (四圖一表先行)[cite: 1, 3]
│   ├── SPEC_00_Typesetting_Master_Architecture.md              # 👈 本規格白皮書 (SSOT 真身)[cite: 1, 3]
│   ├── SPEC_01_Knuth_Plass_DAG_Break_Engine.md                 # 全域動態規劃斷行與懲罰函數白皮書
│   ├── SPEC_02_HarfBuzz_OpenType_Shaper.md                        # 微觀排版、中西混排 1/4 空白與等寬數字合約
│   ├── SPEC_03_Page_Geometry_Float_Solver.md                      # 多欄流體佈局、孤行寡行抑制與基線網格對齊
│   ├── SPEC_04_Vector_PDF_ReportLab_Engine.md                  # 出版級 A4/16:9 向量 PDF 與 PDF/A 封裝白皮書
│   └── SPEC_05_ZDR_Layout_Memory_Governance.md                 # 記憶體物理置零 (0.00MB 殘留) 與雙簽收執[cite: 1, 3]
│
├── 02_基底元素庫_Level0_Elements\                              # 抽屜 2: 底層原語與 Rust 高速微內核[cite: 1, 7]
│   ├── crates\phantom_shaper_core\                             # Rust 文本整形內核 (封裝 rustybuzz / harfbuzz)
│   │   ├── Cargo.toml
│   │   └── src\
│   │       ├── lib.rs                                          # C-ABI 符號導出 (Zero-Copy 裸指標穿透)[cite: 1]
│   │       ├── text_shaper.rs                                  # OpenType 特性解析與字形 Advance 計算
│   │       └── knuth_plass_core.rs                             # 高速動態規劃活躍節點環
│   ├── glyph_buffer_pool.py                                    # 零拷貝字形點陣與路徑位元組緩衝區原語[cite: 7]
│   └── mojibake_filter.py                                      # Anti-Mojibake 字符清洗與 UTF-8 消毒門禁
│
├── 03_原子小配件_Level1_Parts\                                 # 抽屜 3: 單一職能配件與過濾器[cite: 1, 7]
│   ├── cjk_punctuation_fence.py                                # JIS X 4051 行首行末標點禁則過濾器
│   ├── commander_badge_isolator.py                             # 統帥 ✕ 秘書雙簽銘牌安全淨空隔離器 (>= 48px)[cite: 3, 7]
│   ├── hanging_indent_formatter.py                             # 清單負縮排 (-1.8em) 格式化組件
│   └── baseline_grid_aligner.py                                # 垂直基線網格對齊吸附器
│
├── 04_功能模組庫_Level2_Modules\                               # 抽屜 4: 核心排版引擎 (雙軌代碼)[cite: 1, 7]
│   ├── knuth_plass_breaker\                                    # 全域動態規劃斷行模組 (breaker_spec / runner)
│   ├── micro_typography_engine\                                # 微觀文字整形模組 (shaper_spec / runner)
│   ├── vector_pdf_compiler\                                    # 向量 PDF 出版編譯器 (pdf_spec / runner)
│   └── zdr_governance_scrubber\                                # 記憶體安全與數位鋼印模組 (scrubber_spec / runner)[cite: 7]
│
├── 05_中樞大腦與路由_Level3_Orchestrator\                      # 抽屜 5: 排版總裝大腦與調度管線[cite: 1, 7]
│   ├── typesetting_master_orchestrator.py                      # 泰坦排版編排大腦 (FSM 四階段生命週期中樞)
│   ├── flex_space_balancer.py                                  # 垂直覆蓋率調諧大腦 (>= 78.0% 空間補償)[cite: 7]
│   └── format_dispatch_router.py                               # 多格式分流器 (PDF / DOCX / PPTX / 提詞字卡)
│
├── 06_終端控制台_Level4_CLI\                                   # 抽屜 6: 原生 CLI 與視覺化預覽工具[cite: 1, 7]
│   ├── scroll_cli.py                                           # 單一入口指令 (phantom-scroll build)
│   ├── layout_preview_tui.py                                   # 終端 ASCII / ANSI 版面骨架即時預覽器
│   └── export_inspector.py                                     # 出版品規格合規性檢閱面板
│
└── 07_混沌門禁驗收_Level5_Tests\                               # 抽屜 7: 端到端閉環與排版極限驗收[cite: 1, 7]
    ├── test_knuth_plass_closure.py                             # 斷行算法收斂性與邊界拉伸驗收
    ├── test_typographic_geometry_armor.py                      # §3.3 幾何天條防爆測試 (破框、重疊、覆蓋率)[cite: 7]
    ├── test_zdr_zero_residual.py                               # 1,000 輪排版內存 0.00MB 殘留物理審計[cite: 1]
    ├── run_test_task.py                                        # 黑盒極限驗收任務 (雙場景 100% PASS 啟動器)[cite: 1]
    └── test_typesetting_chaos_e2e.py                           # 1,500 次排版異常字元混沌轟炸腳本[cite: 3, 7]

```

### 圖一：系統總體架構與拓撲圖 (graph TD)

```mermaid
   graph TD
    subgraph Phase1_Ingress["[Phase 1: Ingress & Text Contract (文字入口與編碼防衛)]"]
        RawDoc["原始 AST / Markdown 白皮書規格流"]
        MojibakeFilter["Anti-Mojibake 字符清洗門禁<br/>(封殺 Windows-1252 破損字符 / UTF-8)"]
        BadgeFence["統帥雙簽名牌隔離閘門<br/>(保留寬度 68% / 淨空 >= 48px)"]
    end

    subgraph Phase2_Staging["[Phase 2: Staging & Space Balancing (空間約束與顯存哨兵)]"]
        KP_DAG["Knuth-Plass 全域斷行動態規劃<br/>(Box + Glue + Penalty 最低 Demerits)"]
        VRAM_Guard["顯存水位哨兵 (VRAMGuard <= 50.0 GiB)"]
        FlexBalancer["Flex Space Balancing 空間補償器<br/>(垂直內容覆蓋率鎖死 >= 78.0%)"]
    end

    subgraph Phase3_Compute["[Phase 3: Compute & Vector Drawing (向量圖形與排印算子)]"]
        MicroShaper["HarfBuzz / OpenType 微觀整形<br/>(中西混排 1/4 空白 / tnum 等寬數字)"]
        HangingIndent["懸掛標點與清單負縮排<br/>(padding 1.8em / text-indent -1.8em)"]
        VectorCanvas["ReportLab 純向量畫布引擎<br/>(A4 / 16:9 出版雙模 / 1000% 放大零毛邊)"]
    end

    subgraph Phase4_Governance["[Phase 4: Governance & ZDR Audit (實體封印與記憶體銷毀)]"]
        DualSignSeal["統帥 ✕ 秘書雙簽數位鋼印<br/>(HMAC-SHA256 存證)"]
        ZDR_Purge["ZDR 物理記憶體置零<br/>(bytearray 0xAA -> 0x00 / 0.00MB 殘留)"]
        MasterPDF["輸出終端：出版級 A4 / 16:9 向量天卷 PDF<br/>(G:\我的雲端硬碟\AI產出成品總庫\)"]
    end

    RawDoc --> MojibakeFilter
    MojibakeFilter --> BadgeFence
    BadgeFence --> KP_DAG
    KP_DAG --> FlexBalancer
    VRAM_Guard -.->|顯存超載熔斷| FlexBalancer
    FlexBalancer --> MicroShaper
    MicroShaper --> HangingIndent
    HangingIndent --> VectorCanvas
    VectorCanvas --> DualSignSeal
    DualSignSeal --> ZDR_Purge
    ZDR_Purge --> MasterPDF

    
```

### 圖二：全生命週期時序互動流向圖 (sequenceDiagram)

```mermaid
   sequenceDiagram
    autonumber
    actor Caller as 呼叫端 / 業務工單
    participant Ingress as Phase 1 入口安檢門禁
    participant Breaker as Phase 2 Knuth-Plass 動態規劃斷行
    participant Balancer as Phase 2 Flex 垂直覆蓋率平衡器
    participant Shaper as Phase 3 微觀字形整形核心
    participant Renderer as Phase 3 純向量繪製引擎
    participant Governance as Phase 4 ZDR 治理與數位鋼印

    Caller->>Ingress: 1. 提交排版文字串流與排版樣式 Token
    Ingress->>Ingress: 2. 執行 Anti-Mojibake 消毒與名牌安全邊界隔離 (>= 48px)
    Ingress->>Breaker: 3. 傳遞 Box-Glue-Penalty 序列
    
    Breaker->>Breaker: 4. 動態規劃求解全域最小 Demerits (tolerance <= 2.0)
    Breaker->>Balancer: 5. 移交分行幾何尺寸與總段落高度
    
    alt 垂直覆蓋率 >= 78.0% (合規大器滿版)
        Balancer->>Shaper: 6A. 標稱比例直接放行
    else 垂直覆蓋率 < 78.0% (偵測到底部死黑開天窗)
        Balancer->>Balancer: 6B. 觸發 Flex Space Balancing (等比延展卡片與網格間距)
        Balancer->>Shaper: 6C. 移交拉展補償後之版面幾何
    end

    Shaper->>Shaper: 7. 注入 OpenType 等寬數值 (tnum, zero) 與 CJK 禁則
    Shaper->>Renderer: 8. 派發向量繪製指令 (A4 / 16:9 雙模)
    Renderer->>Renderer: 9. 幾何路徑動態渲染 (放大 1000% 零毛邊)
    
    Renderer->>Governance: 10. 移交編譯二進位資料串流
    Governance->>Governance: 11. 執行 bytearray 原地置零 (0xAA -> 0x00) 與 GC 回收
    Governance->>Governance: 12. 簽發 HMAC-SHA256 雙簽防偽鋼印 (assert residual == 0.00MB)
    Governance-->>Caller: 13. 落盤出版級向量 PDF 並回傳 PG-RECEIPT 審計回執

```

### 圖三：動態排版密度與防爆狀態轉移圖 (stateDiagram-v2)

```mermaid
   stateDiagram-v2
    [*] --> STANDBY: 排版微內核就緒 / 字型緩衝初始化
    STANDBY --> INGRESS_VALIDATE: 接收排版任務與原始文字流
    
    INGRESS_VALIDATE --> BREAKING_OPTIMIZE: 字符純淨驗證通過 (無 Mojibake)
    INGRESS_VALIDATE --> REJECT_ABORT: 偵測到轉碼破損字元 (立即攔截清洗)

    BREAKING_OPTIMIZE --> GEOMETRY_EVAL: Knuth-Plass 全域最優解收斂 (r <= 2.0)
    BREAKING_OPTIMIZE --> CIRCUIT_BREAKER: 寬度極限溢出 (Overfull box 無法消除)

    GEOMETRY_EVAL --> NOMINAL_SHAPING: 垂直覆蓋率 >= 78.0% 且 銘牌淨空 >= 48px
    GEOMETRY_EVAL --> FLEX_DAMPING: 垂直覆蓋率 < 78.0% (底部死黑開天窗)

    state NOMINAL_SHAPING {
        [*] --> MicroTypeInject: 注入 tnum/zero 與中西混排 1/4 空白
        MicroTypeInject --> PureVectorDraw: 1.0x 標稱樣式滿版純向量繪製
    }

    state FLEX_DAMPING {
        [*] --> ComputeDeficit: 測算與 78.0% 之高度落差
        ComputeDeficit --> ExpandSpacers: 自適應等比拉展卡片、表格與行距
    }

    FLEX_DAMPING --> NOMINAL_SHAPING: 空間延展達標放行

    state CIRCUIT_BREAKER {
        [*] --> ForceHyphenate: 強制斷詞連字號介入
        ForceHyphenate --> AdaptiveFontSize: 字體自適應降階縮小 (下限 10.5pt)
    }

    CIRCUIT_BREAKER --> NOMINAL_SHAPING: 溢出消除安全放行

    NOMINAL_SHAPING --> ZDR_GOVERNANCE: 向量畫布渲染完成

    state ZDR_GOVERNANCE {
        [*] --> InPlaceWipe: bytearray 雙程物理置零 (0xAA -> 0x00)
        InPlaceWipe --> AssertZero: 斷言 weakref is None 且殘留 0.00MB
        AssertZero --> SignWORMStamp: 簽署 HMAC-SHA256 雙簽防篡改鋼印
    }

    ZDR_GOVERNANCE --> STANDBY: 資源完全釋放 / 回歸待命

```

### 圖四：版面安全邊界、字體階梯與防禦隔離圖 (graph LR)

```mermaid
   graph LR
    subgraph Typography_Boundaries["[版面幾何與字體安全門禁]"]
        TB1["垂直內容覆蓋率: >= 78.0% (杜絕下半部死黑開天窗)"]
        TB2["版面安全邊界: 上下 10~12mm / 左右 15mm 呼吸留白"]
        TB3["字體階梯標準: 大標 >= 24pt / 正文 10.5~12pt / 註解 >= 9pt"]
        TB4["統帥雙簽銘牌隔離區: 右上角 >= 48px 安全淨空 (嚴禁吃字)"]
    end

    subgraph Color_Encoding_Boundaries["[色彩與字元純淨度門禁]"]
        CB1["字符安全門禁: 嚴禁 'ð', 'ï', '\ufffd' 等轉碼亂碼"]
        CB2["色彩校準: 石墨深灰 (#2D3748) 替代純死黑 (#000000)"]
        CB3["科技背板規約: 深藍黑 (#0B0F19) ✕ 向量微光圓角卡片"]
        CB4["數字等寬特性: font-feature 'tnum' 1, 'zero' 1 絕對齊平"]
    end

    subgraph Defense_Actions["[防禦處置動作]"]
        DA1["Flex Space 自適應等比撐滿補償"]
        DA2["全域 UTF-8 語意清洗與符號向量化"]
        DA3["ZDR 雙程物理覆寫 (0.00MB 殘留審計)"]
        DA4["落盤 G:\我的雲端硬碟\AI產出成品總庫\"]
    end

    TB1 --> DA1
    TB2 --> DA1
    TB3 --> DA1
    TB4 --> DA1
    CB1 --> DA2
    CB2 --> DA1
    CB3 --> DA1
    CB4 --> DA1
    DA1 --> DA3
    DA2 --> DA3
    DA3 --> DA4

```
---

### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 核心監控指標與合約變數 | 正常出版規格 (Nominal Spec) | 臨界超標門檻 (Critical Limit) | 自動防禦處置動作 (Action) | Fallback 逃生路徑 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress**<br/>字符編碼與銘牌驗證 | **轉碼亂碼字元出現率**<br/>(`mojibake_error_count`) | 0 次 (純淨 UTF-8 / 英文) | **>= 1 次**<br/>(出現 "ð", "ï", "\ufffd") | 立即攔截並啟動全域語意清洗，特殊符號轉為純文字或向量路徑。 | 丟棄污染字元，退避重傳 |
| **Phase 1: Ingress**<br/>統帥銘牌安全防護 | **銘牌與相鄰物件間距**<br/>(`badge_safe_margin_px`) | >= 48.0 px | **< 48.0 px**<br/>(發生視覺重疊碰撞) | 強制鎖定右上角專屬安全區，下壓副標題與正文起始坐標。 | 自動換行並追加 20px 隔欄 |
| **Phase 2: Staging**<br/>版面空間與密度平衡 | **垂直內容覆蓋率指標**<br/>(`vertical_coverage_ratio`) | >= 78.0% (大器滿版) | **< 78.0%**<br/>(下半部死黑開天窗) | 啟用 Flex Space Balancing，自動等比延展卡片與圖表間距撐滿畫布。 | 自動追加數據對照指標卡 |
| **Phase 2: Staging**<br/>全域斷行收斂計算 | **調整比率與不良度**<br/>(`adjustment_ratio_r`) | -0.5 <= r <= 1.0 (流暢自然) | **r < -1.0 (溢出) 或 r > 2.0 (稀疏)** | 啟用單詞連字號斷詞 (Hyphenation) 並回溯 DAG 最優解。 | 觸發文字自適應縮放 (最低 10.5pt) |
| **Phase 2: Staging**<br/>顯存與工作記憶體 | **頁面緩衝記憶體佔用**<br/>(`pdf_buffer_ram_gb`) | <= 4.0 GiB | **>= 8.0 GiB (軟) / 50.0 GiB (硬)** | 凍結新增頁面物件，強制回收已渲染頁面之弱引用快取。 | 降級為分頁流式單頁寫入 |
| **Phase 3: Compute**<br/>字體與排版防溢出 | **文字外框溢出度**<br/>(`text_overflow_px`) | 0.0 px (完全內縮居中) | **> 0.0 px**<br/>(文字衝出外框或截斷) | 啟動字體自適應降階縮小（最低 10.5pt）並啟用智能空格折行。 | 強制截斷換行並標註省略號 |
| **Phase 4: Governance**<br/>物理銷毀與收執存證 | **記憶體物理殘留量**<br/>(`zdr_buffer_residual`) | 0.00 MB (assert is None) | **> 0.00 MB 或強引用未釋放** | 執行 bytearray 原地置零 (0xAA -> 0x00) 並強制 gc.collect()。 | 拋出硬中斷阻斷出片歸檔 |