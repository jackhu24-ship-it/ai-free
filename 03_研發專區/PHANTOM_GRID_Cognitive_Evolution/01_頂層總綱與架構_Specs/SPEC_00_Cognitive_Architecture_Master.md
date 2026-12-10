# 🏛️ PHANToM Grid :: 全域心智架構拓撲與雙相運作總綱 (SPEC_00)

> **最高立憲原則**：本文件為 PHANToM Grid 認知演化模組之最高架構總綱。旨在為 Level 3 認知調度中樞（Orchestrator Daemon）、在線修煉房（Chambers 1~4）與離線修煉房（Chambers 5~7）建立車規級 ASIL-D 零腦裂狀態機與雙相（清醒期 ✕ 睡眠期）演化規範。
> 
> **Spec-First 憲法天條**：嚴禁代碼未出白皮書先行；四圖一表施工圖紙必須完整無損落盤，並於本文件中原生視覺化渲染。

---

## 🏛️ 一、模組核心指標與臨界硬邊界

| 關鍵指標 (Invariant) | 物理上限 / 硬約束 | 監控與觸發機制 | 違規防禦策略 |
| :--- | :--- | :--- | :--- |
| **上下文水位 (Context Watermark)** | 工單 $\le 200\text{ Tokens}$ / 回執 $\le 20\text{ Tokens}$ | `token_watermark_sensor.py` | 超出硬水位立即啟動分頁截斷，拒絕未過濾 raw log |
| **顯存上限 (VRAM Hard Cap)** | $\le 50.0\text{ GB}$ (單卡/雙卡累計) | `vram_sentry_daemon.py` | 超出 50GB 立即觸發特徵降維剪枝熔斷 |
| **數據清零 (ZDR Purge)** | 物理銷毀殘留強制為 **0.000000 MB** | `zdr_physical_scrubber.py` | 0xAA 覆寫後 0x00 物理覆寫，雙程銷毀敏感顯存 |
| **排版邊界 (Layout Margin)** | 四周保留 $\ge 180\text{px}$ / 字級 42pt $\to$ 28pt | Z3 SMT 幾何約束求解器 | 空間重疊或破框時觸發字級自頂向下貪婪試探 |
| **形式化審查 (Gate-Before-Ship)** | 100% 形式化證明雙簽通過 (No Sorry) | Lean 4 互動證明器 ✕ 小米海關 | 任何反例立即物理熔斷阻斷，杜絕代碼幻覺 |

---

## 📐 二、全域施工圖紙四圖無損完整落盤 (Spec-First Four Diagrams)

### 2.1 【圖一：架構拓撲圖 (Architecture Topology)】
向量圖紙原始碼指針：[`mmd/fig1_cognitive_master_topology.mmd`](./mmd/fig1_cognitive_master_topology.mmd)

```mermaid
flowchart TD
    %% ==============================================================================
    %% PHANToM Grid :: Cognitive Evolution 4.0 Master Topology (fig1)
    %% Invariant: ASIL-D Dual-Phase Architecture, 180px Bounds, ZDR 0.00MB
    %% ==============================================================================

    subgraph ClientLayer ["1. 全艦客戶端與對接層 (Client & Interface Layer)"]
        Aria["03_Aria_Titan (4D 錨定/神經渲染)"]
        Vehicle["03_Vehicle_Interface (CAN-FD/gPTP)"]
        Typesetting["03_Typesetting_Scroll (排版卷軸)"]
        GeminiSister["幾米小妹 (~/.gemini 薄層轉接座)"]
    end

    subgraph OrchestratorLayer ["2. Level 3 認知調度中樞 (Cognitive Orchestrator Daemon)"]
        Daemon["24/7 永續守護進程 (daemon.py)"]
        StateFSM["ASIL-D 零腦裂雙相狀態機 (state_machine.py)"]
        Bridge["跨專區服務轉接座 (client_bridge_adapter.py)"]
    end

    subgraph WakingPhase ["3. 在線任務期修煉房 (Wake Phase Chambers)"]
        R1["Room 1: 測試期計算擴展<br>rStar 雙模型 MCTS 樹搜索 ✕ VinePPO 信用分配"]
        R2["Room 2: 潛在因果世界模型<br>JEPA 隱空間因果推演 ✕ AST 符號沙盒"]
        R3["Room 3: 純規則硬獎勵防禦<br>DeepSeek-R1 GRPO ✕ Exit Code 0/1 斷言"]
        R4["Room 4: 階層認知記憶分頁<br>MemGPT Context (200 Tokens 內) ✕ A-MEM 雙向圖譜"]
        Exec["終端實體安全執行 (Execution)"]
    end

    subgraph SleepingPhase ["4. 離線睡眠期修煉房 (Sleep Phase Chambers)"]
        R5["Room 5: 仿生睡眠記憶鞏固<br>雙重學習 (CLS) 離線重放 ➔ 噪聲修剪 ➔ 真理蒸餾"]
        R6["Room 6: Voyager 代碼技能自生<br>代碼封裝 ➔ 前置防坑斷言 ➔ 技能金庫"]
        R7["Room 7: V-STaR 負樣本自舉<br>Rejected 負樣本訓練 DPO 驗證器 ➔ 終生免疫"]
        Ledger["COGNITIVE_PITFALLS_LEDGER.md<br>(Rule 44 血肉裝甲庫)"]
    end

    Daemon --- StateFSM
    StateFSM --- Bridge

    Aria --> Bridge
    Vehicle --> Bridge
    Typesetting --> Bridge
    GeminiSister --> Bridge

    StateFSM -->|"清醒期調度"| R4
    R4 --> R1
    R1 --> R2
    R2 --> R3
    R3 -->|規則通過| Exec
    R3 -->|剪枝回溯| R1

    Exec -->|"累積原始情節日誌"| R5
    StateFSM -->|"閒置期調度"| R5
    R5 --> R6
    R5 --> R7
    R6 --> Ledger
    R7 --> Ledger
    Ledger -.->|"注入防坑裝甲"| R2
```

---

### 2.2 【圖二：時序圖 (Lifecycle Sequence)】
向量圖紙原始碼指針：[`mmd/fig2_wake_sleep_sequence.mmd`](./mmd/fig2_wake_sleep_sequence.mmd)

```mermaid
sequenceDiagram
    autonumber
    actor Supreme as 🎖️ 最高統帥 (Jack Hu)
    participant Orchestrator as 🧠 24/7 守護主腦 (Daemon 兼 FSM)
    participant R1_MCTS as 🌲 Room 1: rStar MCTS
    participant R2_World as 🔮 Room 2: JEPA 沙盒
    participant R3_Reward as ⚖️ Room 3: 純規則獎勵
    participant Terminal as 💻 物理終端 (Terminal)
    participant R5_Sleep as 🌙 Room 5: 睡眠蒸餾
    participant Ledger as 🛡️ Rule 44 避坑法典

    Note over Supreme,Orchestrator: 【階段一：在線任務清醒期 (Wake Phase)】
    Supreme->>Orchestrator: 下達任務指令 (工單 200 Tokens 內)
    Orchestrator->>R1_MCTS: 啟動測試期計算擴展 (展開候選動作 A1, A2, A3)
    R1_MCTS->>R2_World: 傳送候選動作至 JEPA / AST 心理沙盒
    R2_World-->>R3_Reward: 推演未來隱狀態表徵與幾何邊界
    alt 違反硬規則或幾何破框
        R3_Reward-->>R1_MCTS: 判定失敗 (Prune & Backtrack 剪枝回溯)
    else 通過純規則斷言 (Exit Code == 0)
        R3_Reward-->>Orchestrator: 裁定安全放行 (Rule Assertions Passed)
        Orchestrator->>Terminal: 下發實體物理執行
        Terminal-->>Orchestrator: 回傳執行回執與原始情節軌跡
    end

    Note over Orchestrator,Ledger: 【階段二：離線睡眠鞏固期 (Sleep Phase)】
    Orchestrator->>Orchestrator: 偵測系統進入閒置狀態 (Idle Trigger)
    Orchestrator->>R5_Sleep: 啟動仿生睡眠記憶鞏固排程 (CLS 雙重學習)
    R5_Sleep->>R5_Sleep: 1. 離線軌跡回放與價值打分
    R5_Sleep->>R5_Sleep: 2. 噪聲修剪 (清除無語義輪詢碎片)
    R5_Sleep->>Ledger: 3. 提煉不變量真理法典，寫入 COGNITIVE_PITFALLS_LEDGER
    R5_Sleep-->>Orchestrator: 睡眠鞏固完成，重置極簡冷啟動上下文 (Context Reset)
    Orchestrator-->>Supreme: 呈報心智進化大盤回執 (Token 20 內)
```

---

### 2.3 【圖三：狀態機圖 (State Machine)】
向量圖紙原始碼指針：[`mmd/fig3_asil_d_damping_state_machine.mmd`](./mmd/fig3_asil_d_damping_state_machine.mmd)

```mermaid
stateDiagram-v2
    %% ==============================================================================
    %% PHANToM Grid :: ASIL-D Dual-Phase Cognitive State Machine (fig3)
    %% Invariant: Zero Split-Brain, Strict FTTI 小於等於 50ms, Zero Degradation
    %% ==============================================================================

    [*] --> STANDBY: 守護進程開機 (Daemon Bootstrap)

    STANDBY --> WAKE_INGRESS: 接獲任務工單 (Ingress Ticket)
    WAKE_INGRESS --> COMPUTING_SANDBOX: 產生候選動作序列 (rStar MCTS)
    
    COMPUTING_SANDBOX --> WAKE_INGRESS: 規則檢驗失敗 (剪枝回溯重試)
    COMPUTING_SANDBOX --> DISPATCHED_EXECUTION: 純規則斷言通過 (Rule-based Gate Passed)
    
    DISPATCHED_EXECUTION --> STANDBY: 終端物理執行完畢，交付回執
    
    STANDBY --> SLEEP_PHASE: 系統閒置超時 (Idle Timeout Trigger)
    SLEEP_PHASE --> STANDBY: 仿生睡眠鞏固完成，極簡冷啟動重置 (Context Refresh)
```

---

### 2.4 【圖四：防衛與隔離邊界圖 (Safety Boundaries)】
向量圖紙原始碼指針：[`mmd/fig4_zero_desktop_safety_boundary.mmd`](./mmd/fig4_zero_desktop_safety_boundary.mmd)

```mermaid
flowchart LR
    %% ==============================================================================
    %% PHANToM Grid :: Zero-Desktop Safety Boundary & Isolation Matrix (fig4)
    %% Invariant: Strict Memory Scrubbing (0.00MB), 50GB VRAM Cap, 180px Bounds
    %% ==============================================================================

    subgraph MemoryIsolationZone ["【顯存與物理記憶體防禦帶】"]
        VRAM_Cap["顯存上限監視器<br>(MAX 50.0 GB 熔斷門禁)"]
        ZDR_Scrubber["ZDR 雙程物理記憶體清零器<br>(RESIDUAL == 0.00 MB)"]
        Token_Watermark["上下文水位監視器<br>(HARD CAP 200 Tokens 內)"]
    end

    subgraph GeometricSafetyZone ["【幾何防破框與排版安全帶】"]
        WCWidth_Sensor["wcwidth 字符精確寬度探測器<br>(雙字節/Emoji 幾何防護)"]
        Margin_Guard["180px 幾何邊界安全隔離區<br>(杜絕文字截斷與破框溢出)"]
        Anti_Lazy_Clamp["自頂向下字級貪婪試探<br>(42pt -> 28pt 遞減鉗位)"]
    end

    subgraph CustomsSecurityZone ["【海關安檢與 WORM 雙簽防線】"]
        Rule_Oracle["Exit Code 0/1 純規則仲裁器<br>(零神經獎勵作弊)"]
        SHA256_Signer["SHA-256 雙簽放行鋼印<br>(COMMANDER ✕ XIAOMI)"]
        WORM_Vault["G: 槽真身母體雙向鎖定<br>(不可篡改歷史帳本)"]
    end

    ZDR_Scrubber ==>|"零殘留防禦"| ExecutionBoundary["【安全物理執行邊界 (Safe Physical Frontier)】"]
    Margin_Guard ==>|"防破框防禦"| ExecutionBoundary
    SHA256_Signer ==>|"海關雙簽門禁"| ExecutionBoundary
```

---

## 📊 三、【表一：全域心智臨界邊界防禦矩陣 (Critical Boundary Defense Matrix)】

| 臨界維度 | 物理硬指標極限 | 監控與觸發機制 | 阻尼與防禦措施 | 逃逸與熔斷策略 (Failover) |
| :--- | :--- | :--- | :--- | :--- |
| **1. 上下文水位 (Context Watermark)** | $\le 200\text{ Tokens}$ (工單)<br>$\le 20\text{ Tokens}$ (回執) | `token_watermark_sensor.py` 實時監聽每一筆 IO | 超出 200 Tokens 立即觸發 MemGPT 分頁中斷 | 自動轉移至外部 A-MEM 卡片盒，拒絕未過濾 raw log |
| **2. 幾何排版邊界 (Geometric Boundary)** | 安全間距 $\ge 180\text{px}$<br>嚴禁文字交疊/破框 | `wcwidth` 字符寬度探針 ✕ AST 幾何佈局審計 | 自頂向下字級貪婪試探 (42pt $\to$ 28pt) | 降至 28pt 仍溢出時強制啟動「單行省略 + 懸浮窗」保底 |
| **3. 顯存物理上限 (VRAM Safety Cap)** | MAX $\le 50.0\text{ GB}$<br>(單卡/多卡累計) | `nvidia-smi` 探針 ✕ `vram_sentry_daemon.py` | 達 48.0 GB 阻斷新任務進入，啟動主動記憶體整理 | 達 50.0 GB 硬熔斷：銷毀 JEPA 心理沙盒上下文，回退至靜態特徵表 |
| **4. 殘留數據銷毀 (ZDR Purge)** | 物理殘留必須為 **0.000000 MB** | `zdr_physical_scrubber.py` 內核鉤子 | 兩階段銷毀：0xAA 偽隨機覆寫 $\to$ 0x00 零化覆寫 | 記憶體指針解引用失敗時，強制調用 OS 級 `VirtualUnlock` / 頁面回收 |
| **5. 故障容忍間隔 (FTTI Zero Split-Brain)** | 硬即時 $\le 50\text{ms}$ (狀態轉移延遲) | 狀態機 Heartbeat 監視器 (100Hz 採樣) | 超出 50ms 無應答判定為腦裂風險，強制終止當前任務 | 狀態無條件原子回滾至 `STANDBY`，重放已知安全檢查點 |
