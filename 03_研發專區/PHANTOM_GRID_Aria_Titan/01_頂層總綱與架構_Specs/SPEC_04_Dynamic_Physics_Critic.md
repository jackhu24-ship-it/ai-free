# PHANToM Grid 技術白皮書：dynamic-physics-critic
**模組代號**：PG-MOD-04-CRITIC  
**架構階層**：04_功能模組庫_Level2_Modules/dynamic_critic/  
**上游依賴**：neural-appearance-renderer (PG-MOD-02), multi_gpu_scheduler (PG-MOD-03)  
**下游介面**：05_中樞大腦與路由 (titan_orchestrator.py), 全域 ZDR 治理鏈  
**規範版本**：v2.4.0-phantom  

---

### 圖一：系統總體架構與拓撲圖 (`graph TD`)

```mermaid
graph TD
    Client["Pipeline Ingress Tensor (B, T, C, H, W)"] --> Phase1["Phase 1: Ingress Guard & Contract Validation"]
    PoseIn["Temporal Pose Stream & Camera Trajectory"] --> Phase1

    subgraph VRAMGuard["VRAMGuard Hard Barrier (50.0 GiB)"]
        Phase1 -->|"VRAM < 45GB Normal"| Phase2["Phase 2: Static Evaluation Buffer Pool"]
        Phase1 -->|"> 50GB Critical"| Trip["Emergency Rejection & Alert"]
    end

    subgraph SRAM_Critic["GPU On-Chip Fast Critic Engine (Eval Latency <= 0.0015ms)"]
        Phase2 --> MetricExtract["SE(3) Drift & Epipolar Metric Extractor"]
        MetricExtract --> QuatCheck["Quaternion Unit Norm & Orthogonality Core"]
        QuatCheck --> PhotometricDelta["Cross-View Photometric Delta Loss"]
    end

    subgraph Damping_FSM["Phase 3: Adaptive Damping FSM"]
        PhotometricDelta --> ScoreArbiter{"Drift Metric e"}
        ScoreArbiter -->|"e <= 0.08"| Nominal["1.0x Nominal Pass-through"]
        ScoreArbiter -->|"0.08 < e <= 0.15"| DampL1["1.35x Rigid Damping Decay"]
        ScoreArbiter -->|"e > 0.15 (3 frames)"| DampL2["2.5x Ceiling Clamp / Anchor Freeze"]
    end

    subgraph GovernanceChain["Phase 4: Governance & Immutable Proof"]
        Nominal --> ZDR["ZDR: In-place .zero_() Buffer Purge"]
        DampL1 --> ZDR
        DampL2 --> ZDR
        ZDR --> SHA256Log["SHA-256 Audit Receipt Generation"]
        SHA256Log --> Dispatch["Sanitized Critic Signal to Orchestrator"]
    end
 ```
### 圖二：全生命週期時序互動流向圖 (sequenceDiagram)

```mermaid
sequenceDiagram
    autonumber
    actor DiT as DiT Pipeline Runner
    participant GW as Ingress Gateway
    participant Guard as VRAMGuard & Pose Gate
    participant Critic as SRAM Critic Engine
    participant Arbiter as Damping Arbiter FSM
    participant ZDR as ZDR Engine & Audit Logger
    participant Brain as Titan Orchestrator

    DiT->>GW: 提交候選生成特徵與時間戳位姿
    GW->>Guard: 檢驗顯存水位 (<50GB) 與四元數正規性 (||q||=1)
    Guard-->>GW: 合約校驗合格 (VALID)
    GW->>Critic: 派發至專屬異步計算流 (Stream_Critic)
    Critic->>Critic: SRAM 片上評估光度殘差與測地漂移 (耗時 <= 0.0015ms)
    Critic-->>Arbiter: 回傳綜合漂移指數 e_drift
    alt e_drift <= 0.08 (幾何穩定)
        Arbiter->>Arbiter: 維持 1.0x 標準增益
    else 0.08 < e_drift <= 0.15 (輕度擾動)
        Arbiter->>Arbiter: 介入 1.35x 剛性幾何阻尼收縮
    else e_drift > 0.15 或 偵測到 NaN/Inf
        Arbiter->>Arbiter: 觸發 Anchor Freeze 熔斷降級
    end
    Arbiter->>Brain: 交付仲裁權重係數與安全警報標記
    Arbiter->>ZDR: 觸發中介評估張量物理抹除
    ZDR->>ZDR: 執行 .zero_() 原地清零並斷言 weakref is None
    ZDR->>DiT: 簽發 PG-CRITIC 雙簽審計收執
```
### 圖三：動態數值與阻尼狀態轉移圖 (stateDiagram-v2)

```mermaid

stateDiagram-v2
    [*] --> STANDBY: 批判仲裁器開機 / 靜態緩衝池鎖定
    STANDBY --> INGRESS_VERIFY: 接收幀特徵與 4D 軌跡
    
    INGRESS_VERIFY --> EVALUATING: 顯存水位正常且維度對齊
    INGRESS_VERIFY --> HARD_REJECT: 顯存超標 (>50GB) 或四元數奇異

    state EVALUATING {
        [*] --> ComputeDrift: 測地幾何曲率度量
        ComputeDrift --> PhotometricResidual: 跨視角特徵殘差
    }

    EVALUATING --> NOMINAL_CRITIC: 漂移 e <= 0.08 (幾何平穩)
    EVALUATING --> DAMPING_L1: 0.08 < e <= 0.15 (擾動預警)
    
    state DAMPING_L1 {
        [*] --> Apply135Damping: 動態注入 1.35x 剛性阻尼衰減
    }

    DAMPING_L1 --> DAMPING_L2: 連續 3 幀漂移 (e > 0.15)
    
    state DAMPING_L2 {
        [*] --> CeilingClamp: 拉高至 2.5x 阻尼天花板
    }

    DAMPING_L2 --> MELTDOWN_FREEZE: 數值溢出 NaN/Inf 或幾何撕裂
    
    MELTDOWN_FREEZE --> FALLBACK_SAFE: 凍結上一幀外觀錨點，阻斷更新
    NOMINAL_CRITIC --> GOVERNANCE_ZDR: 評估完成
    DAMPING_L1 --> GOVERNANCE_ZDR: 阻尼介入完成
    FALLBACK_SAFE --> GOVERNANCE_ZDR: 降級隔離完成

    state GOVERNANCE_ZDR {
        [*] --> PhysicalPurge: 中介評估張量 .zero_() 物理抹除
        PhysicalPurge --> WeakrefVerify: assert weakref is None
        WeakrefVerify --> FingerprintAudit: 計算 SHA-256 狀態回執
    }

    GOVERNANCE_ZDR --> STANDBY: 狀態歸零，歸還靜態池
```
### 圖四：安全邊界、顯存熔斷與幾何防護隔離圖 (graph LR)

```mermaid
graph LR
    subgraph VRAM_Boundary["顯存邊界隔離 (VRAMGuard)"]
        V1["軟警戒線: 45.0 GiB (90%)<br/>觸發靜態池垃圾回收"]
        V2["硬熔斷線: 50.0 GiB (100%)<br/>拒絕 Ingress 請求並落盤錯誤日誌"]
    end

    subgraph Numerical_Boundary["數值防護合約"]
        N1["四元數容差: ||q|| - 1.0 <= 1e-4"]
        N2["外參矩陣約束: det(R) = 1.0 正交流形"]
        N3["光度殘差閾值: e_photo <= 0.08"]
        N4["評估延遲上限: Eval Latency <= 0.0015ms"]
    end

    subgraph Isolation_Action["防護處置動作"]
        A1["1.35x 剛性幾何阻尼抑制"]
        A2["Anchor Freeze 凍結上一幀安全緩衝區"]
        A3["ZDR 物理銷毀: zero_() 原地置零"]
    end

    Numerical_Boundary --> Isolation_Action
    VRAM_Boundary --> Isolation_Action
```
---

### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 監控指標 / 變數合約 | 正常規格 (Nominal) | 臨界超標門檻 (Critical) | 自動防禦處置動作 (Action) | Fallback 逃生路徑 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | 顯存水位 (`vram_peak`) | <= 45.0 GiB | > 50.0 GiB | 拒絕當前特徵幀，觸發顯存回退警報 | 丟棄幀並使用上一安全幀快照補間 |
| **Phase 1: Ingress** | 四元數模長正交性 | ||q|| = 1.0 ± 1e-4 | ||q|| - 1.0 > 1e-3 | 強制 Gram-Schmidt 正則化 | 回退至單位四元數 [0,0,0,1] |
| **Phase 2: Staging** | 評估暫存區生命週期 | 預分配固定顯存 (zero-alloc) | 偵測到額外 cudaMalloc | 立即阻斷並轉用預分配靜態池 | 靜態張量循環複寫覆蓋 |
| **Phase 3: Compute** | 評估延遲 (`eval_latency`) | <= 0.0015 ms | > 0.0030 ms | 降級為低維度特徵快速篩查 | 啟用稀疏採樣評價矩陣 |
| **Phase 3: Compute** | 光度殘差漂移 e_drift | e <= 0.08 | 0.08 < e <= 0.15 | 啟動 **1.35x 剛性阻尼衰減** | 平滑縮小特徵梯度增益 |
| **Phase 3: Compute** | 幾何發散指標 | 連續漂移幀數 < 3 | 連續漂移幀數 >= 3 或 NaN/Inf | 進入 **Anchor Freeze** 熔斷狀態 | 啟動隔離區並以歷史錨點特徵置換 |
| **Phase 4: Governance** | 中介張量生命週期 (ZDR) | 弱引用銷毀 (ref is None) | 弱引用對象存活 (ref is not None) | 強制執行 .zero_() 置零與 del | 觸發硬性 Assert 終止管線防止洩漏 |
| **Phase 4: Governance** | 狀態特徵完整性審計 | SHA-256 雜湊落地日誌 | 狀態指紋計算失敗 / 檔案鎖死 | 異步重試並將 Audit Hash 壓入存證鏈 | 降級輸出本機 Memory Audit Hash |    