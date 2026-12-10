# PHANToM Grid :: 肢體動作與執行作動（Limb Actuation & FOC Closed-Loop）四圖一表規格白皮書

> **文件版本**：`v1.0.0-PROD`  
> **最高立憲統帥**：Jack Hu (霸丸哥)  
> **隸屬模組**：`PG-MOD-51-RUST-SPINAL-FOC` ✕ `PG-MOD-EMBODIED-SYNAPSE`  
> **真理源定位**：`G:\我的雲端硬碟\260803_opencode\handoff.md`  

---

## 一、 圖一：肢體動作與執行作動系統拓撲圖 (`graph TD`)

```mermaid
graph TD
    subgraph LIMB_INGRESS [Phase 1: 肢體指令與本體感知接入 Ingress]
        CmdIn[關節目標位姿 / 速度 / 扭矩指令] --> SyncGate{PTP 1000Hz 同步 & 抖動 <= 50us?}
        IMU_Enc[關節編碼器 / IMU / 相電流回授] --> SyncGate
    end

    SyncGate -->|超標 / 失鎖| DampingTrip[啟動 1.35x 剛性阻尼 / 降頻防護]
    SyncGate -->|合規| StagingBus[Phase 2: 零拷貝共享記憶體 /dev/shm 預分]

    subgraph LIMB_COMPUTE [Phase 3: 肢體伺服與 FOC 運動控制 Compute]
        StagingBus --> FOC_Core[Clarke/Park 座標變換 & 關節力矩求解]
        FOC_Core --> TorqueGuard{轉矩 <= 85Nm & 溫升 <= 85°C?}
        TorqueGuard -->|超限| SafeRetreat[轉矩限幅阻尼 & 安全姿態回退]
        TorqueGuard -->|正常| SVPWM_Out[輸出 PWM / 關節驅動控制向量]
    end

    subgraph LIMB_GOVERNANCE [Phase 4: 安全急停與 2-Pass ZDR 治理 Governance]
        SVPWM_Out --> EStopCheck{發生短路 / Bus-Off / 碰撞急停?}
        SafeRetreat --> EStopCheck
        DampingTrip --> EStopCheck
        EStopCheck -->|是| HardEStop[ASIL-D 物理硬中斷 E-STOP]
        HardEStop --> ZDRPurge[2-Pass 實體抹除: 0xAA -> 0x00 / 0.00MB 殘留]
        EStopCheck -->|否| NormalAck[完成肢體動作執行與狀態回報]
        NormalAck --> ZDRPurge
        ZDRPurge --> WORMAudit[簽署 WORM 審計收執]
    end
```

---

## 二、 圖二：肢體動作全生命週期時序圖 (`sequenceDiagram`)

```mermaid
sequenceDiagram
    autonumber
    participant Planner as 運動規劃 / 上層決策層
    participant Guard as 物理邊界與阻尼守衛 (1.35x)
    participant FOC as 實時伺服與 FOC 運算核心
    participant Limb as 肢體執行端 (關節馬達 / 編碼器 / IMU)
    participant WORM as 2-Pass ZDR 與 WORM 保險庫

    Planner->>Guard: 下發期望關節軌跡 / 扭矩目標
    Limb->>Guard: 1000Hz 回傳相電流、轉子角度與 IMU 姿態 (抖動 <= 50us)
    alt 檢測到壓降 > 0.5V、抖動 > 50us 或轉矩 > 85Nm
        Guard->>Limb: 套用 1.35x 剛性阻尼或限幅保護
        Guard->>WORM: 執行 2-Pass ZDR 清零並記錄異常收執
    else 肢體狀態與時序合規
        Guard->>FOC: 零拷貝傳遞狀態張量
        FOC->>Limb: 輸出 Clarke/Park 解耦驅動向量
        Limb-->>Planner: 回授實際關節位移與力矩閉環狀態
        Limb->>WORM: 會話結束執行 2-Pass 覆寫 (0.00MB 殘留) 與 WORM 存證
    end
```

---

## 三、 圖三：肢體動作動態數值與阻尼狀態圖 (`stateDiagram-v2`)

```mermaid
stateDiagram-v2
    [*] --> LIMB_BOOT : 初始化關節驅動器、編碼器與 PTP 時鐘
    LIMB_BOOT --> LIMB_LOCKED : 時鐘漂移 <= 50us，伺服閉環鎖定

    state LIMB_LOCKED {
        [*] --> Trajectory_Tracking
        Trajectory_Tracking --> Load_Check : 監測關節轉矩、溫度與追蹤誤差
        Load_Check --> Trajectory_Tracking : 正常 (轉矩 <= 85Nm, 溫升 <= 85°C)
        Load_Check --> Damping_135x : 負載或誤差超標，強制切入 1.35x 阻尼
        Damping_135x --> Trajectory_Tracking : 誤差收斂並恢復安全包絡
    }

    LIMB_LOCKED --> LIMB_FAULT_STOP : 發生 Bus-Off、過流短路或失控急停
    LIMB_FAULT_STOP --> ZDR_WIPED : 執行 2-Pass 實體抹除 (0xAA -> 0x00)
    LIMB_LOCKED --> ZDR_WIPED : 任務結束進入安全停機
    ZDR_WIPED --> [*] : 0.00MB 殘留驗證完成
```

---

## 四、 圖四：肢體動作安全邊界與熔斷圖 (`graph LR`)

```mermaid
graph LR
    MotionCmd[肢體動作與感測串流] --> TimingGate{抖動 <= 50us & 溫升 <= 85°C?}
    TimingGate -->|超標| DampingOn[啟動 1.35x 物理阻尼 / 降頻]
    TimingGate -->|合規| TorqueGate{關節轉矩 <= 85Nm?}
    DampingOn --> TorqueGate

    TorqueGate -->|超限| ClampTorque[轉矩限幅與安全回退]
    TorqueGate -->|安全| DriveLimb[執行 FOC / 關節驅動輸出]
    ClampTorque --> FaultGate{發生短路 / Bus-Off / 碰撞?}
    DriveLimb --> FaultGate

    FaultGate -->|是| EStop[ASIL-D 物理硬中斷 E-STOP]
    EStop --> ZDR[2-Pass 0xAA -> 0x00 實體清毀]
    FaultGate -->|否| ZDR
    ZDR --> Audit[0.00MB 殘留確認 & WORM 審計收執]
```

---

## 五、 表一：肢體動作全階段資源調配與防禦矩陣表

| 執行階段 (Phase) | 核心算子與模組 | 資源與參數配置 | 致命故障模式 | 硬門禁標準 (Hard Gate) | 阻尼與修正策略 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | 關節感測與 PTP 同步探針 | 1000Hz 採樣，時序預算 $\le 50\,\mu\text{s}$ | 編碼器/IMU 掉幀、時鐘失鎖導致控制延遲 | 抖動 $\le 50.0\,\mu\text{s}$、零壞幀 | 啟動 1.35x 時間窗外推與降頻保護 |
| **Phase 2: Staging** | 零拷貝共享記憶體預分 | `/dev/shm` 零拷貝、靜態緩衝區對齊 | 記憶體拷貝拖慢迴圈或動態分配引發抖動 | 零額外資料拷貝、緩衝區穩定 | 維持靜態預分配通道並隔離非即時任務 |
| **Phase 3: Compute** | FOC 伺服與關節力矩求解 | Clarke/Park 座標變換、轉矩與溫升監控 | 關節過載、轉矩超限或動作震盪超調 | 轉矩 $\le 85\,\text{Nm}$、溫升 $\le 85^\circ\text{C}$ | 介入 1.35x 阻尼、轉矩限幅與安全回退 |
| **Phase 4: Governance**| 急停熔斷與 2-Pass ZDR | ASIL-D 硬中斷、2-Pass（`0xAA` $\to$ `0x00`） | 總線短路/Bus-Off 未斷電、運動狀態殘留 | 殘留量 $= 0.00\,\text{MB}$、WORM 簽章 | 強制硬中斷、2-Pass 抹除並簽發 WORM 收執 |
