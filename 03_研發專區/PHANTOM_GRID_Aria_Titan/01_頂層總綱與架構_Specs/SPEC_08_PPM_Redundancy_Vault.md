# PHANToM Grid 技術白皮書：PPM 多狀態冗餘金庫與分散式狀態審計 (PG-MOD-08-VAULT)

**模組代號**：PG-MOD-08-VAULT
**架構階層**：04_功能模組庫_Level2_Modules/ppm_redundancy_vault/
**上游依賴**：cluster_consensus_dvp (SPEC_07), dual_stream_ptp_aligner (SPEC_17), rust_sram_bridge (SPEC_18)
**下游介面**：nexus_master_brain (SPEC_13), flight_recorder_audit (SPEC_19)
**規範版本**：v2.6.0-phantom-titan
**安全等級**：ISO 26262 ASIL-D 狀態多副本不變量保險 / ZDR 0.00MB 物理銷毀 / WORM Merkle 審計
**法定落款**：[ RATIFIED & CO-SIGNED BY: 🎖️ COMMANDER JACK HU ✕ 👩‍💼 EXECUTIVE SECRETARY XIAOMI ]

---

### 📁 模組實體檔案結構樹狀圖 (方案 A: 架構抽屜宣告)

```text
PHANTOM_GRID_Aria_Titan\
├── 01_頂層總綱與架構_Specs\
│   └── SPEC_08_PPM_Redundancy_Vault.md          # [本檔案] PPM 多狀態冗餘金庫四圖一表白皮書
├── 02_基底元素庫_Level0_Elements\
│   └── ppm_ring_buffer_core.py                  # Level 0: PPM (Predictive Page Memory) 環形快照核心
├── 03_原子小配件_Level1_Parts\
│   └── merkle_state_tree.py                     # Level 1: Merkle 樹狀不可篡改狀態雜湊校驗配件
├── 04_功能模組庫_Level2_Modules\
│   └── ppm_redundancy_vault\
│       ├── __init__.py                          # 模組對外接口
│       ├── vault_spec.py                        # Level 2 軌道 B: 金庫合約規格、資料結構與臨界常數
│       ├── vault_runner.py                      # Level 2 軌道 A: 四階段狀態機、1.35x 剛性阻尼與 ZDR 覆寫
│       └── test_closure.py                      # Level 2: 三大工程閉環單元測試
└── 07_混沌門禁驗收_Level5_Tests\
    └── test_vault_e2e_isolation.py             # Level 5: 雙場景 1,500 次混沌壓測與快照銷毀驗收

```

### 圖一：系統總體架構與拓撲圖 (graph TD)

```mermaid
   graph TD
    IngressState["📥 叢集與中樞狀態幀 (State Snapshot Ingress)"] --> VRAMGuard["⚡ Phase 1: 顯存監視 (VRAMGuard < 45GB) & CRC64 檢驗"]
    
    subgraph VaultStorage["PPM 冗餘保險庫核心 (Level 2)"]
        VRAMGuard --> PrimarySlot["🧪 Primary Page (作用中主狀態頁面)"]
        VRAMGuard --> ShadowSlotA["🛡️ Shadow Page A (熱備援冗餘副本 A)"]
        VRAMGuard --> ShadowSlotB["🛡️ Shadow Page B (冷備援容災副本 B)"]
        
        PrimarySlot <--> MerkleEngine["📜 Merkle 樹狀一致性審計 (merkle_state_tree.py)"]
        ShadowSlotA <--> MerkleEngine
        ShadowSlotB <--> MerkleEngine
    end

    MerkleEngine -->|"雜湊一致 (e <= 0.08)"| CommitState["🏆 狀態固化提交 (State Confirmed)"]
    MerkleEngine -->|"微漂移 (0.08 < e <= 0.15)"| DampedReconcile["⚙️ 啟用 1.35x 狀態調和剛性阻尼"]
    MerkleEngine -->|"分叉破裂 (分差 > 0.15 連續 3 幀)"| PoisonLock["🚨 VAULT_FREEZE 毒丸抱閘鎖死"]

    CommitState --> Governance["Phase 4: ZDR 物理置零 (0.00MB) & WORM 審計收執簽發"]
    DampedReconcile --> Governance
    PoisonLock --> SafeFallback["ASIL-D 原地安全隔離 Safe-State"]

```

### 圖二：全生命週期時序互動流向圖 (sequenceDiagram)

```mermaid
   sequenceDiagram
    autonumber
    actor Brain as 🧠 泰坦中樞大腦 (SPEC_13)
    participant Demux as ⚡ gPTP 時間戳解複用
    participant Vault as 🛡️ PPM 保險庫狀態機 (Runner A)
    participant Merkle as 🌲 Merkle 審計核心 (Level 1)
    participant ZDR as 🔒 ZDR 物理銷毀引擎

    Brain->>Demux: 注入狀態快照封包 (Snapshot Frame, Payload <= 64KB)
    Demux->>Vault: 校驗 PTP 時鐘偏差 (|dt| <= 2.0ms)
    alt 時間偏差超標 > 2.0ms
        Vault->>Vault: 觸發逾時拋棄並切入單調計時器
    else 時間戳通過
        Vault->>Vault: 廣播分發至 Primary、Shadow A、Shadow B
        Vault->>Merkle: 觸發三副本雜湊比對 (Tri-State Merkle Tree)
        Merkle-->>Vault: 返回一致性殘差指標 e_vault
        alt e_vault <= 0.08 (標稱一致)
            Vault->>Vault: 標稱 1.0x 推進，解鎖狀態讀取
        else 0.08 < e_vault <= 0.15 (微發散)
            Vault->>Vault: 躍遷至 DAMPED_SYNC，強制施加 1.35x 阻尼衰減平滑
        else 分叉嚴重 (分差 > 0.15 連續 3 幀)
            Vault->>Vault: 觸發 VAULT_FREEZE 抱閘鎖死，下發安全停機
        end
        Vault->>Brain: 移交已確認無分叉狀態特徵 (Latency <= 0.01ms)
    end
    Vault->>ZDR: 觸發歷史中介換頁緩衝區物理銷毀
    ZDR->>ZDR: 雙重覆寫 (0xAA -> 0x00) 並斷言 weakref is None
    ZDR-->>Vault: 確證記憶體殘留 0.000000 MB，簽發 PG-RECEIPT-08

```

### 圖三：ASIL-D 狀態機躍遷圖 (stateDiagram-v2)

```mermaid
   stateDiagram-v2
    [*] --> VAULT_STANDBY: 保險庫通電初始化 / 三頁面靜態分配完成
    VAULT_STANDBY --> INGRESS_RECEIVE: 接收中樞狀態快照 (Capture <= 0.20ms)
    
    INGRESS_RECEIVE --> TRI_PAGE_CHECK: 時鐘偏差 <= 2.0ms 且 CRC64 通過
    INGRESS_RECEIVE --> FAULT_LOCK: 時鐘漂移 > 2.0ms 或 Payload > 64KB 損毀
    
    TRI_PAGE_CHECK --> DAMPED_RECONCILE: 副本殘差 0.08 < e <= 0.15 (啟用 1.35x 剛性阻尼)
    TRI_PAGE_CHECK --> ATOMIC_COMMIT: 副本標稱一致 (e <= 0.08, 1.0x 阻尼)
    
    DAMPED_RECONCILE --> ATOMIC_COMMIT: 阻尼平滑後狀態收斂
    DAMPED_RECONCILE --> VAULT_FREEZE: 連續 3 幀殘差 e > 0.15 (抱閘鎖死)
    
    ATOMIC_COMMIT --> GOVERNANCE_ZDR: 解鎖狀態對外授權 / 推進滾動版本號
    GOVERNANCE_ZDR --> VAULT_STANDBY: ZDR 物理銷毀 0.00MB 覆核，等待下一輪
    
    VAULT_FREEZE --> VAULT_STANDBY: 毒丸隔離並復位備援副本 (FTTI <= 50ms)

```

### 圖四：安全邊界、顯存熔斷與防禦隔離圖 (graph LR)
```mermaid
   graph LR
    subgraph VRAM_Ceiling["顯存天花板監控 (VRAMGuard)"]
        V1["軟告警線: <= 45.0 GiB (90%)<br/>觸發過期歷史快照垃圾清理"]
        V2["硬熔斷線: > 50.0 GiB (100%)<br/>硬性拒絕新狀態寫入，凍結頁面"]
    end

    subgraph Consistency_Boundaries["數值與一致性邊界"]
        B1["單幀狀態負載: Payload <= 64 KB"]
        B2["時鐘偏差容差: clock_skew <= 2.0 ms"]
        B3["三副本雜湊分歧: e <= 0.08 (警戒 0.15)"]
        B4["Merkle 樹驗證: 100% 根雜湊一致"]
    end

    subgraph Protective_Actions["防禦處置動作"]
        P1["1.35x 剛性阻尼狀態平滑衰減"]
        P2["VAULT_FREEZE 抱閘鎖死與單機降級"]
        P3["ZDR 雙重覆寫 (0xAA -> 0x00) 原地置零"]
        P4["WORM 審計: SHA-256 不可篡改收執簽發"]
    end

    Consistency_Boundaries --> Protective_Actions
    VRAM_Ceiling --> Protective_Actions

```

---

### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 核心監控指標與變數合約 | 標稱標準規格 (Nominal) | 臨界超標門檻 (Critical Limit) | 自動防禦處置動作 (Action) | Fallback 逃生路徑 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress**<br/>狀態快照進港 | **狀態封包大小**<br/>(`payload_bytes`) | <= 32 KB | **> 64 KB**<br/>(非預期封包膨脹) | 硬阻斷拋出 PayloadOverflowError，拒絕寫入保險庫。 | 丟棄該幀並沿用前一穩定版本 |
| **Phase 1: Ingress**<br/>時空同步門禁 | **時間戳偏差**<br/>(`clock_skew_ms`) | <= 0.50 ms | **> 2.00 ms**<br/>(失去硬時鐘同步) | 標記該快照時間不可信，觸發時序丟棄。 | 退回單調計時器並通報告警 |
| **Phase 2: Staging**<br/>顯存安全天花板 | **保險庫顯存佔用**<br/>(`vram_peak_gb`) | <= 45.0 GiB | **> 50.0 GiB**<br/>(觸發顯存暴走硬牆) | 觸發看門狗熔斷，強制拒絕分配新緩衝區，執行緊縮垃圾回收。 | 降級為唯讀防禦模式 |
| **Phase 3: Compute**<br/>狀態一致性阻尼 | **三副本殘差指標**<br/>(`vault_drift_e`) | e <= 0.08 | **0.08 < e <= 0.15**<br/>(副本間產生微發散) | 啟動自適應剛性阻尼，強制施加 **1.35x 阻尼衰減** 縮小更動步伐。 | 狀態平滑過渡並日誌警報 |
| **Phase 3: Compute**<br/>防分叉抱閘鎖死 | **連續分歧超標**<br/>(`drift_breach_count`) | 連續超標 < 3 幀 | **e > 0.15 連續 3 幀**<br/>(狀態副本嚴重分叉) | 觸發 VAULT_FREEZE 抱閘鎖死，切斷狀態輸出，下發安全停機。 | 切入 ASIL-D 安全原地煞停模式 |
| **Phase 4: Governance**<br/>記憶體物理銷毀 | **ZDR 快照緩衝殘留**<br/>(`zdr_residual_quota`) | 0.00 MB<br/>(`ref is None`) | **> 0.00 MB**<br/>(`ref is not None`) | 執行雙重覆寫 (0xAA -> 0x00) 原地置零，強制 gc.collect() 銷毀。 | 觸發硬性 Assert 阻斷進程 |
| **Phase 4: Governance**<br/>審計合法性驗證 | **WORM 存證簽章**<br/>(`sha256_audit_seal`) | SHA-256 雜湊有效 | 雜湊校驗不符 / 分叉 | 阻斷狀態交付，簽發 WORM 事故存證日誌，通報海關拒簽。 | 凍結輸出並切入審計模式 |