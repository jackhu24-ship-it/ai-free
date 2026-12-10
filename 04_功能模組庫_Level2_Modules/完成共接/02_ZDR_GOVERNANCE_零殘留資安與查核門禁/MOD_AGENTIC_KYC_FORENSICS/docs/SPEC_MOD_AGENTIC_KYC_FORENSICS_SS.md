# PHANToM Grid :: MOD_AGENTIC_KYC_FORENSICS v2.0-SS

## SS 級四圖一表技術白皮書

---

### 圖一：SS 級異構雙引擎共識與零拷貝拓撲圖 (01_ss_dual_consensus_topology.mmd)

```mermaid
graph TD
    subgraph Zero_Copy_Ingress [零拷貝通訊入口層 <= 450ns]
        WA[WhatsApp / QR / Webhook] --> RING[SPSC 無鎖共享記憶體環形緩衝區]
    end

    subgraph Dual_Redundant_Verification [ASIL-D 異構雙軌共識層]
        RING --> TRACK_A[軌道 A: 頻域 ELA 與影像防篡改微內核]
        RING --> TRACK_B[軌道 B: Z3 SMT 形式化合規邏輯求解器]
        TRACK_A & TRACK_B --> VOTER{雙軌共識表決器 + 1.35x 自適應阻尼}
    end

    subgraph ZKP_And_Proactive_Loop [零知識存證與主動生命週期]
        VOTER -->|Consensus Pass| ZKP[ZK-Pedersen 零知識合規承諾簽發]
        ZKP --> TTL[TTL 主動到期監控守護進程]
        TTL -.->|T-30天 主動觸達二次驗證| WA
    end

    subgraph Hardware_Circuit_Breaker [硬件熔斷與 3-Pass 銷毀層]
        VOTER --> VRAM{50GB VRAM 硬件熔斷器}
        VRAM -->|Normal| ZDR[3-Pass DoD ZDR: 0xAA -> 0x55 -> 0x00]
        ZDR --> CHAIN[(鏈式雜湊審計收執)]
    end
```

---

### 圖二：零知識憑證與主動 TTL 閉環時序圖 (02_ss_zkp_lifecycle_sequence.mmd)

```mermaid
sequenceDiagram
    autonumber
    actor User as 終端用戶 / 企業法人
    participant Ring as SPSC 零拷貝入口
    participant Dual as 雙軌鑑識 (Forensics + Z3)
    participant ZKP as ZKP 零知識簽發器
    participant ZDR as 3-Pass ZDR 物理銷毀器
    participant TTL as TTL 主動守護進程

    User->>Ring: 透過 WhatsApp QR 上傳證件 / 營業執照 (<= 450ns 接入)
    par 異構雙軌並行驗證
        Ring->>Dual: 軌道 A 執行頻域 ELA 防篡改分析
        Ring->>Dual: 軌道 B 執行 Z3 形式化日期/校驗碼定理證明
    end
    Dual-->>ZKP: 雙軌共識通過 (輸出特徵摘要，無原始影像)
    ZKP-->>User: 推播「零知識合規憑證 (ZKP Cert)」與審計時間軸
    Dual->>ZDR: 立即觸發 3-Pass (0xAA -> 0x55 -> 0x00) 覆寫原始緩衝區
    ZDR-->>ZKP: 寫入不可篡改鏈式銷毀收執 (Chain Hash Receipt)

    Note over TTL,User: 主動式全生命週期閉環 (Zero-Touch Reverification)
    TTL->>TTL: 偵測到憑證 TTL <= 30 天
    TTL->>User: 主動推播 WhatsApp 快捷二次驗證連結
```

---

### 圖三：二階自適應臨界阻尼狀態圖 (03_ss_adaptive_damping_state.mmd)

```mermaid
stateDiagram-v2
    [*] --> RING_IDLE: SPSC 環形緩衝區就緒
    RING_IDLE --> DUAL_LOCKSTEP: 雙軌鎖步鑑識啟動 (Forensics + Z3)

    DUAL_LOCKSTEP --> Z3_UNSAT_REJECT: Z3 邏輯矛盾 (日期倒掛 / 統編校驗失敗) -> 秒級拒絕
    DUAL_LOCKSTEP --> ADAPTIVE_DAMPING: 偵測對抗性噪聲或邊緣模糊 (啟動 1.35x 二階臨界阻尼)

    ADAPTIVE_DAMPING --> RECAPTURE_GUIDED: 阻尼抑制震盪後要求精準局部補拍
    RECAPTURE_GUIDED --> DUAL_LOCKSTEP: 補件進入雙軌重驗
    ADAPTIVE_DAMPING --> TAMPER_QUARANTINE: 確認頻域篡改特徵 -> 隔離並記錄攻擊指紋

    DUAL_LOCKSTEP --> ZKP_CERTIFIED: 雙軌共識達標 -> 簽發零知識憑證
    ZKP_CERTIFIED --> TTL_WATCHDOG: 註冊主動 TTL 到期監控
    TTL_WATCHDOG --> FAST_REVERIFY: 到期前主動喚起對話式快速複核
    FAST_REVERIFY --> ZKP_CERTIFIED: 複核通過並展延憑證週期

    ZKP_CERTIFIED --> ZDR_3PASS_WIPE: 執行 0xAA -> 0x55 -> 0x00 三重物理銷毀
    Z3_UNSAT_REJECT --> ZDR_3PASS_WIPE
    TAMPER_QUARANTINE --> ZDR_3PASS_WIPE
    ZDR_3PASS_WIPE --> [*]: 鏈式審計存證閉環
```

---

### 圖四：Seccomp-BPF 沙盒、50GB 熔斷與 3-Pass ZDR 邊界圖 (04_ss_seccomp_vram_zdr_boundary.mmd)

```mermaid
graph LR
    subgraph Level0_Untrusted [非信任媒體輸入層]
        PAYLOAD[外部證件影像 / 多頁 PDF] --> SECCOMP[LAW-ENG-09 + Seccomp-BPF 零系統調用沙盒]
    end

    subgraph Level1_Compute_Guard [算力與顯存熔斷隔離層]
        SECCOMP --> VRAM_GATE{VRAM 實時水位 < 50.0 GB?}
        VRAM_GATE -->|Yes| ENGINE[雙軌鑑識 + Z3 求解引擎]
        VRAM_GATE -->|No >= 50GB| TRIP[硬件級熔斷 + 優先級隊列背壓控制]
    end

    subgraph Level2_Military_ZDR [軍規 3-Pass 物理銷毀與 ZKP 層]
        ENGINE --> COMMIT[生成 ZKP 承諾與鏈式雜湊]
        COMMIT --> P1[Pass 1: 0xAA 全位元覆寫]
        P1 --> P2[Pass 2: 0x55 反相全位元覆寫]
        P2 --> P3[Pass 3: 0x00 歸零與記憶體解鎖]
        P3 --> LEDGER[(assets/audit_receipts 鏈式存證)]
    end
```

---

### 表一：SS 級全階段資源調配與防禦矩陣表

| 執行階段 (Phase) | SS 級核心引擎 | 目標 SLA 門禁 | 防禦深度與容錯機制 | 審計輸出物 |
| :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | SPSC Lock-Free Ring + Seccomp Sandbox | 調度延遲 ≤0.45 μs | 零拷貝指標傳遞；阻斷 0-day PDF/影像標頭逃逸與路徑穿越 | 沙盒隔離令牌 (SandboxToken) |
| **Phase 2: Staging** | Dual-Track Router + VRAM Guard | 狀態切換 ≤15 μs | VRAM <50.0 GB；逼近 50GB 紅線自動啟動背壓限流與 CPU 輕量求解降級，零 OOM 崩潰 | 資源配額快照 |
| **Phase 3: Compute** | Forensics Kernel + Z3 Compliance Prover | 單筆共識 ≤85 ms | 誤判率 <0.01%；異構雙軌表決 + 1.35× 自適應阻尼；Z3 數學定理消滅日期/統編邏輯幻覺 | Z3 SAT 證明向量 |
| **Phase 4: Governance** | ZKP Attestor + 3-Pass ZDR + TTL Daemon | ZDR 銷毀 ≤8 ms | 零個資殘留；3-Pass DoD (0xAA → 0x55 → 0x00) 物理銷毀；保留 ZKP 承諾與主動 TTL 提醒 | 鏈式審計收執 (ChainReceipt) |