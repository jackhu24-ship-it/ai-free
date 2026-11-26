# PHANToM Grid 技術白皮書：ppm-redundancy-vault
**模組代號**：PG-MOD-08-VAULT  
**模組名稱**：多狀態冗餘保險庫、快照復原與分散式 ZDR 物理審計引擎 (PPM Redundancy Vault & Snapshot Recovery Engine)  
**架構階層**：`04_功能模組庫_Level2_Modules/ppm_vault/` (或 `ppm_redundancy_vault/`)  
**上游依賴**：泰坦中樞大腦 (SPEC_13), 物理 Critic (SPEC_04)  
**下游介面**：叢集時鐘同步器 (SPEC_11), 邊緣自適應控制器 (SPEC_12), 終端戰情儀表板 (SPEC_16)  
**規範版本**：v2.5.0-phantom-titan  
**安全等級**：ISO 26262 ASIL-D 零資料遺失 / 抗崩潰復原延遲 <= 95ms  
**物理銷毀**：0.00 MB ZDR 雙程位元置零 (0xAA -> 0x00)  
**審計鋼印**：`PG-RECEIPT-VAULT-0x7C8E2A4F1D9B0802`  
**法定落款**：[ 🎖️ COMMANDER JACK HU ✕ 👩‍💼 EXECUTIVE SECRETARY XIAOMI ]  

---

### 📁 模組實體檔案結構樹狀圖 (架構抽屜宣告)

```text
PHANTOM_GRID_Aria_Titan/
├── 01_頂層總綱與架構_Specs/
│   ├── SPEC_08_PPM_Redundancy_Vault.md         # [本檔案] 多狀態冗餘保險庫四圖一表白皮書
│   └── docs/blueprints/SPEC_08_PPM_Redundancy/ # 原始藍圖抽屜 (fig1~4 & table1)
├── 04_功能模組庫_Level2_Modules/
│   └── ppm_vault/
│       ├── ppm_vault_spec.py                   # Level 2 軌道 B: 金庫合約與狀態規範
│       ├── ppm_vault_runner.py                 # Level 2 軌道 A: TMR 三通道表決與增量 WAL 快照
│       └── task_spec.yaml                      # 工單宣告與門禁定義
└── 07_混沌門禁驗收_Level5_Tests/
    └── test_vault_e2e.py                       # Level 5: 1,500 次混沌壓測與 ZDR 銷毀驗收
```

---

### 圖一：系統總體架構與拓撲圖 (`graph TD`)

```mermaid
graph TD
    subgraph L0_State_Ingress["[L0: 泰坦狀態輸入流]"]
        State_Stream["高頻位姿與動力學狀態流<br/>(1kHz State Stream)"]
        Tx_Batch["WAL 預寫日誌事務包<br/>(Write-Ahead Logging Tx)"]
    end
    subgraph L1_TMR_Vault["[L1: 三重模組冗餘與同態校驗核]"]
        Vault_Bank_A["金庫通道 A (Primary Active)"]
        Vault_Bank_B["金庫通道 B (Secondary Active)"]
        Vault_Bank_C["金庫通道 C (Shadow Witness)"]
        TMR_Voter["多數決多通道表決器<br/>(2-out-of-3 同態雜湊對齊)"]
    end
    subgraph L2_Snapshot_Storage["[L2: 增量快照與 WAL 物理隔離池]"]
        WAL_Ring_Buffer["無鎖環形 WAL 暫存隊列<br/>(Zero-Alloc Circular Ring)"]
        Incremental_Snap["增量快照引擎 (Copy-on-Write)"]
        FTTI_Watchdog["FTTI <= 50ms 狀態快照看門狗"]
    end
    subgraph L3_Governance["[L3: 物理銷毀與防偽存證金庫]"]
        ZDR_Purge["ZDR 雙重位元覆寫 (0xAA -> 0x00)"]
        WeakRef_Gate["弱引用斷言 (assert weakref is None)"]
        WORM_Vault["WORM-VAULT SHA-256 存證鋼印"]
    end
    State_Stream --> Tx_Batch
    Tx_Batch --> Vault_Bank_A
    Tx_Batch --> Vault_Bank_B
    Tx_Batch --> Vault_Bank_C
    Vault_Bank_A --> TMR_Voter
    Vault_Bank_B --> TMR_Voter
    Vault_Bank_C --> TMR_Voter
    TMR_Voter -->|同態雜湊一致| WAL_Ring_Buffer
    WAL_Ring_Buffer --> Incremental_Snap
    TMR_Voter -->|狀態分叉歧異| FTTI_Watchdog
    Incremental_Snap --> ZDR_Purge
    FTTI_Watchdog --> ZDR_Purge
    ZDR_Purge --> WeakRef_Gate
    WeakRef_Gate --> WORM_Vault
```

---

### 圖二：全生命週期時序互動流向圖 (`sequenceDiagram`)

```mermaid
sequenceDiagram
    autonumber
    actor Nexus as 泰坦中樞大腦 (Nexus Core)
    participant Vault as 冗餘金庫網關 (vault_runner)
    participant TMR as TMR 三重表決器
    participant WAL as 增量快照 WAL 引擎
    participant Critic as 物理 Critic (MOD-04)
    participant ZDR as ZDR 物理銷毀引擎
    participant WORM as WORM 存證金庫

    Nexus->>Vault: 1. 提交關鍵位姿狀態事務 (Commit State Tx)
    Vault->>Critic: 2. 幾何收斂性預先核驗
    Critic-->>Vault: 3. 測地曲率驗證合規 (e <= 0.08)
    Vault->>TMR: 4. 並行分發狀態至 A/B/C 三通道並收集同態摘要
    activate TMR
    alt 三通道同態哈希完全一致 (3/3 Consensus, Skew <= 1.0ms)
        TMR-->>Vault: 5A. 簽發 TMR 完美一致性證明 (Strict Sync)
        Vault->>WAL: 6A. 寫入增量 WAL 零拷貝環形池 (O(1) Flush)
        WAL-->>Nexus: 7A. 交付 COMMITTED 狀態落盤回執
    else 單通道微偏離 (2/3 Majority, 漂移差值 <= 1.35x)
        TMR-->>Vault: 5B. 標記單通道降級，注入 1.35x 幾何平滑補償
        Vault-->>Nexus: 6B. 返回 DAMPED 降級同步警報
    else 雙通道嚴重分叉或校驗失敗 (<2/3 或逾時)
        TMR-->>Vault: 5C. 裁定狀態分裂，觸發 ASIL-D 硬熔斷抱閘
        Vault-->>Nexus: 6C. 下達 EMERGENCY_TRIPPED 狀態回滾
    end
    deactivate TMR
    Nexus->>ZDR: 8. 狀態落盤完成，銷毀事務暫存區
    activate ZDR
    ZDR->>ZDR: 9. 雙重位元覆寫 (0xAA -> 0x00)，驗證 weakref is None
    ZDR-->>Nexus: 10. 簽發 0.00 MB 零殘留銷毀回執
    deactivate ZDR
    Nexus->>WORM: 11. 提交狀態快照審計鏈
    activate WORM
    WORM->>WORM: 12. 簽署 SHA-256 數位鋼印
    WORM-->>Nexus: 13. 返回 PG-RECEIPT-VAULT 權威收執碼
    deactivate WORM
```

---

### 圖三：動態數值與阻尼狀態轉移圖 (`stateDiagram-v2`)

```mermaid
stateDiagram-v2
    [*] --> VAULT_STANDBY: 系統初始化 / 三通道內存池預分配 / WAL 游標校準
    VAULT_STANDBY --> STATE_INGRESS: 接收狀態事務包
    
    state STATE_INGRESS {
        [*] --> VerifyDigest
        VerifyDigest --> DispatchTMR: 事務簽章合法
        VerifyDigest --> RejectMalformed: 格式畸形或非法寫入
        DispatchTMR --> CollectVotes: 並行收集 A/B/C 三通道哈希
    }
    
    STATE_INGRESS --> VAULT_COMMITTED: 3/3 完美一致且耗時 <= 1.0ms
    STATE_INGRESS --> DAMPED_DEGRADED: 2/3 通道通過 (單通道漂移阻尼)
    STATE_INGRESS --> EMERGENCY_TRIPPED: < 2/3 通道通過 (多通道分裂熔斷)
    
    state DAMPED_DEGRADED {
        [*] --> ResyncFaultyBank: 隔離異常通道並執行熱重同步
        ResyncFaultyBank --> MonitorDivergence: 連續追蹤 3 幀偏差
    }
    
    DAMPED_DEGRADED --> VAULT_COMMITTED: 故障通道重同步成功，重返標稱
    DAMPED_DEGRADED --> EMERGENCY_TRIPPED: 連續 3 幀未收斂，升級熔斷抱閘
    
    state EMERGENCY_TRIPPED {
        [*] --> FreezeStatePool: 凍結全域狀態金庫寫入 (E-STOP=True)
        FreezeStatePool --> RollbackWAL: 執行 WAL 事務二階段安全回滾
    }
    
    VAULT_COMMITTED --> ZDR_GOVERNANCE: 增量快照交付結算完畢
    DAMPED_DEGRADED --> ZDR_GOVERNANCE: 降級輪次結算完畢
    EMERGENCY_TRIPPED --> ZDR_GOVERNANCE: 回滾與故障處置完畢
    
    state ZDR_GOVERNANCE {
        [*] --> BitwiseScrub: 雙程物理覆寫 (0xAA -> 0x00)
        BitwiseScrub --> AssertZeroResidual: assert weakref is None (0.00MB)
        AssertZeroResidual --> SealSHA256: 簽署 WORM-VAULT 數位鋼印
    }
    
    ZDR_GOVERNANCE --> VAULT_STANDBY: 推進至下一狀態快照週期
```

---

### 圖四：安全邊界、顯存熔斷與幾何防護隔離圖 (`graph LR`)

```mermaid
graph LR
    subgraph Rigid_Hard_Ceilings["[剛性物理硬邊界 (Hard Ceilings)]"]
        HC1["TMR 同態表決紅線: 通道一致性 >= 2/3"]
        HC2["單輪 WAL 落盤時延: Latency <= 2.0 ms"]
        HC3["車規容錯時間間隔: FTTI <= 50.0 ms"]
        HC4["狀態分叉零容忍度: 嚴格 0 歧異寫入"]
        HC5["記憶體物理殘留容忍: 嚴格 0.00 MB"]
    end
    
    subgraph Defense_Mechanisms["[自適應防禦處置機制 (Defenses)]"]
        DM1["TMR 三重同態哈希交叉對齊表決核"]
        DM2["無鎖環形零拷貝共享暫存池 (Zero-Alloc)"]
        DM3["單通道偏差 1.35x 剛性幾何阻尼隔離補償"]
        DM4["E-STOP 全域金庫抱閘與 WAL 安全回滾"]
        DM5["0xAA -> 0x00 雙重覆寫物理置零 (ZDR Purge)"]
    end
    
    subgraph Audit_Mastering["[權威存證與審計金庫 (Vault)]"]
        AM1["WORM-VAULT-SHA256 不可篡改數位指紋"]
        AM2["狀態快照全鏈路決策審計日誌"]
        AM3["PG-RECEIPT-VAULT 官方審計收執鋼印"]
    end
    
    HC1 --> DM1
    HC2 --> DM2
    HC3 --> DM4
    HC4 --> DM3
    HC5 --> DM5
    DM1 --> AM2
    DM2 --> AM2
    DM3 --> AM1
    DM4 --> AM1
    DM5 --> AM3
```

---

### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 核心監測指標與變數 | 標稱標準規格 (Nominal) | 臨界超標門檻 (Critical Limit) | 自動防禦處置動作 (Action) | Fallback 逃生路徑 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | 事務摘要校驗 (`tx_digest_valid`) | 100% 通過 SHA-256 校驗 | 哈希損壞或未授權寫入 | 拒絕事務記錄異常來源 | 阻斷連線通道拋出安全異常 |
| **Phase 1: Ingress** | TMR 多通道表決一致率 (`tmr_agreement_ratio`) | 3/3 (100% 完美一致) | $< 2/3$ ($< 67\%$) 無法達成多數決 | 拒絕推進狀態機觸發回滾 | 保持上一輪確認系統位姿狀態 |
| **Phase 2: Staging** | WAL 環形池落盤延遲 (`wal_flush_latency_ms`) | $\le 0.5\text{ ms}$ 微秒轉發 | $> 1.0\text{ ms}$ 且 $\le 2.0\text{ ms}$ 隊列積壓 | 注入 1.35x 剛性時間窗擴展阻尼平滑 | 採用環形緩衝最後已知快照快取 |
| **Phase 3: Compute** | 通道狀態幾何漂移差值 (`channel_drift_delta`) | $\delta \le 0.02$ 緊密對齊 | $0.02 < \delta \le 0.08$ 單通道微偏離 | 隔離微偏離通道啟動 1.35x 幾何補償 | 降級為雙通道主備監控模式 |
| **Phase 3: Compute** | 車規安全熔斷反應時間 (`vault_ftti_latency_ms`) | $\le 15.0\text{ ms}$ 即時反應 | $> 50.0\text{ ms}$ 超出 ASIL-D 上限 | 觸發硬熔斷抱閘 `E-STOP=True` 全域凍結 | 鎖死全車伺服切入安全孤島模式 |
| **Phase 4: Governance**| 金庫緩衝區殘留量 (`vault_buffer_residual_mb`) | 0.00 MB (`ref is None`) | $> 0.00\text{ MB}$ 記憶體殘留 | 執行 0xAA->0x00 雙重覆寫清零強制 GC | 拋出 CRITICAL 終止進程防止洩漏 |
| **Phase 4: Governance**| WORM 存證金庫數位鋼印 (`vault_worm_audit_hash`) | SHA-256 通過 | 外部篡改或指紋不符 | 鎖死控制器匯流排拒絕派發 | 終止通訊並觸發告警自毀 |