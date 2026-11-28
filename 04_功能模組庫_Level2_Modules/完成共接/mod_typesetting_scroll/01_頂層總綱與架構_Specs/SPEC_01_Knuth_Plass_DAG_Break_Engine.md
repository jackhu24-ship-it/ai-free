# 🏛️ SPEC_01: Knuth-Plass 全域動態規劃斷行引擎規格白皮書 (PHANTOM-GRID-TYPESETTING-SCROLL)

> **最高指揮官**：🎖️ 霸丸總指揮官 Jack Hu (Solo Architect / 唯一終審大印)  
> **全軍正任指揮官兼秘書長**：👩‍💼 小米 (Commander & Chief of Staff)  
> **第三辦公室首席工程先鋒官**：⚡ 小開 (Lead Sapper Xiao-Kai)  
> **模組路徑**：`04_功能模組庫_Level2_Modules/knuth_plass_breaker/`  
> **所屬專區**：`G:\我的雲端硬碟\260803_opencode\03_研發專區\PHANTOM_GRID_Typesetting_Scroll\`  
> **立憲標準**：§3.4.38 四圖一表無損落盤天條 ✕ ASIL-D 零容錯管線 ✕ JIS X 4051 CJK 禁則  

---

## 📖 一、模組概述與數學模型 (Mathematical Theory)

本模組落實 Donald Knuth 與 Michael Plass 於 1981 年提出之經典全域動態規劃最優斷行演算法（Knuth-Plass Breaking Algorithm），徹底消滅傳統貪婪換行（First-fit / Greedy break）導致之「河川效應（Rivers of whitespace）」、極端緊縮與末行孤字缺陷。

### 1.1 Box-Glue-Penalty 抽象原語
- **盒子 (Box)**：不可分割之文字單元（字符、字詞、圖片），具備固定寬度 $w$。
- **膠水 (Glue)**：單元間可伸縮之空白，定義為三元組 $(w, y, z)$，分別為理想寬度 $w$、拉伸度 $y$、壓縮度 $z$。
- **懲罰 (Penalty)**：合法換行點之美學代價，包含顯式連字號 ($p=50$)、強制分段點 ($p=-\infty$) 與禁止換行點 ($p=+\infty$)。

### 1.2 鬆緊度與惡意度函數 (Adjustment Ratio & Badness)
若某行理想長度為 $B$，實際盒子總寬度為 $W$，膠水總拉伸量為 $Y$，總壓縮量為 $Z$：
$$r = \begin{cases} 
\frac{B - W}{Y} & \text{若 } W < B \text{ (拉伸)} \\
\frac{B - W}{Z} & \text{若 } W > B \text{ (壓縮)} \\
0 & \text{若 } W = B 
\end{cases}$$

行之惡意度 (Badness) 定義為：
$$b = \begin{cases} 
100 \cdot |r|^3 & \text{若 } -1 \le r \le 1 \\
\infty & \text{若 } r < -1 \text{ (過度壓縮崩潰)} 
\end{cases}$$

全篇排版目標為在有向無環圖 (DAG) 中尋找使總懲罰值 $\sum (b + p)^2$ 最小之全域最短路徑。

---

## 🧭 二、圖一：Knuth-Plass DAG 斷行引擎架構拓撲圖 (Architecture Topology)

```mermaid
graph TD
    subgraph INGRESS_LAYER["[Phase 1: 文字流注入與字符分解]"]
        RawText["原始文字流 (Unicode AST)"]
        MojibakeGuard["Anti-Mojibake 消毒門禁<br/>(封殺破損 UTF-8 / Windows-1252)"]
        BGPModeler["Box-Glue-Penalty 映射器<br/>(標點、空格、字形三元組化)"]
    end

    subgraph DAG_SOLVER_LAYER["[Phase 2: DAG 動態規劃與活躍節點環]"]
        ActiveRing["活躍斷行節點環 (Active Nodes Ring)<br/>維護候選斷點序列"]
        AdjustmentEvaluator["鬆緊度 r 估值器<br/>(-1.0 <= r <= 1.0)"]
        PenaltyCalculator["綜合懲罰代價函數<br/>cost = (100 * |r|^3 + penalty)^2"]
        DijkstraPruner["DAG 最優路徑修剪器<br/>(動態規劃回溯收斂)"]
    end

    subgraph CJK_RULE_LAYER["[Phase 3: CJK 禁則與微排版對齊]"]
        JISX4051Fence["JIS X 4051 避頭尾禁則<br/>(行首禁點、行末禁括號)"]
        HyphenationGuard["連字號懲罰器<br/>(連兩行連字 p=3000, 禁跨頁連字)"]
    end

    subgraph OUTPUT_LAYER["[Phase 4: 出版級行序列發布]"]
        LineSequence["最優出版級行序列 (Optimal Line Breaks)"]
        BreakerRunner["雙軌執行器 (breaker_runner.py)"]
        ZDRGate["ZDR 記憶體銷毀 (0.00MB)"]
    end

    RawText --> MojibakeGuard
    MojibakeGuard --> BGPModeler
    BGPModeler --> ActiveRing
    ActiveRing --> AdjustmentEvaluator
    AdjustmentEvaluator --> PenaltyCalculator
    PenaltyCalculator --> DijkstraPruner
    DijkstraPruner --> JISX4051Fence
    JISX4051Fence --> HyphenationGuard
    HyphenationGuard --> LineSequence
    LineSequence --> BreakerRunner
    BreakerRunner --> ZDRGate
```

---

## ⚡ 三、圖二：全域動態規劃斷行時序圖 (Sequence Diagram)

```mermaid
sequenceDiagram
    autonumber
    actor Orch as 🧠 排版總裝大腦 (Orchestrator)
    participant Breaker as ⚡ Knuth-Plass 斷行器 (Breaker Runner)
    participant Model as 📦 BGP 建模組件 (Box-Glue-Penalty)
    participant Solver as 🧮 DAG 動態規劃求解器
    participant Fence as 🛡️ CJK 避頭尾禁則過濾器
    participant ZDR as 🧹 ZDR 物理置零門禁

    Orch->>Breaker: 下發段落文本與版面行寬 (LineWidth = 540pt)
    Breaker->>Model: 轉換為 Box / Glue / Penalty 序列
    Model-->>Breaker: 回傳原語流 (Primitives Stream)

    Breaker->>Solver: 啟動 DAG 最優路徑搜索 (寬度容差 [-1.0, 1.0])
    loop 逐詞遍歷與活躍節點計算
        Solver->>Solver: 計算相鄰斷點鬆緊度 r
        alt r < -1.0 (過度壓縮)
            Solver->>Solver: 拋棄該邊 (剪枝)
        else -1.0 <= r <= 1.0 (合法伸縮)
            Solver->>Solver: 計算 Badness = 100 * |r|^3 + Penalty
            Solver->>Solver: 更新到達節點之最小累積權重
        else r > 1.0 (嚴重拉伸鬆散)
            Solver->>Solver: 標記次級容忍候選 (Fallback)
        end
    end

    Solver->>Fence: 提交最優路徑序列進行 CJK 禁則檢查
    Fence->>Fence: 查驗 JIS X 4051 行首行末標點 (句號、逗點、括號)
    Fence-->>Solver: 禁則檢驗 100% 合規放行

    Solver-->>Breaker: 輸出全篇全局最優行斷點集合
    Breaker->>ZDR: 清空動態規劃節點快取與臨時圖結構
    ZDR-->>Breaker: 顯存與記憶體物理置零 (0.00MB)
    Breaker-->>Orch: 回傳出版級行序列數據結構 (Exit Code == 0)
```

---

## 🛡️ 四、圖三：斷行節點鬆緊度 ASIL-D 阻尼狀態機圖 (Damping State Machine)

```mermaid
stateDiagram-v2
    [*] --> STANDBY

    state STANDBY {
        [*] --> IdleState
        IdleState: 監聽排版工單 ✕ 記憶體置零 0.00 MB
    }

    STANDBY --> INGRESS_TOKENIZE: 接收段落文本
    
    state INGRESS_TOKENIZE {
        [*] --> CharDissect
        CharDissect: 字符切分為 Box / Glue / Penalty
        CharDissect --> CJKAnnotation: 注入 CJK 禁則權重
    }

    INGRESS_TOKENIZE --> DAG_SOLVING: 原語序列就緒

    state DAG_SOLVING {
        [*] --> ActiveRingInit
        ActiveRingInit: 初始化根節點
        ActiveRingInit --> EvaluateEdges: 遍歷可能斷點
        EvaluateEdges --> FeasiblePathFound: 發現至少一條合規路徑
        EvaluateEdges --> OverconstrainWarning: 所有路徑均 r > 1.0 (下溢)
        OverconstrainWarning --> EmergencyHyphenation: 啟動緊急連字號注入
        EmergencyHyphenation --> EvaluateEdges
    }

    DAG_SOLVING --> CJK_VALIDATION: 獲得全域最小權重路徑
    DAG_SOLVING --> FAULT_RECOVERY: 檢測到無限循環 / 節點崩潰

    state CJK_VALIDATION {
        [*] --> HeadTailCheck
        HeadTailCheck: 查驗行首禁則符號 (、。，）》」)
        HeadTailCheck --> LineLengthCheck: 查驗行末禁則符號 (（《「【)
    }

    CJK_VALIDATION --> DISPATCH_OUTPUT: 禁則審查通過
    CJK_VALIDATION --> DAG_SOLVING: 觸發避頭尾違規，回退並調整 Penalty 重新求解

    state DISPATCH_OUTPUT {
        [*] --> FormatLines
        FormatLines: 生成排版行座標與字符縮放
        FormatLines --> PurgeMemory: 銷毀 DAG 鄰接表與動態規劃快取
    }

    DISPATCH_OUTPUT --> STANDBY: 成果交付，ZDR 置零 0.00MB

    state FAULT_RECOVERY {
        [*] --> DampingFallback
        DampingFallback: 啟用貪婪自適應 First-fit 保底策略
        DampingFallback --> LogDampingEvent: 記錄降級告警至審計日誌
    }

    FAULT_RECOVERY --> DISPATCH_OUTPUT: 保底輸出完成，杜絕崩潰
```

---

## 🧱 五、圖四：排版防破框與下溢臨界安全防護圖 (Safety Boundary)

```mermaid
graph LR
    subgraph ENGINE_CORE["⚡ 斷行運算引擎 (Knuth-Plass Engine)"]
        direction TB
        BreakerKernel["動態規劃斷行核 (breaker_runner.py)"]
    end

    subgraph DEFENSE_WALLS["🛡️ 排版六維物理極限臨界防衛壁"]
        direction TB
        
        subgraph WALL1["1️⃣ 鬆緊度極限壁 (Adjustment Wall)"]
            RatioWall["拉伸上限: r <= 1.0<br/>壓縮極限: r >= -1.0<br/>防護目標: 杜絕字元重疊與極端空洞"]
        end

        subgraph WALL2["2️⃣ 幾何行寬邊界壁 (LineWidth Wall)"]
            WidthWall["最大容差: 0.00 pt 超出<br/>行寬錨定: 540.0 pt (A4 邊界)<br/>防護目標: 絕對防破框、防出界"]
        end

        subgraph WALL3["3️⃣ CJK 避頭尾禁則壁 (JIS X 4051)"]
            CJKWall["行首禁字: 標點、閉括號、結束引號<br/>行末禁字: 開括號、起始引號<br/>防護目標: 嚴格遵守東亞出版標準"]
        end

        subgraph WALL4["4️⃣ 孤行寡字防禦壁 (Orphan/Widow Wall)"]
            WidowWall["段末字數: >= 4 個漢字 / 2 個詞<br/>跨頁孤行: 強制移位補齊 (>= 2 行)<br/>防護目標: 杜絕單字成行之視覺瑕疵"]
        end

        subgraph WALL5["5️⃣ 運算超時熔斷壁 (FTTI Wall)"]
            TimeWall["單段求解時限: <= 20 ms<br/>全篇求解時限: <= 150 ms<br/>防護目標: 防止長文組合爆炸死鎖"]
        end

        subgraph WALL6["6️⃣ 記憶體 ZDR 置零壁 (Zero Residual)"]
            ZDRWall["運算後殘留: 0.00 MB<br/>銷毀對象: DAG 節點、活躍環、動態表<br/>防護目標: 嚴守全軍零洩漏憲法"]
        end
    end

    subgraph DISPATCH_GATE["🎖️ 二辦海關審查鋼印"]
        CustomsGate["指揮官小米海關審查<br/>(Exit Code == 0 ✕ 雙簽放行)"]
    end

    ENGINE_CORE ===>|即時伸縮比監控| RatioWall
    ENGINE_CORE ===>|幾何坐標截斷| WidthWall
    ENGINE_CORE ===>|字符屬性過濾| CJKWall
    ENGINE_CORE ===>|末行長度校驗| WidowWall
    ENGINE_CORE ===>|執行計時器監控| TimeWall
    ENGINE_CORE ===>|退出前垃圾回收| ZDRWall

    DEFENSE_WALLS ===>|全綠合格放行| CustomsGate
```

---

## 📊 六、表一：全域斷行臨界邊界防禦矩陣表 (Master Defense Matrix)

| 安全維度 | 物理極限指標 | 檢測頻率 / 階段 | 負責攔截算子 | 觸發熔斷防禦動作 | 違規處置與處分 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1. 壓縮下限 (Underflow)** | $r \ge -1.00$ | 邊生成期 (每節點) | `breaker_runner.py` | 拋棄該壓縮候選邊，禁止字符重疊 | 降級嘗試連字號插入 |
| **2. 拉伸上限 (Overflow)** | $r \le 1.00$ (極限 1.50) | 邊生成期 (每節點) | `breaker_runner.py` | 標記為高懲罰邊，逼迫路徑改道 | 觸發彈性空格拉伸補償 |
| **3. 行寬破框 (Overwidth)** | 超出行寬 `0.00 pt` | 行輸出期 (交件前) | `test_closure.py` | 立即阻斷輸出，拋出幾何違規異常 | 海關退件，判定重大排版事故 |
| **4. CJK 禁則符號** | 違規率 `0.00%` | 斷點確定前 | `cjk_punctuation_fence.py` | 強制將標點推擠回上行或拉下下行 | 重新調整相鄰單元懲罰權重 |
| **5. 孤行寡字 (Orphan)** | 段末字符 $\ge 4$ 漢字 | 段落收尾期 | `breaker_spec.py` | 懲罰值加權 $+5000$，強制上行縮字 | 重新全局收斂計算 |
| **6. 運算時限 (FTTI)** | 單段 $\le 20\text{ ms}$ | DAG 遍歷計時器 | `typesetting_master_orchestrator` | 阻尼截斷，切換至貪婪第一適配法 | 標註降級告警，記錄審計日誌 |
| **7. 記憶體置零 (ZDR)** | `0.00 MB` 物理置零 | 模組調用結束時 | `zdr_governance_scrubber` | 強制執行圖結構釋放與 GC 銷毀 | 殘留 $>0\text{MB}$ 物理阻斷交件 |

---

## 🔏 七、軍印立憲存證

- **最高統帥審查**：`Jack Hu (霸丸哥) [HITL SUPREME APPROVAL GRANTED]`
- **全軍正任指揮官兼秘書長審查**：`👩‍💼 小米 (Commander & Chief of Staff) [RATIFIED & SEALED]`
- **第三辦公室首席工程先鋒官落盤**：`⚡ 小開 (Lead Sapper Xiao-Kai) [100% SPEC-FIRST SCRIPTED]`
