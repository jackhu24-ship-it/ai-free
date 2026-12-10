# PHANToM Grid 技術白皮書：dynamic-physics-critic (SPEC_04)

> **模組代號**：PG-MOD-04-CRITIC  
> **架構階層**：`04_功能模組庫_Level2_Modules/dynamic_critic/`  
> **上游依賴**：`neural-appearance-renderer` (PG-MOD-02), `multi_gpu_scheduler` (PG-MOD-03)  
> **下游介面**：`05_中樞大腦與路由` (`titan_orchestrator.py`), 全域 ZDR 治理鏈  
> **規範版本**：v2.4.0-phantom  

---

## 🎯 模組核心定位與設計指標
1. **SRAM 片上動態評估**：單步光度殘差 $e_{drift}$ 與測地曲率漂移計算延遲嚴格鎖定在 $\le 0.0015\text{ ms}$。
2. **剛性阻尼與熔斷階梯**：
   - 正常巡航：阻尼係數 $1.0\times$。
   - 數值漂移（$0.08 < e \le 0.15$）：注入 $1.35\times$ 剛性動態阻尼平滑修正。
   - 嚴重漂移（$e > 0.15$ 連續 3 幀）：觸發 $2.5\times$ 剛性上限鉗位與 Anchor Freeze 熔斷。
3. **50GB 顯存硬熔斷**：顯存使用量達 45GB 軟預警，超過 50GB 立即強制凍結分配並啟動弱引用清空。

---

## 圖一：系統總體架構與拓撲圖 (`graph TD`)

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

## 圖二：全生命週期時序互動流向圖 (sequenceDiagram)

```mermaid
sequenceDiagram
    autonumber
    actor Orchestrator as Level 3 Orchestrator
    participant Guard as Phase 1 Ingress & VRAMGuard
    participant Buffer as Phase 2 Static Buffer Pool
    participant SRAM as Phase 3 SRAM Fast Critic
    participant FSM as Damping FSM Arbiter
    participant ZDR as Phase 4 ZDR & Audit Vault

    Orchestrator->>Guard: 傳入位姿張量與時序特徵 (B, T, C, H, W)
    Guard->>Guard: 檢查顯存水位 (<= 45.0 GiB) 與四元數正規化
    Guard->>Buffer: 分配零拷貝預留張量槽位
    Buffer->>SRAM: 啟動片上光度殘差與測地曲率計算 (<= 0.0015ms)
    SRAM->>FSM: 回傳幾何漂移指標 e
    alt e <= 0.08
        FSM->>FSM: 維持 1.0x 正常巡航狀態 (NOMINAL)
    else 0.08 < e <= 0.15
        FSM->>FSM: 觸發 1.35x 剛性阻尼平滑衰減 (DAMP_L1)
    else e > 0.15 (連續 3 幀)
        FSM->>FSM: 觸發 2.5x 上限鉗位與 Anchor Freeze 熔斷 (FREEZE)
    end
    FSM->>ZDR: 計算完畢，下達物理銷毀指令
    ZDR->>ZDR: 就地清零 (.zero_())，確認殘留 0.00 MB
    ZDR->>Orchestrator: 簽發 SHA-256 審計收執與調度信號

```

## 圖三：四階段阻尼自適應狀態機 (stateDiagram-v2)

```mermaid
stateDiagram-v2
    [*] --> Phase1_Ingress: 接收 4D 錨點與位姿流
    Phase1_Ingress --> Phase2_Staging: 顯存哨兵安全檢查 (<= 45GB)
    Phase1_Ingress --> VRAM_Meltdown: 顯存 > 50GB 立即阻斷
    
    Phase2_Staging --> Phase3_Nominal: e <= 0.08 (正常巡航)
    Phase2_Staging --> Phase3_Damped: 0.08 < e <= 0.15 (1.35x 阻尼)
    Phase2_Staging --> Phase3_Freeze: e > 0.15 連續 3 幀 (Anchor Freeze)
    
    Phase3_Nominal --> Phase4_Governance
    Phase3_Damped -> Phase4_Governance
    Phase3_Freeze --> Phase4_Governance
    
    Phase4_Governance --> [*]: ZDR 雙重覆寫清零 (0.00 MB 殘留)

```

## 圖四：顯存熔斷與物理安全隔離圖 (graph LR)

```mermaid
graph LR
    subgraph Host_Memory["主機安全記憶體空間"]
        PoseStream["相機軌跡與時間戳"]
        AuditProof["不可篡改 Merkle 審計日誌"]
    end

    subgraph GPU_VRAM["GPU 顯存硬隔離防禦區"]
        subgraph Static_Pool["靜態預池化區 (<= 45GB)"]
            CurvatureBuf["測地曲率計算槽"]
            PhotometricBuf["跨視角殘差槽"]
        end
        subgraph Red_Zone["硬熔斷警戒區 (> 50GB)"]
            TripWire["Hardware Circuit Breaker"]
        end
    end

    PoseStream --> Static_Pool
    Static_Pool -.->|突發超標| TripWire
    TripWire ==>|強制凍結分配| AuditProof
```
---

### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 監控指標與變數 | 正常基準範圍 (Nominal) | 警戒與異常閾值 (Critical) | 觸發動作與防禦機制 (Assertions) | 降級模式狀態 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | 評估延遲 (`eval_latency`) | <= 0.0010 ms | > 0.0015 ms | 旁路跳轉降級，切換純量計算模式，防止阻塞上游排程 | 啟用低維度純量計算 |
| **Phase 1: Ingress** | 四元數姿態模長正交性 | \|\|q\|\| = 1.0 ± 1e-4 | \|\|q\|\| - 1.0 > 1e-3 | 強制執行 Gram-Schmidt 正則化，標記異常 | 回退至單位四元數 [0,0,0,1] |
| **Phase 2: Staging** | 顯存水位 (`vram_peak_gb`) | <= 45.0 GB | > 50.0 GB (硬熔斷) | 觸發顯存硬熔斷斷路器，拒絕新幀分配，強制回收快取 | 丟棄批次並復用前一安全幀 |
| **Phase 3: Compute** | 幾何漂移指標 (`drift_metric`) | e <= 0.08 | 0.08 < e <= 0.15 | 啟用 1.35x 剛性幾何平滑阻尼，平滑縮小特徵梯度增益 | 縮小特徵更新步長 |
| **Phase 3: Compute** | 幾何嚴重發散 | 連續漂移 < 3 幀 | 連續超標 >= 3 幀 或 NaN/Inf | 觸發 Anchor Freeze 熔斷鎖死，阻斷幾何更新 | 啟動隔離區並以歷史錨點置換 |
| **Phase 4: Governance** | 記憶體殘留 (`zdr_residual`) | 0.00 MB (ref is None) | > 0.00 MB (強引用殘留) | 執行雙重記憶體覆寫 (0xAA -> 0x00)，ZDR 物理清零，強制 gc.collect() | 觸發硬性 Assert 終止管線防止洩漏 |
| **Phase 4: Governance** | 審計指紋鏈 (`sha256_audit_seal`) | SHA-256 雜湊有效 | 雜湊計算失敗 / 檔案鎖死 | 簽發 SHA-256 審計收執，異步壓入存證鏈 | 降級輸出本機 Memory Audit Hash |

