# PHANToM Grid 技術白皮書：ppm-redundancy-vault
**模組代號** : PG-MOD-08-VAULT
**架構階層** : 04_功能模組庫_Level2_Modules/ppm_vault/ / 01_頂層總綱與架構_Specs
**上游依賴** : dynamic-physics-critic (PG-MOD-04), swarm_consensus (PG-MOD-07), genesis_rom_seed (Level 1)
**下游介面** : 05_中樞大腦與路由 (titan_orchestrator.py), 全域分散式 ZDR 實體銷毀器, 95ms 原地災備復原環
**規範版本** : v2.4.0-phantom

---

### 圖一：系統總體架構與拓撲圖 (graph TD)

```mermaid
graph TD
    subgraph IngressInputs["[多模態狀態輸入與快照觸發源]"]
        StateIn["全域 DiT 潛空間狀態 (Latents Snapshot)"]
        PoseIn["4D 時空錨定姿態流 (Trajectory Log)"]
        CriticSig["Critic 異常與健康指標 (Anomaly Flags)"]
        SeedIn["Genesis ROM 不可逆創生種子 (Level 1 Seed)"]
    end
    subgraph Phase1["[Phase 1: Ingress & Nonce Invariant Guard]"]
        P1_Gate{"Pydantic V2 狀態驗證閘門 & Nonce 嚴格單調遞增檢查"}
        P1_CryptoSeal["Ed25519 狀態簽章核驗 & 時間戳防重放標註"]
        P1_RingRing["無鎖 PPM 環形佇列 (Lock-Free Snapshot Queue)"]
    end
    subgraph Phase2["[Phase 2: Staging & Triple-Redundancy Staging]"]
        VRAM_VaultGuard{"全域 50GB 顯存熔斷哨兵 (快照暫存不得超出 45GB)"}
        P2_DiffStaging["增量差異差分池 (Delta-State Pool) (零拷貝 Pinned Memory)"]
        P2_Tripwire["快照激增阻斷器 (Eviction Tripwire: 阻斷 OOM)"]
    end
    subgraph Phase3["[Phase 3: Compute - 95ms 原地復原與差分仲裁]"]
        Engine_Rollback["95ms 原地狀態復原引擎 (In-Place Snapshot Rollback)"]
        Engine_Verify["SHA-256 跨節點狀態指紋樹 (Merkle Tree Consensus)"]
        Engine_Damping{"差分發散 FSM 仲裁器 (Delta Residual e_vault)"}
        Engine_Rollback --> Engine_Verify
        Engine_Verify --> Engine_Damping
    end
    subgraph Phase4["[Phase 4: Governance - 分散式 ZDR 物理銷毀與 WORM 審計]"]
        ZDR_PhysicalWipe["ZDR 不可逆物理清零銷毀器 (Cross-Node .zero_() 抹除)"]
        WeakRef_Barrier{"弱引用歸零斷言閘門 (assert weakref is None)"}
        WORM_Audit["不可篡改 WORM 存證鏈 + Git Commit Hash 溯源日誌"]
        ZDR_PhysicalWipe --> WeakRef_Barrier
        WeakRef_Barrier --> WORM_Audit
    end
    StateIn --> P1_Gate
    PoseIn --> P1_Gate
    CriticSig --> P1_Gate
    SeedIn --> P1_Gate
    P1_Gate -->|驗證通過| P1_CryptoSeal
    P1_CryptoSeal --> P1_RingRing
    P1_RingRing --> VRAM_VaultGuard
    VRAM_VaultGuard -->|< 50.0 GB| P2_DiffStaging
    VRAM_VaultGuard -->|>= 50.0 GB| P2_Tripwire
    P2_Tripwire -->|觸發緊急熔斷| ZDR_PhysicalWipe
    P2_DiffStaging --> Engine_Rollback
    Engine_Damping -->|e <= 0.08 正常| ZDR_PhysicalWipe
    Engine_Damping -->|0.08 < e <= 0.15| ZDR_PhysicalWipe
    Engine_Damping -->|e > 0.15 破裂| Engine_Rollback
```

---

### 圖二：全生命週期時序互動流向圖 (sequenceDiagram)

```mermaid
sequenceDiagram
    autonumber
    actor Orchestrator as 泰坦中樞調度器 (Titan Orchestrator)
    participant GW as 保險庫入口閘門 (Phase 1 Ingress)
    participant Guard as 快照顯存哨兵 (VRAMGuard)
    participant Staging as 差分暫存池 (Phase 2 Staging)
    participant Engine as 95ms 原地復原引擎 (Phase 3 Compute)
    participant Arbiter as 差分仲裁狀態機 (Vault FSM)
    participant ZDR as 分散式物理銷毀與 WORM 審計 (Phase 4)
    Orchestrator->>GW: 提交運行時全域狀態快照 (Latents, Pose, Nonce)
    GW->>Guard: 輪詢保險庫顯存佔用水位 (上限 50.0 GB)
    alt 顯存佔用 >= 50.0 GB 或 Nonce 倒退 (重放攻擊)
        Guard-->>GW: 拋出狀態污染 / 顯存飽和異常 (422 / 503)
        GW->>ZDR: 強制執行無效暫存物理清毀
        ZDR-->>Orchestrator: 拒絕快照並切換至單節點安全降級
    else 顯存受控且 Nonce 遞增健康
        Guard->>Staging: 置備 Pinned Memory 差分槽位 (Delta Allocation)
        Staging->>Engine: 建立非阻塞快照索引點 (Checkpoint Genesis)
        Note over Engine: 監控全域運行時；若偵測到崩潰則於 95ms 內原地復原
        Engine->>Arbiter: 提交狀態一致性殘差 (e_vault)
        alt 狀態健康 (e_vault <= 0.08)
            Arbiter->>Arbiter: 判定正常，維持 1.0x 標準增益
        else 狀態微幅抖動 (0.08 < e_vault <= 0.15)
            Arbiter->>Arbiter: 施加 1.35x 剛性幾何阻尼修復
        else 狀態嚴重破裂 (e_vault > 0.15 或內存損壞)
            Arbiter->>Engine: 觸發 95ms 原地回滾至最後安全 Checkpoint
        end
        Arbiter->>ZDR: 快照生命週期結束，發起物理銷毀
        ZDR->>ZDR: 跨節點中介快照 buffer 原地 zero_() 填零
        ZDR->>ZDR: 斷言弱引用回收 (assert ref is None)
        ZDR->>ZDR: 簽署 SHA-256 狀態防篡改指紋與 WORM 存證
        ZDR-->>Orchestrator: 200 OK 簽發保險庫封存審計收執
    end
```

---

### 圖三：動態數值與阻尼狀態轉移圖 (stateDiagram-v2)

```mermaid
stateDiagram-v2
    [*] --> VAULT_STANDBY : 保險庫啟動 / Genesis ROM 種子錨定
    VAULT_STANDBY --> INGRESS_VERIFY : 接收全域狀態快照
    INGRESS_VERIFY --> SNAPSHOT_STAGING : Nonce 遞增且顯存 < 50GB
    INGRESS_VERIFY --> VAULT_CIRCUIT_TRIP : 顯存超標 (>=50GB) 或重放攻擊
    state SNAPSHOT_STAGING {
        [*] --> DeltaAlloc : 差分分配
        DeltaAlloc --> CheckpointSeal : SHA-256 雜湊封存
    }
    SNAPSHOT_STAGING --> NOMINAL_SECURED : 殘差 e <= 0.08 (狀態完全對齊)
    SNAPSHOT_STAGING --> VAULT_DAMPING : 0.08 < e <= 0.15 (幾何漂移)
    state VAULT_DAMPING {
        [*] --> ApplyDamp : 注入 1.35x 剛性阻尼修復因子
    }
    VAULT_DAMPING --> ROLLBACK_TRIGGER : 狀態發散 (e > 0.15) 或校驗失敗
    state ROLLBACK_TRIGGER {
        [*] --> InstantRestore : 啟動 95ms 原地回滾
        InstantRestore --> VerifyFallback : 恢復至最後已知安全錨點
    }
    NOMINAL_SECURED --> GOVERNANCE_ZDR : 存證成功
    VAULT_DAMPING --> GOVERNANCE_ZDR : 阻尼調整完成
    ROLLBACK_TRIGGER --> GOVERNANCE_ZDR : 回滾保護完成
    VAULT_CIRCUIT_TRIP --> GOVERNANCE_ZDR : 熔斷清毀處置
    state GOVERNANCE_ZDR {
        [*] --> WipeBuffers : 中介快照張量 zero_() 原地擦除
        WipeBuffers --> CheckWeakRef : 驗證 weakref is None (0.00MB 殘留)
        CheckWeakRef --> WriteAudit : 寫入 WORM 審計收執
    }
    GOVERNANCE_ZDR --> VAULT_STANDBY : 重置狀態機，等待下一輪快照
```

---

### 圖四：多狀態冗餘保險庫、安全邊界與防禦隔離圖 (graph LR)

```mermaid
graph LR
    subgraph VRAM_Safety_Boundaries["[顯存警戒與快照容量邊界]"]
        VS1["單節點快照軟預警: 45.0 GiB (90%)<br/>強制清理非必要歷史快照"]
        VS2["保險庫硬熔斷紅線: 50.0 GiB (100%)<br/>超標即刻拒絕寫入並熔斷"]
    end
    subgraph Vault_Integrity_Contract["[狀態完整性與復原邊界]"]
        VC1["原地災備復原時效: Latency <= 95ms"]
        VC2["狀態防重放檢查: Nonce_current > Nonce_prev"]
        VC3["跨卡狀態一致性殘差: e_vault <= 0.08"]
    end
    subgraph Vault_Isolation_Action["[防護隔離與處置動作]"]
        VIA1["1.35x 剛性阻尼衰減收縮"]
        VIA2["95ms 原地回滾至前一安全 Checkpoint"]
        VIA3["ZDR 物理清毀與 assert weakref is None 驗證"]
    end
    VS1 --> VIA1
    VS2 --> VIA3
    VC1 --> VIA2
    VC2 --> VIA3
    VC3 --> VIA1
```

---

### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 核心監控指標 (Metric) | 正常規格 (Nominal) | 臨界超標門檻 (Critical) | 自動防禦處置動作 (Action) | Fallback 逃生路徑 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | 快照暫存顯存水位 (ault_vram_peak) | <= 45.0 GiB | **> 50.0 GiB (硬熔斷)** | 觸發集群級硬熔斷，拒絕快照並阻斷注入 | 丟棄當前快照，維持前一安全持久化記錄 |
| **Phase 1: Ingress** | 快照序號防重放 (
once_diff) | Nonce_curr - Nonce_prev == 1 | Nonce_curr <= Nonce_prev | 判定為重放或亂序攻擊，立刻中斷封存 | 標記不可信攻擊幀，發出 Audit Alert |
| **Phase 2: Staging** | 差分暫存池分配模式 (lloc_mode) | 預分配固定顯存 (zero-alloc) | 偵測到動態 cudaMalloc 申請 | 攔截違規請求，強制使用預先鎖定差分池 | 循環重寫覆蓋靜態對稱環形緩衝區 |
| **Phase 3: Compute** | 原地災備復原延遲 (estore_latency) | <= 95 ms | > 95 ms (逾時風險) | 啟動非同步多線程差分映射加速回滾 | 降級為唯讀冷備份還原模式 |
| **Phase 3: Compute** | 狀態對齊幾何殘差 (e_vault) | e_vault <= 0.08 | ** .08 < e_vault <= 0.15** | 全保險庫集體施加 **1.35x 剛性阻尼衰減** | 連續 3 步超標則啟動 95ms 原地安全回滾 |
| **Phase 4: Governance** | 跨節點快照銷毀 (ef_count) | ssert weakref is None | 任何節點記憶體殘留 (ef is not None) | 全節點執行 .zero_() 就地置零、del、gc.collect() | 觸發硬性 Assert 終止管線防止洩漏 |
| **Phase 4: Governance** | 分散式狀態一致性 (udit_hash) | SHA-256 狀態指紋一致 | 指紋不一致 (抗分叉防衛觸發) | 標記狀態污染警報，阻斷 WORM 審計交付 | 丟棄異常特徵並回溯至上一一致性存證錨點 |
