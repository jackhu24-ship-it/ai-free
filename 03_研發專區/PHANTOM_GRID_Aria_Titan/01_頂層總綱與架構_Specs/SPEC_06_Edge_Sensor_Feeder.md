# PHANToM Grid 技術白皮書：edge-embodied-perception
**模組代號** : PG-MOD-06-EEP
**架構階層** : 03_原子小配件_Level1_Parts / 01_頂層總綱與架構_Specs
**上游依賴** : dynamic-physics-critic (PG-MOD-04), embodied-mcp-connector (PG-MOD-05)
**下游介面** : 具身關節執行器 (Robot Actuators) / 邊緣終端即時反饋環
**規範版本** : v2.4.0-phantom

---

### 圖一：系統總體架構與拓撲圖 (`graph TD`)

```mermaid
graph TD
    subgraph ClientLayer["[外部調用端 & 感知輸入層]"]
        A1["RGB-D 相機流 / 雙目光流<br/>(Camera Streams)"]
        A2["IMU 高頻角速度與加速度計<br/>(200Hz-1kHz)"]
        A3["LiDAR / 點雲測距儀<br/>(Sparse Depth)"]
        CLI["調度控制端 / Agent CLI<br/>(Target Goal / Motion Command)"]
    end

    subgraph Phase1["[Phase 1: Ingress & Schema Verification]"]
        P1_Gate{"Pydantic V2 合約閘門<br/>& 四元數正規化驗證"}
        P1_QuatNorm["||q|| = 1.0 幾何正規化<br/>時間戳對齊 (Sync Timestamp)"]
        P1_RingBuf["非阻塞 RingBuffer<br/>(Lock-free Ingress Queue)"]
    end

    subgraph Phase2["[Phase 2: Staging & VRAM Protection]"]
        VRAM_Guard{"VRAMGuard 哨兵<br/>(門檻: 50.0 GB)"}
        P2_FusedAlloc["Pinned Memory 零拷貝置備<br/>(Zero-Alloc Staging Buffer)"]
        P2_Tripwire["顯存激增阻尼器<br/>(Surge Tripwire: OOM 阻斷)"]
    end

    subgraph Phase3["[Phase 3: Compute - Triton SRAM Fused Core]"]
        TritonCore["PHANToM Embodied Fused Kernel<br/>(Triton SRAM 片上融合算子)"]
        K1["對極幾何約束<br/>Epipolar Constraint e ≤ 0.08"]
        K2["測地曲率阻尼融合<br/>Geodesic Curvature Damping"]
        K3["具身位姿自適應更新<br/>SE(3) Manifold Integration"]
        TritonCore --> K1
        TritonCore --> K2
        TritonCore --> K3
    end

    subgraph Phase4["[Phase 4: Governance, ZDR & S3 Audit]"]
        CriticAgent{"Critic Agent 異常判定<br/>(幾何殘差 / 數值發散評估)"}
        ZDR_Actuator["ZDR 實體銷毀執行器<br/>(zero_() & 弱引用銷毀驗證)"]
        AuditTrail["Git Commit Hash 溯源日誌<br/>+ S3 / WORM 合規存證鏈"]
    end

    A1 --> P1_Gate
    A2 --> P1_Gate
    A3 --> P1_Gate
    CLI --> P1_Gate

    P1_Gate -->|驗證通過| P1_QuatNorm
    P1_QuatNorm --> P1_RingBuf
    P1_RingBuf --> VRAM_Guard

    VRAM_Guard -->|< 50.0 GB| P2_FusedAlloc
    VRAM_Guard -->|≥ 50.0 GB| P2_Tripwire
    P2_Tripwire -->|觸發緊急熔斷| ZDR_Actuator

    P2_FusedAlloc --> TritonCore
    TritonCore --> CriticAgent

    CriticAgent -->|幾何收斂| AuditTrail
    CriticAgent -->|數值異常 / 發散| ZDR_Actuator
    ZDR_Actuator --> AuditTrail
```

### 圖二：全生命週期時序互動流向圖 (Full Lifecycle Sequence)

```mermaid
sequenceDiagram
    autonumber
    participant Client as 邊緣具身調度端 (Client)
    participant Gateway as 感知閘門 (Phase 1 Ingress)
    participant Guard as 顯存防禦哨兵 (VRAMGuard)
    participant Staging as 記憶體載入層 (Phase 2 Staging)
    participant Compute as Triton 核心算子 (Phase 3 Core)
    participant Critic as 審計評判單元 (Critic Agent)
    participant ZDR as 物理銷毀與審計鏈 (ZDR & Audit)

    Client->>Gateway: 推送多模態感知張量與位姿幀 (RGB-D, IMU, Pose)
    Note over Gateway: Pydantic 結構校驗、||q||=1 正規化、時間戳同步

    alt 封包校驗失敗 (NaN/Inf/四元數奇異)
        Gateway-->>Client: 422 Unprocessable Entity (拒絕注入)
    else 格式校驗通過
        Gateway->>Guard: 傳遞張量形狀與顯存分配請求 (Bytes Estimation)
        Note over Guard: 輪詢目前 GPU VRAM 佔用水位 (上限 50.0 GB)

        alt VRAM 佔用 ≥ 50.0 GB
            Guard->>ZDR: 觸發顯存熔斷 (Tripwire Triggered)
            ZDR->>ZDR: 強制執行中介張量 zero_() 與緩衝區回收
            Guard-->>Client: 503 VRAM Saturation Circuit Broken (降級防衛)
        else VRAM 佔用 < 50.0 GB (安全水位)
            Guard->>Staging: 批准預置 Pinned Memory，發送張量
            Staging->>Compute: CUDA 異步流傳輸 (Non-Default Stream)
            Note over Compute: 片上 SRAM 執行對極幾何與測地曲率融合計算
            Compute->>Critic: 產出更新位姿張量與幾何殘差純量 (e)

            alt 幾何殘差異常 (e > 0.08 或數值漂移)
                Critic->>Compute: 啟動動態阻尼機制 (1.35x Damping Applied)
                Compute-->>Critic: 回傳抑制阻尼後的收斂位姿
            end

            Critic->>ZDR: 移交任務生命週期釋放通知
            ZDR->>ZDR: 執行中介暫存區零值重置 (ZDR zero_() 清毀)
            ZDR->>ZDR: 斷言弱引用回收 (WeakRef is None)
            ZDR->>ZDR: 寫入 Git Audit Hash 與 S3/Local 存證 JSON
            Critic-->>Client: 200 OK (傳回具身感知狀態與時空位姿錨點)
        end
    end
```

### 圖三：動態數值與阻尼狀態轉移圖 (Dynamic Numerical Damping State Machine)

```mermaid  
stateDiagram-v2
    [*] --> IngressNorm : 感知張量注入
    
    state IngressNorm {
        [*] --> CheckQuaternion
        CheckQuaternion --> Normalize : ||q|| ≠ 1.0 (容差範圍內)
        Normalize --> Validated
        CheckQuaternion --> Validated : ||q|| == 1.0
        CheckQuaternion --> RejectAnomaly : ||q|| == 0 或含有 NaN
    }

    RejectAnomaly --> [*] : 拋出異常並拒絕

    Validated --> NormalDenoise : 注入計算流 (VRAM < 50GB)
    
    state NormalDenoise {
        [*] --> EpipolarCheck
        EpipolarCheck --> CurvatureTracking : 幾何殘差 e ≤ 0.08
    }

    NormalDenoise --> OutlierDrift : 偵測到幾何殘差 0.08 < e ≤ 0.15 或擾動
    
    state OutlierDrift {
        [*] --> ApplyDamping
        ApplyDamping --> DampingSteep : 注入 1.35x 幾何測地阻尼
        DampingSteep --> EvaluateResidual : 重新投影驗證
    }

    OutlierDrift --> NormalDenoise : 殘差降回 e ≤ 0.08 (幾何校正成功)
    OutlierDrift --> SevereDivergence : 連續 3 幀殘差 e > 0.15 或檢測到爆發性奇異

    state SevereDivergence {
        [*] --> CircuitBreakTrigger
        CircuitBreakTrigger --> FreezePose : 凍結前一穩定狀態
        FreezePose --> FallbackSafeState : 退避至 IMU 死推 (Dead Reckoning)
    }

    SevereDivergence --> ZDRExecution : 觸發物理隔離銷毀
    NormalDenoise --> ZDRExecution : 單次計算週期常態完成
    
    state ZDRExecution {
        [*] --> ZeroTensors
        ZeroTensors --> ClearWeakRefs : Tensor.zero_() 物理擦除
        ClearWeakRefs --> AuditLogged : 驗證 RefCount == 0 並記錄日誌
    }

    ZDRExecution --> [*] : 完成閉環並釋放佔用  
```

### 圖四：安全邊界、顯存熔斷與幾何防護隔離圖 (Safety Boundaries & Circuit Breaker)

```mermaid   
graph LR
    subgraph SafetyBoundaries["[安全幾何與數值防護邊界]"]
        SB_Quat["四元數模長邊界<br/>1.0 - 1e-4 ≤ ||q|| ≤ 1.0 + 1e-4"]
        SB_Epi["對極幾何誤差容差<br/>e = x2^T E x1 ≤ 0.08"]
        SB_Damp["動態阻尼係數邊界<br/>1.00x ≤ λ ≤ 1.35x"]
    end

    subgraph MemoryBoundaries["[顯存警戒與硬體保護區間]"]
        MB_Safe["常態安全運行區<br/>VRAM < 45.0 GB"]
        MB_Warn["高負載阻尼警戒區<br/>45.0 GB ≤ VRAM < 50.0 GB"]
        MB_Trip["硬體熔斷閾值<br/>VRAM ≥ 50.0 GB (Hard Limit)"]
    end

    subgraph FaultIsolation["[故障隔離與逃生機制]"]
        FI_Fallback["IMU 慣性退避通道<br/>(Fallback Dead Reckoning)"]
        FI_Freeze["位姿鎖死緩衝<br/>(Pose Lock Buffer)"]
        FI_ZDR["ZDR 強制銷毀引擎<br/>(Physical Memory Wipe)"]
    end

    SB_Quat -->|模長失真 / 奇異點| FI_Fallback
    SB_Epi -->|e > 0.08| SB_Damp
    SB_Damp -->|超限發散 e > 0.15| FI_Freeze

    MB_Safe -->|正常分配| MB_Warn
    MB_Warn -->|顯存激增阻斷| MB_Trip
    MB_Trip -->|觸發即時熔斷| FI_ZDR

    FI_Freeze --> FI_ZDR
    FI_Fallback --> FI_ZDR
```
---

### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 核心監控指標 (Metric) | 正常規格 (Nominal Spec) | 臨界超標門檻 (Critical Boundary) | 自動防禦處置動作 (Action) | Fallback 逃生路徑 (Fallback Protocol) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | 四元數姿態模長 `||q||` | `||q|| = 1.0 ± 1e-6` | `||q|| - 1.0 > 1e-4` 或含 NaN/Inf | 強制執行片上 L2-Norm 正規化；若為奇異值則直接中斷接收 | 拒收畸變幀，復用前一歷史幀位姿並發出 Warn Flag |
| **Phase 1: Ingress** | 傳感器時鐘漂移 `delta_t` | `delta_t <= 5 ms` (同步幀) | `delta_t > 20 ms` (高延遲丟包) | 啟動時間戳非線性插值補償 (Timestamp Linear Interp) | 標記此幀為不信任資料，降級僅使用高頻 IMU 數值 |
| **Phase 2: Staging** | 顯存總量佔用 (`vram_peak`) | 32.0 GB ~ 42.0 GB | **50.0 GB (硬性熔斷紅線)** | 啟動張量分配攔截，凍結新進 Batch，強制清空臨時緩存 | 觸發顯存熔斷 (Tripwire Broken)，轉向本機 CPU 記憶體分流暫存 |
| **Phase 2: Staging** | 顯存單次激增量 `delta_vram` | `<= 1.5 GB / step` | `> 3.5 GB / step` (異常陡增) | 阻斷 Staging 記憶體複製，拒絕該 Kernel Stream 啟動 | 放棄當前感知超分辨率細化，維持低分辨率 Base 特徵   