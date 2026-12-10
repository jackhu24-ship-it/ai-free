# PHANToM Grid :: Specification for PG-MOD-SENSOR-COSMOS-DREAM
> **Module ID**: `PG-MOD-SENSOR-COSMOS-DREAM`  
> **Module Name**: Hardware Sensor Loop Streaming & Cosmos Idle Latent Dream Antibody Engine  
> **Supreme Sovereign**: Jack Hu (Solo Architect)  
> **Version**: `v1.0.0-SOVEREIGN-ORGANISM`

---

## 1. Executive Overview
`PG-MOD-SENSOR-COSMOS-DREAM` establishes a hardened, real-time interface connecting external vehicle/hardware telemetry streams (IMU 6-DOF, SocketCAN / CAN-FD, Camera telemetry) to the autonomous organism cognitive pipeline. When the host enters idle states ($\ge 5000\text{ms}$), the COSMOS Latent World Model activates to dream 10,000 extreme edge failure scenarios, synthesizing proactive micro-LoRA antibody weights (`WORM-VACCINE-*` / `antibody_lora_*`) to inoculate the system prior to real-world faults.

---

## 2. Four Diagrams & One Table

### 2.1 System Topology (`diagrams/01_system_topology.mmd`)
```mermaid
graph TD
    HardwareSensors[外部感測器硬體: IMU 6-DOF / SocketCAN / Camera] -->|Phase 1: 高頻遙測串流 1000Hz| RingIngress[PTP 時鐘鎖定無鎖環形緩衝區]
    
    subgraph SENSOR_DREAM_CORE [PG-MOD-SENSOR-COSMOS-DREAM Local Engine]
        RingIngress --> JitterMonitor{時間抖動探針 <= 50us?}
        JitterMonitor -->|Nominal| StateFilter[卡爾曼狀態外推與幾何殘差計算]
        JitterMonitor -->|Jitter > 50us| TimeDamp[觸發 1.35x 時間窗阻尼]
        TimeDamp --> StateFilter

        StateFilter --> OperationalSwitch{主動任務輸入 or 系統怠速 >= 5000ms?}
        OperationalSwitch -->|任務進行中| RealtimeControl[Rust 微秒級算子 <= 1.85us & 0.00MB 清毀]
        OperationalSwitch -->|進入怠速狀態| CosmosSimulator[Phase 2: Cosmos 隱空間物理自對弈沙盒]

        CosmosSimulator -->|模擬 10,000 種極限混沌自殘場景| ChaosEngine[突發暴雨 / 感測破片 / CAN 總線電磁干擾]
        ChaosEngine -->|提取高熵殘差樣本 >= 3-Sigma| LoRAGenerator[Phase 3: 即時生成抗體 Micro-LoRA 矩陣]
        LoRAGenerator -->|熱修補回填至本地適配層| AntibodyVault[(Immunity LoRA Cache: adapters/)]
    end

    RealtimeControl --> AutoHandoff[Phase 4: Silent Auto-Handoff 寫回 G 槽 SSOT]
    AntibodyVault --> AutoHandoff
    RealtimeControl --> ZDRPurge[2-Pass 實體抹除: 0.00MB 殘留]
```

### 2.2 Lifecycle Sequence (`diagrams/02_lifecycle_sequence.mmd`)
```mermaid
sequenceDiagram
    autonumber
    participant Sensor as 外部感測器 (IMU/CAN)
    participant Core as 串流驅動與環形暫存
    participant Arbiter as 怠速監控狀態機
    participant Cosmos as Cosmos 隱空間夢境引擎
    participant Vault as 抗體 LoRA 保險庫
    participant WORM as WORM 審計保險庫

    Sensor->>Core: 注入微秒級感測器數據流 (PTP 802.1AS 戳記)
    Core->>Core: 執行滑動窗口卡爾曼濾波 (延遲 <= 50us)
    Core->>Arbiter: 報告系統活動狀態
    Note over Arbiter: 偵測到無操作持續 5000ms ➔ 啟動夢境模式
    Arbiter->>Cosmos: 喚醒 Cosmos 物理自對弈 (10,000 次混沌推演)
    Cosmos->>Cosmos: 注入感測器斷訊與極限抖動故障 (Sigma >= 3.0)
    Cosmos->>Vault: JIT 編譯產出專屬免疫抗體 (antibody_lora_k1.bin)
    Vault-->>Arbiter: 預防性抗體加載就緒 (熱修補完畢)
    Arbiter->>WORM: 執行 2-Pass ZDR 並簽發 WORM-DREAM 收執
```

### 2.3 State Transitions (`diagrams/03_state_transition.mmd`)
```mermaid
stateDiagram-v2
    [*] --> SENSOR_BOOT : 初始化 SocketCAN 與 IMU 驅動
    SENSOR_BOOT --> STREAM_LOCKED : PTP 時間戳鎖定，時鐘漂移 <= 50us
    
    state STREAM_LOCKED {
        [*] --> Ingest_Telemetry
        Ingest_Telemetry --> Check_Jitter : 檢測傳輸間隔
        Check_Jitter --> Ingest_Telemetry : 抖動 <= 50us (正常)
        Check_Jitter --> Damping_Trip : 抖動 > 50us，觸發 1.35x 時間窗阻尼
    }

    STREAM_LOCKED --> IDLE_COUNTDOWN : 即時控制指令暫停
    IDLE_COUNTDOWN --> COSMOS_DREAMING : 怠速逾時達 5000ms
    
    state COSMOS_DREAMING {
        [*] --> Inject_Chaos_Physics
        Inject_Chaos_Physics --> Compute_Entropy : 計算預測混亂度
        Compute_Entropy --> Synthesize_Antibody : 捕獲 3-Sigma 崩潰特徵
        Synthesize_Antibody --> Hot_Patch_LoRA : 生成 20MB 輕量抗體矩陣
    }

    COSMOS_DREAMING --> STREAM_LOCKED : 外部感測器突發硬中斷
    STREAM_LOCKED --> ZDR_SEALED : 會話終止或安全熔斷
    ZDR_SEALED --> [*] : 2-Pass 實體抹除完畢 (0.00MB 殘留)
```

### 2.4 Safety Boundaries (`diagrams/04_safety_boundaries.mmd`)
```mermaid
graph LR
    SensorIngress[感測器原始訊號] --> DriftGuard{PTP 802.1AS 漂移 <= 50us?}
    DriftGuard -->|合格| VRAMGuard{VRAM 水位 < 85% & <= 50GB?}
    DriftGuard -->|超標| ApplyDamping[啟動 1.35x 時間抖動阻尼]
    ApplyDamping --> VRAMGuard

    VRAMGuard -->|安全| RunLoop[執行正常監控 / 怠速夢境自對弈]
    VRAMGuard -->|超標熔斷| Meltdown[觸發 50GB 全域顯存硬熔斷 E-STOP]
    
    RunLoop --> ZDRCheck{任務終止?}
    ZDRCheck -->|是| WIPE[2-Pass 0xAA -> 0x00 實體清毀]
    Meltdown --> WIPE
    WIPE --> SignReceipt[簽署 WORM-DREAM 審計存證: 0.00MB 殘留]
```

### 2.5 Defense Matrix (`docs/TABLE_01_DEFENSE_MATRIX.md`)
| 執行階段 (Phase) | 核心算子與模組 (Module / Kernel) | 資源與參數配置 (Resource Spec) | 致命失分/故障模式 (Anti-Pattern) | 門禁守衛與防禦標準 (Hard Gate) | 阻尼與修正策略 (Damping & Recovery) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | Sensor Stream PTP Receiver | 1000Hz 採樣率，時間預算 $\le 50\,\mu\text{s}$ | 感測器丟包、時鐘相位嚴重漂移 | 時鐘抖動 $\le 50.0\,\mu\text{s}$，零壞幀 | 啟動 1.35x 時間窗幾何擴展阻尼 |
| **Phase 2: Staging** | Idle Latency Watchdog | 怠速判定門檻值 $= 5000\,\text{ms}$ | 誤判怠速狀態，搶佔即時運算算力 | 連續無指令空窗達標後才啟動 | 即時任務中斷訊號介入，$< 10\,\text{ms}$ 釋放資源 |
| **Phase 3: Compute** | Cosmos Chaos Dreamer (`PG-MOD-17`) | 10,000 次混沌物理演變推演 | 虛擬數值爆炸發散、梯度崩潰 | 虛擬自殘收斂 Loss $< 0.05$ | 限制秩矩陣 $r=8$，$\alpha=16$ 抑制發散 |
| **Phase 4: Governance**| 2-Pass ZDR Memory Purge | 雙重位元（`0xAA` $\to$ `0x00`）實體覆寫 | 感測器暫存殘留、LoRA 權重指針未釋放 | 殘留量嚴格 $= 0.00\,\text{MB}$，WORM 簽章 | 強制實體覆寫並切斷檔案引用 |

---

## 3. Four Hard Verification Gates
1. **Gate 1**: Nominal Sensor Ingress Processing Latency $\le 50.0\mu\text{s}$.
2. **Gate 2**: Cosmos Latent Dream Antibody Generation on Idle ($\ge 5000\text{ms}$).
3. **Gate 3**: 1.35x Damping Jump triggered on timing jitter $> 50.0\mu\text{s}$.
4. **Gate 4**: 2-Pass ZDR physical memory overwrite (0.00MB residual) and cryptographic `WORM-DREAM-` audit seal.
