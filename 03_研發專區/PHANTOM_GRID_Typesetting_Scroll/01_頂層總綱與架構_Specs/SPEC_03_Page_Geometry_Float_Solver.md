# 🏛️ SPEC_03: 頁面幾何浮動求解器與垂直基線網格引擎規格白皮書 (PHANTOM-GRID-TYPESETTING-SCROLL)

> **最高指揮官**：🎖️ 霸丸總指揮官 Jack Hu (Solo Architect / 唯一終審大印)  
> **全軍正任指揮官兼秘書長**：👩‍💼 小米 (Commander & Chief of Staff)  
> **第三辦公室首席工程先鋒官**：⚡ 小開 (Lead Sapper Xiao-Kai)  
> **模組路徑**：`04_功能模組庫_Level2_Modules/page_geometry_float_solver/`  
> **所屬專區**：`G:\我的雲端硬碟\260803_opencode\03_研發專區\PHANTOM_GRID_Typesetting_Scroll\`  
> **立憲標準**：§3.4.38 四圖一表無損落盤天條 ✕ 垂直覆蓋率 >= 78.0% ✕ 基線網格剛性吸附  

---

## 📖 一、模組概述與幾何流體理論 (Geometry & Float Theory)

宏觀版面幾何（Macro-page Geometry）主宰整份出版卷軸之結構骨相。本模組負責多欄動態流體佈局、多媒體浮動塊避讓、垂直基線網格剛性吸附與孤行寡行（Orphan / Widow）懲罰調諧：

### 1.1 垂直基線網格剛性吸附 (Baseline Grid Adsorption)
為杜絕多欄或圖文並茂時文字基線高低參差之視覺混亂，全篇設定固定基線網格步長（標稱 $h_{\text{grid}} = 14.0\text{ pt}$）。所有段落標題、正文、圖片底邊與表格，其 $y$ 座標必須向上或向下取整吸附至最近之網格線：
$$y_{\text{adsorbed}} = \operatorname{round}\left(\frac{y}{h_{\text{grid}}}\right) \times h_{\text{grid}}$$

### 1.2 垂直覆蓋率剛性合約 ($\text{Coverage} \ge 78.0\%$)
依據 §3.3 視覺幾何天條，出版級頁面嚴禁下半部大面積死白空洞。版面有效內容高度 $H_{\text{content}}$ 與版芯可用高度 $H_{\text{body}}$ 之比值必須嚴格滿足：
$$\text{Coverage Ratio} = \frac{\sum H_{\text{content}}}{H_{\text{body}}} \ge 78.0\%$$
若初始排版覆蓋率不足 $78.0\%$，自動啟動垂直空間彈性平衡大腦（`flex_space_balancer`），微調段間距與行距補償，杜絕版面空洞。

### 1.3 孤行寡行抑制 (Orphan & Widow Suppression)
- **孤行 (Orphan)**：段落第一行單獨落在頁面底部。處罰加權 $+10,000$，強制推移至次頁。
- **寡行 (Widow)**：段落最後一行單獨落在頁面頂部。處罰加權 $+10,000$，強制向前一頁借行，確保次頁開頭至少包含 2 行文字。

---

## 🧭 二、圖一：頁面幾何浮動求解器架構拓撲圖 (Architecture Topology)

```mermaid
graph TD
    subgraph INGRESS_PAGE_FLOW["[Phase 1: 排版行流與浮動塊注入]"]
        LineStream["出版級排版行序列 (from SPEC_01)"]
        FloatStream["圖表/銘牌浮動塊 (Floats & Badges)"]
        GridConfig["基線網格設定 (Grid Step = 14.0 pt)"]
    end

    subgraph GEOMETRY_SOLVER["[Phase 2: 幾何約束求解與欄位流體排布]"]
        ColumnPartitioner["多欄分割器 (單欄 / 雙欄 / 跨欄流動)"]
        FloatAvoidance["浮動塊障礙避讓演算法 (AABB 包圍盒碰撞)"]
        GridAligner["垂直基線網格剛性吸附器 (y = k * 14pt)"]
    end

    subgraph COVERAGE_BALANCER["[Phase 3: 覆蓋率調諧與孤行寡行抑制]"]
        WidowOrphanFence["孤行寡行防護門禁 (>= 2 行連續性)"]
        CoverageAssessor["垂直覆蓋率評估器 (目標 >= 78.0%)"]
        FlexSpaceExpander["段間距與行間彈性伸展補償"]
    end

    subgraph PAGINATED_OUTPUT["[Phase 4: 出版級頁面坐標輸出]"]
        PagePlates["多頁裝配底板 (Paginated Layout Blocks)"]
        GeometryRunner["雙軌執行器 (geometry_runner.py)"]
        ZDRScrubber["ZDR 記憶體物理置零 (0.00MB)"]
    end

    LineStream --> ColumnPartitioner
    FloatStream --> FloatAvoidance
    GridConfig --> GridAligner
    ColumnPartitioner --> FloatAvoidance
    FloatAvoidance --> GridAligner
    GridAligner --> WidowOrphanFence
    WidowOrphanFence --> CoverageAssessor
    CoverageAssessor --> FlexSpaceExpander
    FlexSpaceExpander --> PagePlates
    PagePlates --> GeometryRunner
    GeometryRunner --> ZDRScrubber
```

---

## ⚡ 三、圖二：多欄佈局與基線吸附時序圖 (Sequence Diagram)

```mermaid
sequenceDiagram
    autonumber
    actor Orch as 🧠 總裝大腦 (Orchestrator)
    participant Solver as ⚡ 幾何求解器 (Geometry Runner)
    participant Grid as 📏 基線網格吸附器
    participant Fence as 🛡️ 孤行寡行抑制門禁
    participant Balancer as ⚖️ 覆蓋率彈性調諧大腦
    participant ZDR as 🧹 ZDR 物理置零門禁

    Orch->>Solver: 下發斷行序列與頁面尺寸 (A4: 595.27 x 841.89 pt)
    Solver->>Solver: 計算頁邊距 (Top=54pt, Bottom=54pt, Left=54pt, Right=54pt)
    Solver->>Solver: 版芯可用寬度 = 487.27 pt, 可用高度 = 733.89 pt

    loop 逐行座標定位與基線吸附
        Solver->>Grid: 傳入原始累積行 y 座標
        Grid->>Grid: 剛性對齊 y = round(y / 14pt) * 14pt
        Grid-->>Solver: 回傳吸附後 y 座標
    end

    Solver->>Fence: 檢查分頁邊界段落截斷狀態
    alt 發現段落首行落在頁末 (Orphan)
        Fence->>Solver: 判定孤行違規，整段推遲至次頁排布
    else 發現段落末行落於次頁首行 (Widow)
        Fence->>Solver: 判定寡行違規，前頁壓縮 1 行轉移至次頁
    else 通過連續性檢查
        Fence-->>Solver: 孤行寡行檢驗 100% 合規放行
    end

    Solver->>Balancer: 計算當前頁面垂直覆蓋率
    alt 覆蓋率 < 78.0%
        Balancer->>Balancer: 啟動彈性空間展開，微調段間距補齊下半部
        Balancer-->>Solver: 覆蓋率達標 (>= 78.0%)
    else 覆蓋率 >= 78.0%
        Balancer-->>Solver: 標稱滿版達標放行
    end

    Solver->>ZDR: 清空幾何網格快取與中間座標陣列
    ZDR-->>Solver: 記憶體物理置零 (0.00MB)
    Solver-->>Orch: 交付多頁幾何裝配區塊 (Exit Code == 0)
```

---

## 🛡️ 四、圖三：頁面幾何求解 ASIL-D 阻尼狀態機圖 (Damping State Machine)

```mermaid
stateDiagram-v2
    [*] --> STANDBY

    state STANDBY {
        [*] --> IdleState
        IdleState: 監聽分頁佈局工單 ✕ 記憶體置零 0.00 MB
    }

    STANDBY --> PARSE_PAGE_PARAMS: 接收分頁指令 (GeometryRequest)

    state PARSE_PAGE_PARAMS {
        [*] --> SetPageBounds
        SetPageBounds: 定義版芯尺寸 ✕ 欄數 (單欄/雙欄)
        SetPageBounds --> LoadFloatBlocks: 載入浮動圖片與雙簽銘牌保留區
    }

    PARSE_PAGE_PARAMS --> SOLVE_PAGE_LAYOUT: 參數就緒

    state SOLVE_PAGE_LAYOUT {
        [*] --> LinePlacement
        LinePlacement: 逐行吸附至 14pt 基線網格
        LinePlacement --> CollisionCheck: 碰撞檢測避開浮動區塊
        CollisionCheck --> PageBreakTrigger: 偵測頁面高度溢出
    }

    SOLVE_PAGE_LAYOUT --> POST_LAYOUT_AUDIT: 初步分頁完成
    SOLVE_PAGE_LAYOUT --> FALLBACK_DAMPING: 幾何計算死循環 / 浮動塊不可放置

    state POST_LAYOUT_AUDIT {
        [*] --> AuditWidows
        AuditWidows: 檢查孤行寡行 (Penalty加權)
        AuditWidows --> AuditCoverage: 檢查垂直覆蓋率是否 >= 78.0%
    }

    POST_LAYOUT_AUDIT --> EMIT_PAGES: 幾何合規通過
    POST_LAYOUT_AUDIT --> SOLVE_PAGE_LAYOUT: 覆蓋率不足或孤行違規，觸發彈性重排

    state FALLBACK_DAMPING {
        [*] --> ForceSingleColumn
        ForceSingleColumn: 降級為單欄線性流動排布
        ForceSingleColumn --> ClampFloats: 浮動塊強制按次序內聯流式放置
    }

    FALLBACK_DAMPING --> EMIT_PAGES: 降級保護輸出完成

    state EMIT_PAGES {
        [*] --> BuildPageBlocks
        BuildPageBlocks: 生成多頁絕對座標拓撲
        BuildPageBlocks --> ZDRPurge: 釋放網格緩衝區 (0.00MB)
    }

    EMIT_PAGES --> STANDBY: 成果交付，狀態回歸 STANDBY
```

---

## 🧱 五、圖四：版面幾何防破框與覆蓋率臨界防護圖 (Safety Boundary)

```mermaid
graph LR
    subgraph GEOMETRY_KERNEL["⚡ 幾何求解引擎 (Geometry Engine)"]
        direction TB
        SolverKernel["頁面幾何求解核 (geometry_runner.py)"]
    end

    subgraph DEFENSE_WALLS["🛡️ 版面幾何六維臨界安全防衛壁"]
        direction TB
        
        subgraph WALL1["1️⃣ 垂直覆蓋率剛性壁 (Coverage Wall)"]
            CoverageWall["覆蓋率下限: >= 78.0%<br/>目標標稱: 85.0% ~ 92.0%<br/>防護目標: 徹底消滅下半版面死白空洞"]
        end

        subgraph WALL2["2️⃣ 基線網格剛性壁 (Baseline Wall)"]
            BaselineWall["網格步長: 14.0 pt<br/>吸附偏差: 0.00 pt<br/>防護目標: 杜絕多欄基線不同步參差"]
        end

        subgraph WALL3["3️⃣ 邊距防破框壁 (Margin Wall)"]
            MarginWall["頁邊距: Top/Bottom/Left/Right >= 54pt<br/>超出容差: 0.00 pt<br/>防護目標: 保障印刷裁切安全邊界"]
        end

        subgraph WALL4["4️⃣ 孤行寡行免疫壁 (Widow/Orphan Wall)"]
            WidowWall["頁首頁尾連續行數: >= 2 行<br/>孤字成行: 嚴格禁止<br/>防護目標: 杜絕出版視覺瑕疵"]
        end

        subgraph WALL5["5️⃣ 運算延遲熔斷壁 (FTTI Wall)"]
            TimeWall["單頁求解時限: <= 15 ms<br/>全書佈局時限: <= 100 ms<br/>防護目標: 保障萬頁極速編譯不卡死"]
        end

        subgraph WALL6["6️⃣ 記憶體 ZDR 置零壁 (Zero Residual)"]
            ZDRWall["幾何快取殘留: 0.00 MB<br/>銷毀對象: 網格樹、碰撞包圍盒、臨時頁塊<br/>防護目標: 嚴守全軍零內存殘留憲法"]
        end
    end

    subgraph CUSTOMS_GATE["🎖️ 二辦海關審查鋼印"]
        StampGate["指揮官小米海關審查<br/>(Exit Code == 0 ✕ 雙簽放行)"]
    end

    GEOMETRY_KERNEL ===>|垂直高度積分計算| CoverageWall
    GEOMETRY_KERNEL ===>|座標網格整數化| BaselineWall
    GEOMETRY_KERNEL ===>|版芯包圍盒邊界檢驗| MarginWall
    GEOMETRY_KERNEL ===>|跨頁行數約束校驗| WidowWall
    GEOMETRY_KERNEL ===>|遍歷計時器監控| TimeWall
    GEOMETRY_KERNEL ===>|完成後即時清理| ZDRWall

    DEFENSE_WALLS ===>|全綠合格放行| StampGate
```

---

## 📊 六、表一：版面幾何求解臨界邊界防禦矩陣表 (Master Defense Matrix)

| 安全維度 | 物理極限指標 | 檢測頻率 / 階段 | 負責攔截算子 | 觸發熔斷防禦動作 | 違規處置與處分 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1. 垂直覆蓋率 (Coverage)** | 嚴格 $\ge 78.0\%$ | 分頁確定期 (每頁) | `flex_space_balancer.py` | 自動拉伸彈性段距與行距補足空洞 | 覆蓋率 $<78\%$ 判定為排版殘廢，打回重算 |
| **2. 基線網格偏差** | 誤差 `0.00 pt` | 每一行定位時 | `baseline_grid_aligner.py` | 強制向下取整吸附至 $k \times 14\text{ pt}$ 網格 | 檢測到偏離網格直接判定幾何破壞 |
| **3. 版面防破框 (Margins)** | 邊距超出 `0.00 pt` | 頁面輸出前 | `test_closure.py` | 立即阻斷輸出，強制縮放或分欄截斷 | 發生出界破框記重大事故 |
| **4. 孤行寡行 (Widows)** | 連續行數 $\ge 2$ 行 | 跨頁斷點生成時 | `geometry_spec.py` | 處罰代價加權 $+10,000$，強制借行移位 | 嚴禁單行孤立於頁頂或頁底 |
| **5. 浮動塊重疊 (Collisions)**| 碰撞面積 `0.00 pt²` | 浮動定位期 | `geometry_runner.py` | AABB 包圍盒剛性推擠，向下順延佈局 | 檢測到重疊強制觸發安全阻尼 |
| **6. 求解延遲 (FTTI)** | 單頁 $\le 15\text{ ms}$ | 佈局循環計時器 | `typesetting_master_orchestrator` | 阻尼旁路，切換為單欄線性流動 | 記錄降級告警至審計存證 |
| **7. 記憶體置零 (ZDR)** | `0.00 MB` 物理置零 | 分頁完成退出時 | `zdr_governance_scrubber` | 物理清空幾何計算樹與快取變量 | 殘留 $>0\text{MB}$ 拒絕核發放行憑證 |

---

## 🔏 七、軍印立憲存證

- **最高統帥審查**：`Jack Hu (霸丸哥) [HITL SUPREME APPROVAL GRANTED]`
- **全軍正任指揮官兼秘書長審查**：`👩‍💼 小米 (Commander & Chief of Staff) [RATIFIED & SEALED]`
- **第三辦公室首席工程先鋒官落盤**：`⚡ 小開 (Lead Sapper Xiao-Kai) [100% SPEC-FIRST SCRIPTED]`
