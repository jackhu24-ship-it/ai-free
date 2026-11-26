# PHANToM Grid :: MOD_72_RAPID_STRIKE Whitepaper
> **Module ID**: `MOD_72_RAPID_STRIKE`  
> **Full Name**: PHANToM Grid 72-Hour Rapid Strike & Hackathon Execution Engine  
> **Classification**: Level 2 Sovereign Lifecycle State Machine  
> **Standard**: STD-72H-RAPID-STRIKE & ISO 26262 ASIL-D Compliant  
> **Sovereign HITL**: Jack Hu (霸丸哥)

---

## 1. System Topology (Diagram 1)
```mermaid
graph TD
    User([指揮所 / 參賽團隊 / 評審員]) --> IngressGate[Phase 1: Ingress Gate 邊界校驗]
    
    subgraph MOD_72_RAPID_STRIKE_KERNEL [MOD_72 核心管線引擎]
        IngressGate --> TimeGate{72h 時鐘窗口審計}
        TimeGate -->|T+0h~6h| SpecAnchor[Act 1/2: 骨架抽屜定錨 & 四圖一表立憲]
        TimeGate -->|T+6h~24h| CoreLoop[Core Loop: 單管線極限貫通 & 最小 UI]
        TimeGate -->|T+24h~48h| GoldenGuard[Golden Path: 黃金路徑凍結 & 四大門禁]
        TimeGate -->|T+48h~72h| SubmissionEngine[Deliverables: 4分影片分鏡 & 公開部署]
        
        SpecAnchor --> StateSync[狀態機即時收斂]
        CoreLoop --> StateSync
        GoldenGuard --> StateSync
        SubmissionEngine --> StateSync
        
        StateSync --> DampingEngine[1.35x 擾動抑制與降級路由]
        DampingEngine --> VRAMGuard{顯存/延遲硬熔斷審計}
    end
    
    VRAMGuard -->|Normal| OutputSink[Phase 4: 合規收執與成果交付]
    VRAMGuard -->|Trip| HardEstop[ASIL-D 硬中斷 & 2-Pass ZDR 清毀]
```

## 2. Full-Lifecycle Sequence (Diagram 2)
```mermaid
sequenceDiagram
    autonumber
    participant CLI as 終端指揮中心 (Commander CLI)
    participant Runner as 軌道 A: 外殼狀態機 (Runner)
    participant Orch as 軌道 B: 賽事調度引擎 (Orchestrator)
    participant Guard as 黃金路徑監控核 (GoldenPathGuard)
    participant ZDR as 2-Pass ZDR 銷毀核 (PurgeEngine)

    CLI->>Runner: dispatch_strike_phase(target="T+24h_CORE_LOOP")
    Runner->>Runner: _phase1_ingress() 檢核 Nonce 與賽事環境變數
    Runner->>Orch: _phase2_staging() 載入四圖一表與黃金路徑清單
    Orch->>Guard: _phase3_compute() 執行端到端極限壓測
    alt 延遲小於等於 1.85s 且無異常
        Guard-->>Orch: PASS (Nominal Latency Verified)
        Orch-->>Runner: Pipeline Normal State
    else 異常堆疊或延遲超標
        Guard->>Orch: Damping Trip (1.35x 剛性抑制 & 邊緣功能降級)
        Orch->>ZDR: 觸發 2-Pass (0xAA -> 0x00) 記憶體防護清理
        ZDR-->>Runner: Hard E-STOP & WORM 收執開立
    end
    Runner->>CLI: _phase4_governance() 簽發階段里程碑收執
```

## 3. Dynamic State Transitions (Diagram 3)
```mermaid
stateDiagram-v2
    [*] --> T0_6_SPEC_LOCK : 賽事發令 / 隊伍定錨
    T0_6_SPEC_LOCK --> T6_24_CORE_LOOP : 四圖一表完工且白皮書落盤
    T6_24_CORE_LOOP --> T24_48_GOLDEN_PATH : 核心單管線跑通 (Input->Output)
    
    state T24_48_GOLDEN_PATH {
        [*] --> Path_Testing
        Path_Testing --> Gate_Check : 四大門禁驗收
        Gate_Check --> Path_Testing : 邊緣異常放推
        Gate_Check --> Golden_Frozen : 黃金示範路徑 100% 穩定
    }
    
    T24_48_GOLDEN_PATH --> T48_72_DELIVERY : 示範路徑鎖定 (Zero Bug on Demo Path)
    T48_72_DELIVERY --> HARD_ESTOP : 顯存超載 / 逾時 / 致命例外
    HARD_ESTOP --> ZDR_PURGE : 2-Pass 實體抹除
    ZDR_PURGE --> [*]
    
    T48_72_DELIVERY --> PRODUCTION_READY : 4分鐘影片完工 + 公開部署上線 + 送件完成
    PRODUCTION_READY --> [*]
```

## 4. Security Boundaries & Meltdown (Diagram 4)
```mermaid
graph LR
    subgraph Zone_Public [非受信任外部區域]
        WebJudge[評審操作 / 外部請求]
        ChaosPayload[異常非黃金路徑輸入]
    end

    subgraph Zone_Isolation [防護與限流隔離牆]
        RateLimiter[請求頻率與大小限流閥]
        GoldenRouter[黃金路徑導引濾網]
    end

    subgraph Zone_Sovereign [PHANToM 核心主權受信任區]
        CoreRunner[Runner 狀態機]
        VRAM_Meltdown[50GB 顯存熔斷器]
        ZDR_Wipe[2-Pass 記憶體物理抹除]
    end

    WebJudge --> RateLimiter
    ChaosPayload --> GoldenRouter
    RateLimiter --> CoreRunner
    GoldenRouter -->|未註冊路徑| FallbackDegrade[靜態優雅降級回顯]
    GoldenRouter -->|黃金路徑| CoreRunner
    CoreRunner --> VRAM_Meltdown
    VRAM_Meltdown -->|越界異常| ZDR_Wipe
```
