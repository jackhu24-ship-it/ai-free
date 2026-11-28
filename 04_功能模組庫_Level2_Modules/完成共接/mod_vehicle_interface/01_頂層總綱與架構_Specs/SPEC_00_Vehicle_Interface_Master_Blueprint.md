# 🏛️ SPEC_00: 實車介面子專案全域完全體架構總綱白皮書 (PHANTOM-GRID-VEHICLE-INTERFACE)

> **最高指揮官**：🎖️ 霸丸總指揮官 Jack Hu (Solo Architect) | **執行秘書**：👩‍💼 小米 | **鋒線工程**：👑 小幫手
> **專案位置**：`03_研發專區/PHANTOM_GRID_Vehicle_Interface/`
> **法定落款**：`[ RATIFIED & CO-SIGNED BY: 🎖️ COMMANDER JACK HU ✕ 👩‍💼 EXECUTIVE SECRETARY XIAOMI ]`
> **立憲標準**：§3.5 航母立憲 ✕ Rule 54 抽屜立憲 ✕ Rule 55 地基雙簽 ✕ ASIL-D 零腦裂全鏈路連通

---

### 圖一：系統總體架構與拓撲圖 (`graph TD`)

```mermaid
graph TD
    subgraph L0_Elements["[02_基底元素庫: C/Rust 鋼鐵微內核]"]
        C_CRC["e2e_crc8_driver.c<br/>SAE J1850 CRC-8 滾動計數"]
        C_UDS["uds_bootloader_fsm.c<br/>ISO 14229 A/B 雙分區回滾"]
        RUST_CORE["crates/phantom_vehicle_core<br/>SocketCAN & gPTP 納秒驅動"]
    end

    subgraph L1_Parts["[03_原子小配件: 總線配件與數位孿生]"]
        FIU_RELAY["fiu_relay_controller.py<br/>硬體短路故障注入器"]
        NODE_SIM["multi_node_cluster.py<br/>0x120/0x280/0x380 三節點模擬"]
        TWIN_STATE["digital_twin_state.py<br/>實車即時孿生鏡像 (JSON)"]
        AUDIT_DB["audit_governance.py<br/>SQLite 審計日誌庫 (audit_log.db)"]
    end

    subgraph L2_Modules["[04_功能模組庫: 車載雙引擎與主動自癒]"]
        CAN_ENG["canfd_protocol_engine<br/>(PG-MOD-14-HIL: 1000Hz, <=0.003ms)"]
        ETH_ENG["ethernet_someip_engine<br/>(PG-MOD-14-ETH: 100Mbps MTU 1400)"]
        HEALER_ENG["autonomous_healer<br/>L2 主動安全自癒與降額"]
    end

    subgraph L3_Orchestrator["[05_中樞大腦: 調度中樞與具身服務]"]
        ORCH_CORE["vehicle_orchestrator<br/>(PG-MOD-14-ORCH: 雙總線對齊狀態機)"]
        MCP_SRV["vehicle_mcp_server.py<br/>車載 MCP 伺服器 (JSON-RPC 2.0)"]
    end

    subgraph L4_CLI["[06_終端控制台: 雙軌戰情儀表板]"]
        TUI_DASH["hil_monitor_dashboard.py<br/>總線負載與微秒級抖動 TUI"]
        WEB_DASH["dashboard.py<br/>Streamlit 遙測與多簽控制台"]
    end

    subgraph L5_Tests["[07_混沌門禁: 端到端黑盒壓測]"]
        TEST_E2E["test_hil_canfd_fiu_e2e.py<br/>test_hil_ethernet_ptp_e2e.py<br/>test_vehicle_mcp_jsonrpc_flow.py"]
    end

    subgraph Northbound_Bridge["[北向輸出: 泰坦神兵大腦]"]
        TITAN_NEXUS["PHANTOM_GRID_Aria_Titan<br/>時空幾何大腦與 Wall Street TUI"]
    end

    C_CRC --> CAN_ENG
    C_UDS --> ORCH_CORE
    RUST_CORE --> CAN_ENG
    RUST_CORE --> ETH_ENG

    FIU_RELAY --> CAN_ENG
    NODE_SIM --> CAN_ENG
    TWIN_STATE --> ORCH_CORE
    AUDIT_DB --> ORCH_CORE

    CAN_ENG --> ORCH_CORE
    ETH_ENG --> ORCH_CORE
    HEALER_ENG --> ORCH_CORE

    ORCH_CORE --> MCP_SRV
    ORCH_CORE --> TUI_DASH
    ORCH_CORE --> WEB_DASH

    MCP_SRV --> TITAN_NEXUS
    ORCH_CORE --> TITAN_NEXUS

    TEST_E2E -.->|混沌注入| ORCH_CORE
    TEST_E2E -.->|驗證斷言| AUDIT_DB

```

### 圖二：全生命週期時序互動流向圖 (sequenceDiagram)

```mermaid

sequenceDiagram
    autonumber
    actor Driver as 🚗 實車總線 / HIL 模擬器
    participant L0 as 🛠️ L0 C/Rust 驅動
    participant L2 as ⚙️ L2 雙協議引擎
    participant L3 as 🧠 L3 調度中樞 (Orchestrator)
    participant MCP as 🌐 車載 MCP 伺服器
    participant Titan as ⚔️ 泰坦神兵大腦

    Driver->>L0: 注入原始總線訊號 (CAN-FD 1000Hz / SOME-IP 點雲)
    L0->>L0: 計算 SAE J1850 CRC-8 滾動校驗
    L0->>L2: 零拷貝投遞結構化幀
    L2->>L3: 移交時間戳封裝幀 (Time-Delta < 500ns)
    
    alt 常態調度 (Nominal Stream)
        L3->>L3: 驗收狀態機保持 ROUTING_NOMINAL (1.0x 阻尼)
        L3->>MCP: 封裝為 JSON-RPC 2.0 車載感知事件
        MCP->>Titan: 轉發至泰坦大腦進行 4D 時空幾何決策
    else 異常注入 (溫飄 > 2000ns 或 網路擁塞)
        L3->>L3: 觸發 DAMPED_DEGRADED 狀態機 (介入 1.25x 阻尼)
        L3->>MCP: 發出降級預警並限制感知吞吐
    else 極限熔斷 (總線中斷 > 50ms FTTI)
        L3->>Driver: 下發硬體級 E-STOP 剎車鎖死 (0x00 Current)
        L3->>L3: 執行 ZDR 佇列物理覆寫置零 (0.00MB 殘留)
        L3->>Titan: 凍結北向數據鏈，鎖死安全態
    end

```

### 圖三：動態數值與阻尼狀態轉移圖 (stateDiagram-v2)

```mermaid
   stateDiagram-v2
    [*] --> STANDBY: 系統通電初始化 / C 語言 UDS 握手就緒
    STANDBY --> ROUTING_NOMINAL: 雙總線時鐘對齊 (Delta <= 500ns) / 標稱運轉 (1.0x)

    state ROUTING_NOMINAL {
        [*] --> Ingress_Alignment
        Ingress_Alignment --> MCP_Bridge: 北向 JSON-RPC 2.0 微秒級轉發 (Latency <= 0.05ms)
    }

    ROUTING_NOMINAL --> DAMPED_DEGRADED: 偵測到 PTP 溫飄 (>2000ns) 或 CAN 總線重傳 (>96 TEC)
    DAMPED_DEGRADED --> ROUTING_NOMINAL: 溫飄排除 / 自癒模組復位 (1.0x)

    DAMPED_DEGRADED --> EMERGENCY_TRIPPED: 總線斷訊 > 50.0ms (FTTI 超標) 或 外部 E-STOP
    ROUTING_NOMINAL --> EMERGENCY_TRIPPED: 硬體短路訊號觸發

    state EMERGENCY_TRIPPED {
        [*] --> E_Stop_Lock: 下發全制動電流切斷 (0x00)
        E_Stop_Lock --> ZDR_Wipe: 環形緩衝區 0xAA->0x00 原地擦除
    }

    EMERGENCY_TRIPPED --> STANDBY: 統帥手動 Reset / UDS 診斷清除故障碼

```

### 圖四：安全邊界、顯存熔斷與幾何防護隔離圖 (graph LR)

```mermaid
   graph LR
    subgraph ASIL_Hard_Ceilings["[車規級剛性邊界 (ASIL-D Hard Bounds)]"]
        B1["中樞調度延遲: <= 0.05 ms (實測 0.0019 ms)"]
        B2["FTTI 故障容錯時間: <= 50.0 ms"]
        B3["時鐘偏差容差: <= 500 ns (溫飄極限 2000 ns)"]
        B4["ZDR 記憶體殘留配額: 0.00 MB"]
    end

```

---

---

### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 核心監測指標與合約變數 | 正常規格 (Nominal) | 臨界超標門檻 (Critical Limit) | 自動防禦處置動作 (Action) | Fallback 逃生路徑 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress**<br/>底層驅動與總線輸入 | **CRC-8 校驗與丟包率**<br/>(`crc_error_drop_ratio`) | 0.00% | **> 0.01%**<br/>(訊號干擾或電磁脈衝) | 觸發硬體看門狗重傳；若累計 TEC >= 128 觸發 Bus-Off 自癒隔離。 | 切換冗餘總線通道 |
| **Phase 2: Staging**<br/>雙總線時間戳對齊 | **跨總線時差**<br/>(`cross_bus_time_delta_ns`) | <= 500 ns | **> 2000 ns**<br/>(時鐘相位溫飄失步) | 啟動動態平滑阻尼 (1.25x)，暫停大吞吐點雲分流，優先保障底盤轉角控制。 | 啟用前幀姿態時間補間 |
| **Phase 3: Compute**<br/>中樞排程與北向轉發 | **中樞分流排程延遲**<br/>(`internal_dispatch_latency_ms`) | <= 0.02 ms | **> 0.05 ms**<br/>(調度隊列阻塞超時) | 啟用隊列背壓截斷機制，優先清空 IPC 堆疊，確保底盤控制迴路不大於 1.0ms。 | 降級為純底盤直通路由 |
| **Phase 4: Governance**<br/>安全熔斷與 ASIL-D | **總線中斷超時**<br/>(`bus_loss_duration_ms`) | 0.0 ms | **> 50.0 ms**<br/>(突破 ASIL-D FTTI 門檻) | 觸發硬體級 E-STOP 急停熔斷：下發電子剎車鎖死 (0x00 Current)，切斷驅動。 | 硬體抱閘鎖定與安全停機 |
| **Phase 5: ZDR Audit**<br/>記憶體置零與多簽 | **中介張量與指標殘留**<br/>(`zdr_residual_quota`) | ref is None 且 0.00MB | **> 0.00MB 或強引用殘留** | 執行 ZDR 雙重物理覆寫 (0xAA -> 0x00)，強制 gc.collect()，輸出事故審計碼。 | 觸發硬性 Assert 阻斷運轉 |