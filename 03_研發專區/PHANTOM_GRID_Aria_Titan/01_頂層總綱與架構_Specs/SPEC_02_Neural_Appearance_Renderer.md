
 ### 圖一：系統總體架構與拓撲圖 (graph TD)
```mermaid
graph TD
    Client["Client / DiT Ingress Feature (B, T, C, H, W)"] --> Phase1["Phase 1: Ingress Gateway & Contract Guard"]
    PoseIn["4D Anchor Poses (B, T, 7) & Damping Flag"] --> Phase1
    
    subgraph VRAMGuard["VRAMGuard Hard Barrier (50.0 GiB Ceiling)"]
        Phase1 -->|"VRAM < 45GB Normal / Checks det(R)=1"| Phase2["Phase 2: Static Staging Buffer Pool"]
        Phase1 -->|"> 50GB Alert"| CircuitTrip["Hard Backoff / Reject"]
    end

    subgraph GPU_SRAM["GPU On-Chip Engine (Non-Default CUDA Stream)"]
        Phase2 --> SRAM_Tile["SRAM Tiled Ray-Feature Cache"]
        SRAM_Tile --> TritonKernel["Triton Fused Epipolar Rendering Kernel"]
        TritonKernel --> CurvatureBlend["Geodesic Curvature & Photometric Blending"]
    end

    Phase3["Phase 3: Damping & Convergence FSM"]
    CurvatureBlend --> Phase3
    
    subgraph GovernanceChain["Phase 4: Governance & Audit Trail"]
        Phase3 --> OutFeature["Grounded Appearance Tensor (B, T, C, H, W)"]
        Phase3 --> ZDR["ZDR: In-place .zero_() & gc.collect()"]
        ZDR --> Audit["SHA-256 State Fingerprint Log"]
    end
   ```
   ### 圖二：全生命週期時序互動流向圖 (`sequenceDiagram`)
   ```mermaid
    sequenceDiagram
    autonumber
    actor DiT as DiT Pipeline (Default Stream)
    participant GW as Ingress Gateway
    participant Guard as VRAMGuard & Pose Gate
    participant Pool as Staging Buffer Pool
    participant Tri as Triton SRAM Engine (Stream_Async)
    participant Critic as Damping State Machine
    participant ZDR as ZDR Engine & Audit Log

    DiT->>GW: 傳入幾何特徵張量與 4D 外參合約
    GW->>Guard: 檢驗顯存水位 (<50GB) 與四元數正規化 (||q||=1)
    Guard-->>GW: 合約校驗 PASS
    GW->>Pool: 提取預分配靜態張量（零動態顯存申請）
    GW->>Tri: 派發至 Non-Default CUDA Stream
    Tri->>Tri: SRAM 片上對極射線投射與外觀混合
    Tri-->>Critic: 提交測地光度誤差 e_photo
    alt e_photo <= 0.08 (幾何平穩)
        Critic->>Critic: 保持正常流向 (1.0x)
    else e_photo > 0.08 或 阻尼旗標啟動
        Critic->>Critic: 啟動 1.35x ~ 2.5x 剛性收縮衰減
    end
    Tri->>DiT: 跨流事件握手 (cudaStreamWaitEvent) 交付特徵
    Critic->>ZDR: 觸發中介運算張量物理抹除
    ZDR->>ZDR: .zero_() 原地清零並確認 weakref is None
    ZDR->>Audit: 計算輸出張量前 64 bytes SHA-256 指紋
    Audit-->>DiT: 寫入審計收執，釋放暫存鎖
   ```
  ### 圖三：動態數值與阻尼狀態轉移圖 (stateDiagram-v2)
   ```mermaid
   stateDiagram-v2
    [*] --> STANDBY: 模組就緒 / 靜態緩衝區鎖定
    STANDBY --> INGRESS_VERIFY: 接收幀特徵與 4D 位姿
    
    INGRESS_VERIFY --> NORMAL_RENDERING: 光度誤差 e <= 0.08 且 外參合法
    INGRESS_VERIFY --> FAULT_REJECT: VRAM > 50GB 或 det(R) != 1.0 (直接退避)
    
    state NORMAL_RENDERING {
        [*] --> SRAM_Tiling
        SRAM_Tiling --> EpipolarBlend: 1.0x 標準增益
    }

    NORMAL_RENDERING --> DAMPING_LEVEL_1: 0.08 < e <= 0.15 或 上游漂移標記
    
    state DAMPING_LEVEL_1 {
        [*] --> RigidShrink: 介入 1.35x 動態剛性阻尼衰減
    }

    DAMPING_LEVEL_1 --> DAMPING_LEVEL_2: 連續 3 幀漂移 (e > 0.15)
    
    state DAMPING_LEVEL_2 {
        [*] --> MaxDamping: 提升至 2.5x 阻尼天花板
    }

    DAMPING_LEVEL_2 --> ANCHOR_FREEZE: 檢測到 NaN/Inf 或光度破裂
    
    ANCHOR_FREEZE --> FALLBACK_SAFE: 凍結上一幀外觀特徵，隔離當前幀
    NORMAL_RENDERING --> GOVERNANCE_ZDR: 運算完畢
    DAMPING_LEVEL_1 --> GOVERNANCE_ZDR: 運算完畢
    FALLBACK_SAFE --> GOVERNANCE_ZDR: 熔斷降級完畢

    state GOVERNANCE_ZDR {
        [*] --> InPlaceZero: 中介張量 .zero_() 抹除
        InPlaceZero --> WeakrefAudit: assert weakref is None
        WeakrefAudit --> SHA256Receipt: 簽發狀態指紋
    }

    GOVERNANCE_ZDR --> STANDBY: 狀態重設，歸還靜態池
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
        N4["NaN/Inf 計數器: 嚴格為 0"]
    end

    subgraph Isolation_Action["隔離執行動作"]
        A1["1.35x 剛性幾何阻尼抑制"]
        A2["Anchor Freeze 凍結上一幀安全緩衝區"]
        A3["ZDR 物理銷毀: zero_() 原地置零"]
    end

    Numerical_Boundary --> Isolation_Action
    VRAM_Boundary --> Isolation_Action
  
  ```
### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 監控指標 / 變數合約 | 正常規格 (Nominal) | 臨界超標門檻 (Critical) | 自動防禦處置動作 (Action) | Fallback 逃生路徑 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | 顯存水位 (`cuda_vram_peak`) | $\le 45.0\text{ GiB}$ | $> 50.0\text{ GiB}$ | 拒絕當前 Batched 幀輸入，觸發顯存回退警報 | 丟棄幀並使用上一安全幀快照補間 |
| **Phase 1: Ingress** | 四元數模長與正交性 | $\Vert{}\Vert{}q\Vert{}\Vert{} = 1.0 \pm 10^{-4}$ | $\Vert{}\Vert{}q\Vert{}\Vert{} - 1.0 > 10^{-3}$ | 強制正則化（Gram-Schmidt）並標記 `quat_anomaly` | 回退至單位四元數 `[0,0,0,1]` |
| **Phase 2: Staging** | 顯存申請行為 | 零動態分配 (`zero-alloc`) | 偵測到額外 `cudaMalloc` | 立即阻斷並轉用預分配靜態 Tensor Pool | 靜態張量循環重寫覆蓋 |
| **Phase 3: Compute** | 對極光度殘差 $e_{photo}$ | $e \le 0.08$ | $0.08 < e \le 0.15$ | 啟動 **1.35x 剛性阻尼衰減** | 平滑輸出特徵縮小 |
| **Phase 3: Compute** | 幾何發散指標 | 連續漂移幀數 $< 3$ | 連續漂移幀數 $\ge 3$ 或 NaN/Inf | 進入 **Anchor Freeze** 熔斷狀態，阻斷更新 | 啟動隔離區並以歷史平滑特徵置換 |
| **Phase 4: Governance**| 中介張量生命週期 (ZDR) | 運算後弱引用銷毀 (`ref is None`) | 弱引用對象存活 (`ref is not None`) | 強制執行 `.zero_()` 就地置零、`del`、`gc.collect()` | 觸發硬性 Assert 終止管線防止洩漏 |
| **Phase 4: Governance**| 特徵完整性審計 | SHA-256 雜湊落地日誌 | 狀態指紋計算失敗 / 檔案鎖死 | 非同步重試並將 Audit Hash 壓入全域鏈 | 降級輸出本機 Memory Audit Hash |

   
   
    