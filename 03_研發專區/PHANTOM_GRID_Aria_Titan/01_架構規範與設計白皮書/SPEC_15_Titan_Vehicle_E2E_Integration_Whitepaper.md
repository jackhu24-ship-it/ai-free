# 🏛️ SPEC_15: 泰坦中樞大腦 x 車規實車介面端到端聯調架構白皮書 (TITAN-VEHICLE-E2E)

> **最高指揮官**：🎖️ 霸丸總指揮官 Jack Hu (Solo Architect) | **執行秘書**：👩‍💼 小米 | **鋒線工程**：👑 小幫手
> **專案抽屜**：`01_架構規範與設計白皮書/`
> **對接模組**：`PG-MOD-13 (Level 3 Titan Orchestrator)` ✕ `PG-MOD-14 (Level 4 Vehicle Interface HIL)`
> **法定落款**：`[ RATIFIED & CO-SIGNED BY: 🎖️ COMMANDER JACK HU ✕ 👩‍💼 EXECUTIVE SECRETARY XIAOMI ]`
> **立憲標準**：§3.5 航母立憲 ✕ Rule 54 抽屜立憲 ✕ Rule 55 地基雙簽 ✕ ASIL-D 零腦裂端到端雙總線閉環

---

### 圖一：系統總體架構與拓撲圖 (`graph TD`)

```mermaid
graph TD
    subgraph Northbound_Core["[Level 3: 泰坦中樞大腦 (MOD-13)]"]
        INGRESS["Ingress Stream 接收佇列<br/>(Telemetry & State Feeder)"]
        FSM_ENGINE["ASIL-D 零腦裂狀態機核心<br/>(STANDBY -> INGRESS -> COMPUTING -> AUDIT -> DISPATCH)"]
        WATCHDOG["50ms FTTI 抱閘看門狗<br/>(High-Precision Timer Guard)"]
        VRAM_FUSE["50GB 顯存硬熔斷保護網<br/>(VRAM Allocation Hard Clamp)"]
        CRITIC_ENG["PG-MOD-04 測地曲率批判器<br/>(動態 1.35x 阻尼介入)"]
    end

    subgraph Fast_Bus_IPC["[零拷貝記憶體環形總線 (IPC Ring)]"]
        MEM_RING["POSIX IPC / Shared Memory Ring<br/>(Time-Delta <= 500ns, O(1) 路由加速)"]
    end

    subgraph Southbound_HIL["[Level 4: 車規實車介面子系統 (MOD-14)]"]
        CAN_ENGINE["canfd_protocol_engine<br/>(CAN-FD 64B, CRC16, 0x1A0 轉向扭矩)"]
        ETH_ENGINE["ethernet_someip_engine<br/>(SOME-IP 128B, 0x1001 點雲感知廣播)"]
        ZDR_PURGER["PG-MOD-08 ZDR 物理銷毀核心<br/>(片上緩衝 0x00 物理抹除, 0.00MB 殘留)"]
    end

    subgraph Physical_Bus["[車載實體通訊雙總線]"]
        CAN_BUS["CAN0: 實車底盤執行總線 (ISO 11898-1)"]
        SOMEIP_BUS["ETH0: 車載以太網 BroadR-Reach (AUTOSAR)"]
    end

    INGRESS --> FSM_ENGINE
    FSM_ENGINE --> CRITIC_ENG
    FSM_ENGINE --> WATCHDOG
    FSM_ENGINE --> VRAM_FUSE

    CRITIC_ENG --> MEM_RING
    MEM_RING --> CAN_ENGINE
    MEM_RING --> ETH_ENGINE

    CAN_ENGINE --> CAN_BUS
    ETH_ENGINE --> SOMEIP_BUS
    FSM_ENGINE --> ZDR_PURGER

```

### 圖二：全生命週期時序互動流向圖 (sequenceDiagram)

```mermaid
sequenceDiagram
    autonumber
    actor Telemetry as 📡 實車感測器 / HIL 模擬源
    participant Titan as 🧠 Level 3 泰坦編排大腦 (MOD-13)
    participant Watchdog as ⏱️ 50ms FTTI 看門狗
    participant Critic as ⚖️ 動態物理批判器 (MOD-04)
    participant CANFD as 🚗 CAN-FD 協議引擎 (MOD-14)
    participant SOMEIP as 🌐 SOME-IP 乙太網引擎 (MOD-14)
    participant ZDR as 🛡️ ZDR 物理銷毀核心 (MOD-08)

    Telemetry->>Titan: 注入遙測幀 (四元數 ||q||=1.0, 顯存指標, 雙總線 Payload)
    Titan->>Watchdog: 1. 武裝計時器 (Arm Watchdog, 重置 50ms FTTI 門禁)
    Titan->>Titan: 2. 檢驗四元數規範範數 (若 ||q|| != 1.0 立即抱閘)
    
    alt 測地曲率超標 (> 0.08)
        Titan->>Critic: 移交動態曲率向量
        Critic-->>Titan: 回傳 1.35x 物理阻尼介入指令 (抑制轉向過沖)
    else 標稱平滑曲率 (<= 0.08)
        Titan->>Critic: 標稱曲率校驗
        Critic-->>Titan: 維持 1.0x 基準阻尼
    end

    Titan->>Watchdog: 3. 審計閘門校驗 (耗時檢驗 & 50GB 顯存熔斷審查)
    
    par 雙總線平行下發 (Dual-Stream Shunt)
        Titan->>CANFD: 下發 64-Byte 控制負載 (ID: 0x1A0 轉向/扭矩)
        CANFD->>CANFD: 計算並覆核 CRC16 校驗碼
    and
        Titan->>SOMEIP: 廣播 128-Byte 感知封包 (Service 0x1001 / Method 0x0001)
        SOMEIP->>SOMEIP: AUTOSAR 標頭序列化打包
    end

    Titan->>ZDR: 4. 調度週期結束，觸發片上暫存物理銷毀
    ZDR-->>Titan: 確認抹除置零完成 (殘留 0.00MB)
    Titan-->>Telemetry: 簽發權威審計收執 (PG-RECEIPT-0x...)

```

### 圖三：動態數值與阻尼狀態轉移圖 (stateDiagram-v2)

```mermaid
stateDiagram-v2
    [*] --> STANDBY: 系統通電初始化 / 高速路由引導就緒
    STANDBY --> INGRESS: 接收底盤與感知遙測數據幀
    
    state INGRESS {
        [*] --> Check_Quaternion: 幾何約束檢驗
        Check_Quaternion --> Ingress_Pass: ||q|| == 1.0 (±1e-4)
        Check_Quaternion --> Trip_Anomaly: 四元數退化破口
    }

    INGRESS --> COMPUTING: 幾何校驗通過
    Trip_Anomaly --> EMERGENCY_BRAKE: 強制鎖死狀態機

    state COMPUTING {
        [*] --> Eval_Curvature: 測地曲率評估
        Eval_Curvature --> Nominal_Damping: 曲率 <= 0.08 (1.0x 阻尼)
        Eval_Curvature --> Dynamic_Damping: 曲率 > 0.08 (動態觸發 1.35x 阻尼)
    }

    COMPUTING --> AUDIT_GATE: 批判決策完成
    
    state AUDIT_GATE {
        [*] --> Watchdog_Audit: 檢查全鏈路耗時 <= 50.0ms
        Watchdog_Audit --> VRAM_Audit: 檢查顯存 <= 50.0GB
        VRAM_Audit --> Gate_Approved: 雙重防線全數通過
    }

    AUDIT_GATE --> DISPATCHED: 審計通過放行
    Watchdog_Audit --> EMERGENCY_BRAKE: FTTI 超時溢出
    VRAM_Audit --> EMERGENCY_BRAKE: 顯存破門硬熔斷

    state DISPATCHED {
        [*] --> CANFD_Out: 64B 底盤控制幀注入
        [*] --> SOMEIP_Out: 128B 感知廣播幀推送
        CANFD_Out --> ZDR_Wipe: 通訊完成
        SOMEIP_Out --> ZDR_Wipe: 廣播完成
        ZDR_Wipe --> Issue_Receipt: 內存置零 (0.00MB) 並生成收執
    }

    DISPATCHED --> STANDBY: 重置計時器，等待下一週期
    EMERGENCY_BRAKE --> STANDBY: 人工介入解除 / 系統冷啟動
    
```

### 圖四：ASIL-D 防禦矩陣與硬熔斷拓撲圖 (graph LR)

```mermaid
graph LR
    subgraph Stream_Ingress["輸入防護閘門"]
        IN_STREAM["遙測流向量"] --> Q_FILTER{"四元數約束門禁<br/>||q|| = 1.0"}
        IN_STREAM --> MEM_CHECK{"顯存邊界監視門禁<br/>VRAM <= 50GB"}
    end

    subgraph Dynamic_Watchdog["時空動態看門狗"]
        TIMER_CHECK{"FTTI 時效門禁<br/>Latency <= 50.0ms"}
        CURV_CHECK{"測地曲率批判門禁<br/>Curvature Threshold 0.08"}
    end

    subgraph Decision_Mux["雙態仲裁分流"]
        SAFE_PASS["標稱安全放行<br/>(ASIL_D_PASS)"]
        TRIP_ALARM["故障抱閘觸發<br/>(EMERGENCY_BRAKE)"]
    end

    subgraph Execution_Target["硬體致動終端"]
        ACT_CAN["CAN-FD 底盤下發<br/>(0x1A0 轉向/扭矩)"]
        ACT_SOMEIP["SOME-IP 感知廣播<br/>(0x1001 乙太網)"]
        CLAMP_TORQUE["底盤扭矩完全切斷 (0 Current)<br/>方向盤機械剛性鎖死"]
        ZDR_PURGE["ZDR 物理內存置零 (0.00MB 殘留)"]
    end

    Q_FILTER -- 符合 --> TIMER_CHECK
    Q_FILTER -- 退化失效 --> TRIP_ALARM
    MEM_CHECK -- 正常 --> TIMER_CHECK
    MEM_CHECK -- 顯存熔斷超載 --> TRIP_ALARM

    TIMER_CHECK -- 逾時未決 --> TRIP_ALARM
    TIMER_CHECK -- 及時響應 --> CURV_CHECK

    CURV_CHECK -- 超標介入 --> SAFE_PASS
    CURV_CHECK -- 標稱平滑 --> SAFE_PASS

    SAFE_PASS --> ACT_CAN
    SAFE_PASS --> ACT_SOMEIP
    SAFE_PASS --> ZDR_PURGE

    TRIP_ALARM --> CLAMP_TORQUE
    TRIP_ALARM --> ZDR_PURGE

```

---
---

### 五、 跨模組全域接口與驗收標準表 (Interface & Acceptance Criteria Table)

| 檢驗維度 | 介面 / 算子代碼 | 輸入規格 (Input Spec) | 輸出規格 (Output Spec) | ASIL-D 驗收門檻 |
| :--- | :--- | :--- | :--- | :--- |
| **CAN-FD 通訊** | `canfd_protocol_engine` | 64-Byte 控制負載（含 0x1A0 轉向、扭矩） | 標準 CAN-FD 物理幀 | 封包延遲 $\le 10.0\text{ ms}$，CRC 零錯誤 |
| **SOME-IP 串流** | `ethernet_someip_engine` | 服務 ID `0x1001`，方法 ID `0x0001` | 序列化車載乙太網幀 | 傳輸零丟包，支援高頻感知串流廣播 |
| **時空幾何約束** | `PG-MOD-01 (4D Anchor)` | 四元數向量 $(x, y, z, w)$ | 正規化錨點 | $\Vert{}q\Vert{}=1.0 \pm 10^{-4}$，否則抱閘 |
| **時效看門狗** | `FTTI Watchdog Guard` | 每循環系統時間戳（微秒級） | 超時中斷信號 | 端到端全鏈路耗時 $\le 50.0\text{ ms}$ |
| **顯存物理安全** | `VRAM Fuse Gate` | 即時顯存監控指針 | 硬熔斷中斷信號 | 顯存佔用 $\le 50.0\text{ GB}$，超限即刻熔斷 |
| **記憶體銷毀** | `PG-MOD-08 (ZDR Core)` | 釋放後之內存緩衝區 | 物理覆寫校驗值 | 內存殘留嚴格維持 **$0.00\text{ MB}$** |