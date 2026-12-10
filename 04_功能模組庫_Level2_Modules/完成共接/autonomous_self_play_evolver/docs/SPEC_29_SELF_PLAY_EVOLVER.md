# 📜 PHANToM GRID 白皮書 :: `PG-MOD-29-SELF-EVOLVE` 左右腦自對弈與實機沙盒驗證自學引擎 (`SPEC_29_SELF_PLAY_EVOLVER.md`)

> **版本**：`v1.0.0-SOVEREIGN`  
> **統帥核准**：Jack Hu (霸丸哥) ✕ **主責架構**：指揮官小米 (Xiaomi)  
> **遵循法典**：`LAW-ENG-09` (C盤沙盒隔離) ✕ `§3.4.40` (黃金三步曲) ✕ `§3.4.41` (純圓括號 Mermaid) ✕ `Rule 83` (動態尋址)

---

## 1. 核心演算法原理：為什麼 AI 不靠人類餵資料也能自己變聰明？

本模組將 2026 最前沿的三大自學黑科技濃縮為單機微秒級可執行的主權算子：

1. **Absolute Zero 左右腦自對弈 (Proposer-Solver Self-Play)**：
   - **左腦出題官 (`LeftBrainProposer`)**：根據當前難度階梯 $d_t$，自動合成具備嚴格數學與工程約束的合成題目（如線束阻抗優化、張量路由對齊、多約束矩陣求解），永遠挑選右腦「成功率約 50%」的黃金成長區間出題。
   - **右腦解題官 (`RightBrainSolver`)**：針對同一道題目同時展開 $G$ 條平行思考軌跡（Multi-Rollout Trajectories），探索不同參數與算子組合。
2. **RLVR 可驗證獎勵沙盒 (`DeterministicSandboxVerifier`)**：
   - 徹底拋棄容易被騙的傳統評分模型，直接將右腦生成的 $G$ 份解答丟進確定性數值與語法沙盒實機驗算：完全滿足物理/工程不變量給 $+1.0$，誤差超標或語法違規給 $-1.0$。
3. **GRPO 群組相對策略優勢更新 (`RLVRVerifierSRAMKernel`)**：
   - 在微秒級 SRAM 緩衝區中計算同一題目 $G$ 條軌跡的群組相對優勢值：
     $$A_i = \frac{r_i - \mu_r}{\sigma_r + \epsilon}, \quad \Delta \theta = \eta \cdot \text{clip}_{1.35\times}\left(\sum_{i=1}^G A_i \cdot \psi_i\right)$$
   - 搭配 **$1.35\times$ 剛性阻尼夾斷**，保證模型每一輪自我演化都穩定收斂、絕不發散走火入魔！

---

## 2. 四圖一表架構藍圖 (Four Diagrams & One Defense Matrix)

### 圖一：全局系統拓撲圖 (`01_architecture_overview`)
```mermaid
graph TB
    A(Left Brain Proposer Curriculum Generator) --> B(Synthetic Task Specification AST)
    B --> C(Right Brain Solver Multi Rollout Generator)
    C --> D(RLVR Deterministic Sandbox Verifier)
    D --> E(SRAM GRPO Group Advantage Kernel)
    E --> F(1.35x Damping Policy Weight Updater)
    F --> G(Solidified Skill Library and Pitfall Ledger)
    G --> A
```

### 圖二：自對弈與沙盒驗算執行序列圖 (`02_execution_dataflow`)
```mermaid
graph LR
    S1(Step 1 Left Brain Emits Harder Synthetic Task AST) --> S2(Step 2 Right Brain Generates G Rollout Trajectories)
    S2 --> S3(Step 3 Sandbox Verifier Grades Binary Rewards Plus1 Minus1)
    S3 --> S4(Step 4 SRAM GRPO Kernel Computes Normalized Advantage)
    S4 --> S5(Step 5 Solidify Verified Rule and Execute 2 Pass ZDR Wipe)
```

### 圖三：安全阻尼與 50GB 顯存硬熔斷狀態機 (`03_state_machine_safety`)
```mermaid
graph TB
    ST0(State 0 Idle Initialized) --> ST1(State 1 Proposing Synthetic Task)
    ST1 --> ST2(State 2 Multi Rollout Solving)
    ST2 --> ST3(State 3 Deterministic Sandbox Verifying)
    ST3 --> ST4(State 4 GRPO Group Advantage Updating)
    ST4 --> ST5(State 5 Damping Guard 1.35x Clamping)
    ST4 --> ST6(State 6 Hard Meltdown E STOP Over 50GB VRAM)
    ST5 --> ST7(State 7 ZDR 2 Pass Physical Wipe 0xAA to 0x00)
    ST6 --> ST7
```

### 圖四：跨模組星型總線互動圖 (`04_module_interaction`)
```mermaid
graph LR
    M29(PG MOD 29 Autonomous Self Play Evolver) --> C40(MOD 40 Cognitive Evolution Core)
    M29 --> M24(PG MOD 24 Agent Vigil Watchdog)
    M29 --> M26(PG MOD 26 Hybrid Token Swarm)
    M29 --> LEDGER(Core Pitfalls Ledger EEPROM)
    M29 --> NEXUS(PG NEXUS CORE Star Bus)
```

### 圖五：核心雙軌類別階層圖 (`05_class_hierarchy`)
```mermaid
graph TB
    R(Track A AutonomousSelfPlayRunner) --> E(Track B2 SelfPlayEvolverEngine)
    E --> K(Track B1 RLVRVerifierSRAMKernel)
    E --> P(Submodule LeftBrainProposer)
    E --> S(Submodule RightBrainSolver)
    E --> V(Submodule DeterministicSandboxVerifier)
```

---

# 📊 表一：`PG-MOD-29-SELF-EVOLVE` 硬體資源邊界與混沌防禦矩陣 (`TABLE_01_DEFENSE_MATRIX`)

| 防禦維度 / 算子模組 | 標稱物理指標 (Nominal Target) | 硬性熔斷閾值 (Hard Limit) | 混沌故障注入場景 (Chaos Injection) | 自動化防禦與自癒機制 (ASIL-D Mitigation) |
| :--- | :--- | :--- | :--- | :--- |
| **Track B1: RLVR GRPO SRAM 算子** | `<= 1.20 us` | `<= 1.85 us` | 大規模 Rollout 張量突發抖動 | 預分配連續 `float32` 緩衝區 + 50 次 JIT 預熱 (`Rule 81`) |
| **Track B2: 左右腦策略更新漂移** | `Advantage L2 <= 0.85` | `Drift Ratio <= 1.35x` | 獎勵駭客 (Reward Hacking) 或梯度爆炸 | 自動觸發 `1.35x` 剛性幾何阻尼夾斷 (Rigid Drift Clamping) |
| **沙盒驗證器 (Sandbox Verifier)** | 確定性數學與 AST 斷言 `100%` | 零非法語法逃逸 (`0 Escape`) | 注入除以零、NaN/Inf 或惡意迴圈腳本 | 確定性沙盒隔離攔截並轉化為 `-1.0` 負樣本懲罰訊號 |
| **VRAM 顯存安全防線** | `<= 8.50 GB` | `50.00 GB` (`LAW-ENG-02`) | 模擬 `64.0 GB` 顯存溢出混沌攻擊 | 毫秒級觸發 `[E-STOP: VRAM_HARD_MELTDOWN_50GB]` 物理切斷 |
| **ZDR 零殘留雙重物理銷毀** | `0.00 MB` 殘留 | `0.0000 MB` (`LAW-ENG-05`) | 演化中途異常中斷或權重快取殘留 | 強制 `finally` 執行 `0xAA -> 0x00` 雙重位元組覆寫並驗證歸零 |
