# SPEC_17: 雙流實時濾波與時鐘對齊門禁白皮書

> **專案位置**：`03_研發專區/PHANTOM_GRID_Aria_Titan/`
> **法定落款**：`[ RATIFIED & CO-SIGNED BY: 🎖️ COMMANDER JACK HU ✕ 👩‍💼 EXECUTIVE SECRETARY XIAOMI ]`
> **立憲標準**：§3.5 航母立憲 ✕ Rule 54 抽屜立憲 ✕ Rule 55 地基雙簽 ✕ ASIL-D 功能安全


### 📂 模組實體檔案結構樹狀圖 (方案 A: 架構抽屜宣告)

```text
G:\我的雲端硬碟\260803_opencode\03_研發專區\PHANTOM_GRID_Aria_Titan\
│
├── 01_架構規範與設計白皮書\
│   └── SPEC_17_TEMPORAL_SYNC_CHAOS_FENCE.md    # 👈 本規格白皮書 (SSOT 真身)
│
├── 04_功能模組庫_Level2_Modules\
│   ├── dual_stream_ptp_aligner.py             # Level 1 雙流 PTP 對齊代碼
│   └── chaos_fault_injector.py                # Level 2 幾何約束與混沌防禦代碼
│
└── 07_混沌門禁與驗收_Level5_Tests\
    └── test_ptp_chaos_gate.py                  PTP 與混沌門禁驗收測試套件
```
---

### 圖一：系統總體架構與拓撲圖 (System Topology)

```mermaid
graph TD
    subgraph Ingress_Bus["[車載雙總線輸入層]"]
        CANFD["CAN-FD 底盤線控總線 (0x1A0)<br/>(5M Baud, CRC16)"]
        SOMEIP["SOME/IP 乙太網特徵流 (0x1001)<br/>(1.0 Gbps BroadR-Reach)"]
    end

    subgraph Level1_Filters["[Level 1: 數據合流與過濾]"]
        PTP_ALIGN["DualStreamPTPAligner<br/>(PTP 時鐘偏差門禁 Skew <= 5.0ms)"]
    end

    subgraph Level2_Constraints["[Level 2: 幾何約束與混沌防禦]"]
        CHAOS_GUARD["ChaosFaultInjector 混沌守衛<br/>(注入故障、轉角邊界、CRC 檢驗)"]
        FENCE["Hard Brake Fence 物理抱閘防護網<br/>(safe_state = True)"]
    end

    subgraph Titan_Core["[Level 3: 泰坦調度引擎]"]
        ENGINE["Titan Execution Core<br/>(幾何與測地曲率融合計算)"]
    end

    CANFD --> PTP_ALIGN
    SOMEIP --> PTP_ALIGN
    PTP_ALIGN -->|正常同步 Skew <= 5ms| CHAOS_GUARD
    PTP_ALIGN -->|時間差超標 Skew > 5ms| FENCE
    CHAOS_GUARD -->|正常封包| ENGINE
    CHAOS_GUARD -->|故障/轉向超標| FENCE

```

### 圖二：全生命週期時序互動流向圖 (sequenceDiagram)

```mermaid
sequenceDiagram
    autonumber
    actor Bus as 車載雙流總線 (CAN-FD + SOME/IP)
    participant L1 as Level 1 PTP 對齊器
    participant L2 as Level 2 混沌防禦守衛
    participant Safe as ASIL-D 抱閘防線
    participant Core as Level 3 泰坦運算核心

    Bus->>L1: 注入底盤報文 (ts_can) 與視覺幀 (ts_eth)
    L1->>L1: 計算時間戳偏差 delta_t = |ts_can - ts_eth|
    
    alt 時間差正常 (delta_t <= 5.0ms)
        L1->>L2: 標記 PTP_LOCKED，轉發對齊封包
        L2->>L2: 檢驗轉向角 ([-45°, +45°]) 與 CRC16
        alt 數值邊界正常
            L2->>Core: 交付標稱封包執行推論
        else 數值越界或注入故障
            L2->>Safe: 觸發 TRIP_BRAKE，中斷推進
        end
    else 時間差超標 (delta_t > 5.0ms)
        L1->>Safe: 判定時鐘失步 CLOCK_SKEW_FAULT，直接抱閘
    end

```

### 圖三：動態數值與阻尼狀態轉移圖 (stateDiagram-v2)

```mermaid
stateDiagram-v2
    [*] --> BOOT: 系統上電初始化
    BOOT --> PTP_SEARCHING: 啟動 PTP 時鐘搜尋
    
    state PTP_SEARCHING {
        [*] --> WAITING_FRAMES
        WAITING_FRAMES --> SYNC_OK: 雙流時間差 <= 5.0ms
    }

    PTP_SEARCHING --> PTP_LOCKED: 連續鎖定成功
    PTP_SEARCHING --> TRIP_BRAKE: 搜尋超時 (> 50ms)

    state PTP_LOCKED {
        [*] --> NOMINAL_STREAM
        NOMINAL_STREAM --> CHAOS_DETECTED: CRC 錯誤或轉角 > 45°
        CHAOS_DETECTED --> TRIP_BRAKE: 即刻切斷動力
    }

    TRIP_BRAKE --> [*]: 進入 ASIL-D 安全停泊狀態
    
```

### 圖四：安全邊界、顯存熔斷與防護隔離圖 (graph LR)

```mermaid
graph LR
    subgraph Nominal_Zone["標稱安全綠燈區 (Nominal Safe Zone)"]
        NZ1["PTP 時鐘偏差: 0.0ms ~ 5.0ms"]
        NZ2["方向盤轉角指令: -45.0° ~ +45.0°"]
        NZ3["CAN-FD 校驗碼: 0xB8A2 嚴格匹配"]
    end

    subgraph Breach_Action["硬熔斷抱閘處置 (Hard Breach Action)"]
        BA1["ASIL-D 狀態標記: safe_state = True"]
        BA2["動力控制: 切斷扭矩並保持零轉角"]
        BA3["事故處置: 寫入不可篡改黑匣子日誌"]
    end

    NZ1 -->|超標越界| Breach_Action
    NZ2 -->|超標越界| Breach_Action
    NZ3 -->|校驗失敗| Breach_Action

```

---
---

### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 核心監測指標與合約變數 | 正常規格 (Nominal) | 臨界超標門檻 (Critical Limit) | 自動防禦處置動作 (Action) | Fallback 逃生路徑 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress**<br/>雙流時間戳對齊 | **PTP 時鐘偏差 (Skew)**<br/>(`temporal_skew_ms`) | <= 5.0 ms | **> 5.0 ms**<br/>(時間戳失步) | 狀態機切入 `CLOCK_SKEW_FAULT`，立即觸發 `TRIP_BRAKE` 抱閘。 | 連續 3 幀同步後人工復位 |
| **Phase 1: Ingress**<br/>底盤總線校驗 | **CAN-FD CRC16 校驗碼**<br/>(`canfd_crc_value`) | 0xB8A2 嚴格匹配 | **CRC 翻轉或不匹配**<br/>(封包損毀/遭篡改) | Ingress 閘門即刻拒絕當前幀，觸發 ASIL-D 硬熔斷抱閘。 | 總線重啟並清除異常幀 |
| **Phase 2: Constraints**<br/>底盤舵角硬限制 | **底盤轉向指令極限角**<br/>(`steer_angle_cmd_deg`) | [-45.0 deg, +45.0 deg] | **> 45.0 deg 或 < -45.0 deg**<br/>(非法舵角) | 鎖死舵角輸出，切斷扭矩並保持零轉角直行。 | 舵角回中校準自檢 |
| **Phase 2: Constraints**<br/>時鐘搜尋超時 | **PTP 搜尋門禁 (FTTI)**<br/>(`ptp_search_timeout_ms`) | <= 50.0 ms | **> 50.0 ms**<br/>(突破 ASIL-D FTTI 門檻) | 觸發硬體級 E-STOP 急停，進入 ASIL-D 安全停泊狀態。 | 重啟時鐘對齊模組 |
| **Phase 4: Governance**<br/>安全熔斷狀態 | **系統安全狀態標記**<br/>(`safe_state_triggered`) | False (正常行駛) | **True**<br/>(抱閘熔斷已觸發) | 切斷動力扭矩，保持 Neutral Hold，寫入事故 WORM 審計日誌。 | 系統人工授權解鎖 |