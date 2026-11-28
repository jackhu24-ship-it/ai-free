# TECHNICAL SPECIFICATION: MOD_HW_INTERCEPTOR (CAN-FD & HIL CONTROLLER)
> **Module Serial**: `PG-MOD-HW-INTERCEPTOR` / `PG-MOD-CONTROLLER-HIL`  
> **Classification**: Level 2 Hardware Controller & CAN-FD DBC Matrix HIL Verification Engine  
> **Safety Standard**: ISO 26262 ASIL-D / Sub-1.85us Latency / 2-Pass ZDR (0.00MB)  

---

## 1. System Overall Topology (graph TD)
```mermaid
graph TD
    subgraph DBC_CONTRACT [DBC 通訊矩陣契約立憲]
        DBC[vehicle_matrix.dbc<br>ID / DLC / Signals / Endianness] --> SignalCodec[DBC Signal Codec<br>Physical Value <-> Raw Binary Frame]
    end

    subgraph HIL_CLOSED_LOOP [HIL 四階段防熔斷閉環]
        SignalCodec -->|Phase 1: Ingress| CRCGuard[DLC & CRC32 合約檢核<br>無懸空訊號 / 純 ASCII]
        CRCGuard -->|Phase 2: Staging| RingDMA[零拷貝環形佇列 DMA<br>Jitter <= 2.0ms 抖動濾網]
        RingDMA -->|Phase 3: Compute| BusTransceiver[CAN-FD 實體收發器<br>5 Mbps 數據段 / 1.85us 迴圈]
        
        BusTransceiver --> TelemetryCheck{ASIL-D 熔斷審計<br>扭矩 > 85Nm 或 電壓降 > 0.5V}
        
        TelemetryCheck -->|Normal| ActionLoop[致動器反饋閉環 & 1.35x 剛性抑制]
        TelemetryCheck -->|Fault / Overload| MeltdownTrip[ASIL-D 硬熔斷 E-STOP<br>Bus-Off 強制斷電 & 實體繼電器跳脫]
        
        ActionLoop --> ZDRWorm[Phase 4: Governance<br>2-Pass ZDR 清零 0.00MB & WORM-CAN 存證]
        MeltdownTrip --> ZDRWorm
    end
```

---

## 2. Four-Phase Lifecycle Division Matrix
| 執行階段 (Phase) | CAN-FD / DBC 整合焦點 | 防禦監控物理量與協議層 | 門禁標準 (Hard Gate) | 異常熔斷與自愈動作 (Action) |
| :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | DBC 訊號合約解析 | DLC 長度（最高 64-Byte）、CRC32、Counter/Checksum rolling 滾動計數 | 訊號無越界、無孤立未映射接腳 | 攔截畸形封包，注入弱拉預設安全底線 |
| **Phase 2: Staging** | 零拷貝暫存佇列 | CAN-FD 封包抵達時間戳記、時鐘抖動（Jitter $\le 2.0\,\text{ms}$） | 握手延遲 $\le 1.85\,\mu\text{s}$，緩衝區使用率 $\le 65\%$ | 觸發 **1.35x 剛性時間阻尼**，重排高優先級佇列 |
| **Phase 3: Compute** | 實體 HIL 控制與採樣 | 轉速目標、實測關節扭矩（$\tau$）、匯流排壓降（$\Delta V$） | $\tau \le 85.0\,\text{Nm}$ 且 $\Delta V \le 0.50\,\text{V}$ | **實體硬熔斷**：超標時 0.5ms 內硬體繼電器跳脫（E-STOP）並發送 Bus-Off 停機指令 |
| **Phase 4: Governance** | 緩衝區清零與收執 | CAN 控制器 Mailbox、SRAM 緩衝區、加密收執 SHA-256 | 記憶體殘留 $= 0.00\,\text{MB}$ | 執行 `0xAA` $\to$ `0x00` 雙重實體覆寫，簽發 `WORM-CANFD-[TOKEN]` |
