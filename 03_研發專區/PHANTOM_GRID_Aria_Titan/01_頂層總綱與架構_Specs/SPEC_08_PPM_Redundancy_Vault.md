# PHANToM Grid 技術白皮書：PPM 冗餘災備與回滾保險庫 (PG-MOD-08-VAULT)

**模組代號**：PG-MOD-08-VAULT
**抽屜路徑**：04_功能模組庫_Level2_Modules/ppm_vault/
**規範版本**：v2.4.0-phantom

---

### 圖一：系統總體架構與拓撲圖

```mermaid
graph TD
    Client["DiT Global Engine"] --> Ingress["Phase 1: Ingress Gateway"]
    Ingress --> Staging["Phase 2: Static Differential Ring Pool"]
    Staging --> Phase3["Phase 3: Rollback FSM (Latency <= 95ms)"]
    Phase3 --> GovernanceChain["Phase 4: Governance & WORM Vault Log"]

```

### 圖二：全生命週期時序圖 (End-to-End Lifecycle Sequence)

```mermaid

sequenceDiagram
    autonumber
    participant Engine as DiT 運算引擎
    participant Gateway as Phase 1: Ingress 閘門
    participant Staging as Phase 2: 差分暫存環形池
    participant Arbiter as Phase 3: 95ms 回滾仲裁器
    participant ZDR as Phase 4: ZDR 物理清零中樞

    Note over Engine,ZDR: [快照週期啟動 (ASIL-D 零腦裂持久化)]
    Engine->>Gateway: 注入 Nonce、時間戳與狀態向量 (vec)
    Gateway->>Gateway: 檢查 Nonce 單調遞增 (Nonce_curr > Nonce_prev)
    Gateway->>Gateway: 檢查顯存硬紅線 (< 50.0 GiB)
    
    alt Nonce 回退 (重放攻擊) 或 顯存 >= 50GB
        Gateway-->>Engine: 拋出 Meltdown / Replay 熔斷拒絕異常
    else 檢查通過
        Gateway->>Staging: 存入 32 步靜態環形暫存池 (Ring Buffer)
        Staging-->>Arbiter: 提交狀態差分特徵與殘差 e
        
        alt 幾何殘差 e <= 0.08 (正常狀態)
            Arbiter-->>Engine: 保持 1.0x 正常阻尼運算
        else 0.08 < e <= 0.15 (輕度漂移)
            Arbiter-->>Engine: 切換 1.35x 剛性幾何阻尼衰減
        else e > 0.15 (嚴重狀態破裂)
            Arbiter->>Staging: 觸發快照原地指針回滾 (In-Place Rollback)
            Staging-->>Arbiter: 還原最後安全快照 (延遲 <= 95ms)
            Arbiter-->>Engine: 輸出回滾狀態並設定 2.0x 安全阻尼
        end

        Engine->>ZDR: 觸發暫存緩衝區物理銷毀
        ZDR->>ZDR: 記憶體就地清零 (.zero_()) 並斷言 weakref is None
        ZDR-->>Engine: 簽發 WORM-VAULT-N{Nonce}-{SHA256} 審計收執
    end

```

### 圖三：動態數值與阻尼狀態圖 (State Dynamics & Damping Control)

```mermaid
stateDiagram-v2
    [*] --> VAULT_STANDBY: 保險庫初始化 / 32 步環形池預分配
    
    VAULT_STANDBY --> INGRESS_VERIFY: 接收快照請求
    INGRESS_VERIFY --> VAULT_CIRCUIT_TRIP: VRAM >= 50.0GB 或 Nonce 倒退 (熔斷阻斷)
    INGRESS_VERIFY --> SNAPSHOT_STAGING: Nonce 遞增且顯存安全

    state SNAPSHOT_STAGING {
        [*] --> CheckResidual
        CheckResidual --> NOMINAL_SECURED: e <= 0.08 (1.0x 阻尼，快照確認)
        CheckResidual --> VAULT_DAMPING: 0.08 < e <= 0.15 (1.35x 剛性阻尼介入)
        CheckResidual --> ROLLBACK_TRIGGER: e > 0.15 (狀態異常破裂)
    }

    ROLLBACK_TRIGGER --> IN_PLACE_ROLLBACK: 啟動 95ms 原地指針快速回溯
    IN_PLACE_ROLLBACK --> NOMINAL_SECURED: 回滾完成 (阻尼=2.0x, 延遲<=95ms)

    NOMINAL_SECURED --> GOVERNANCE_ZDR
    VAULT_DAMPING --> GOVERNANCE_ZDR

    state GOVERNANCE_ZDR {
        [*] --> InPlaceZero: 暫存字節雙重置零
        InPlaceZero --> WeakrefAssert: assert weakref is None
        WeakrefAssert --> SealWORM: 簽發 SHA-256 WORM 存證
    }

    GOVERNANCE_ZDR --> VAULT_STANDBY: 進入下一快照週期

```

### 圖四：安全邊界、顯存熔斷與排版隔離圖 (Security Boundaries & Circuit Breaker)

```mermaid
graph LR
    subgraph Ingress_Security["[Ingress 安全防禦邊界]"]
        IS1["Nonce 單調遞增防護 (Nonce > last_nonce)"]
        IS2["顯存硬熔斷紅線: 50.0 GiB"]
    end

    subgraph Storage_Envelope["[儲存容量與延遲邊界]"]
        SE1["歷史快照容量上限: 32 步深度 (環形自動淘汰)"]
        SE2["原地災備回滾預算: <= 95.0 ms (車規硬指標)"]
    end

    subgraph Numerical_Thresholds["[殘差與阻尼門檻]"]
        NT1["正常安全殘差: e <= 0.08 (1.0x 阻尼)"]
        NT2["輕微漂移殘差: 0.08 < e <= 0.15 (1.35x 剛性阻尼)"]
        NT3["嚴重破裂殘差: e > 0.15 (觸發 95ms 回滾 & 2.0x 阻尼)"]
    end

    subgraph Defense_Actions["[防禦處置動作]"]
        DA1["拒絕注入並拋出 ReplayAttackDetected"]
        DA2["拋出 VaultVRAMMeltdown 熔斷"]
        DA3["ZDR 物理清零與 weakref 歸零驗收"]
    end

    IS1 --> DA1
    IS2 --> DA2
    NT3 --> SE2
    SE2 --> DA3
```

---

### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 核心監控指標 (Metric) | 正常工作規格 (Nominal Spec) | 臨界超標門檻 (Critical Boundary) | 自動防禦處置動作 (Action) | Fallback 逃生路徑 (Fallback Protocol) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | 快照暫存顯存水位 | $\le 45.0\text{ GiB}$ | **$> 50.0\text{ GiB}$ (硬熔斷)** | 觸發集群級硬熔斷，拒絕快照並阻斷注入 | 丟棄當前快照，維持前一安全持久化記錄 |
| **Phase 1: Ingress** | 快照序號防重放 | $\text{Nonce}_{curr} > \text{Nonce}_{prev}$ | $\text{Nonce}_{curr} \le \text{Nonce}_{prev}$ | 判定為重放或亂序攻擊，立刻中斷封存 | 標記不可信攻擊幀，簽發 Audit Alert |
| **Phase 2: Staging** | 差分暫存池分配模式 | 預分配固定顯存 (zero-alloc) | 偵測到動態 `cudaMalloc` 申請 | 攔截違規請求，強制使用預先鎖定差分池 | 循環重寫覆蓋靜態對稱環形緩衝區 |
| **Phase 3: Compute** | 原地災備復原延遲 | $\le 95.0\text{ ms}$ | **$> 95.0\text{ ms}$ (逾時風險)** | 啟動非同步多線程差分映射加速回滾 | 降級為唯讀冷備份還原模式 |
| **Phase 3: Compute** | 狀態對齊幾何殘差 | $e \le 0.08$ | **$0.08 < e \le 0.15$** | 全保險庫集體施加 **$1.35\times$ 剛性阻尼衰減** | 連續 3 步超標則啟動 95ms 原地安全回滾 |
| **Phase 4: Governance**| 跨節點快照銷毀 | `assert weakref is None` | 任何節點記憶體殘留 (`ref is not None`) | 全節點執行 `.zero_()` 就地置零、`del`、`gc.collect()` | 觸發硬性 Assert 終止管線，防止記憶體洩漏 |
| **Phase 4: Governance**| 分散式狀態一致性 | SHA-256 狀態指紋一致 | 指紋不一致 (抗分叉防衛觸發) | 標記狀態污染警報，阻斷 WORM 審計交付 | 丟棄異常特徵並回溯至上一一致性存證錨點 |
