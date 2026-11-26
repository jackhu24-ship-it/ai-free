# TECHNICAL SPECIFICATION: MOD_HARNESS_ENGINE (PG-MOD-27-HARNESS)
> **Document Serial**: `SPEC-27-HARNESS-MASTER-V1.0.0`  
> **Module Serial**: `PG-MOD-27-HARNESS`  
> **Chinese Name**: 汽車線束總圖、拓撲路由與車規級線纜成本穿透模組  
> **English Name**: Automotive Wiring Harness Master Engineering & Topology Pipeline  
> **Safety Standard**: ASIL-D / Voltage Drop <= 0.5V / 50GB VRAM E-STOP / 2-Pass ZDR (0.00MB)  

---

## 1. System Overall Topology (graph TD)
```mermaid
graph TD
    Sovereign([最高統帥 Jack Hu / Solo HITL]) -->|EEA Schematic & Pinout Specs| IngressGate[Phase 1: Harness Contract & E/E Schema Validation]
    
    subgraph HARNESS_ENGINE [MOD_HARNESS_ENGINE Core]
        IngressGate --> RoutingEngine[Phase 2: 3D Routing & Spatial Clearance Optimization]
        RoutingEngine --> BOMCalculator[Phase 3: Copper Weight, Connector & Terminal BOM Penetration]
        
        BOMCalculator --> GuardCheck{Voltage Drop & Thermal Meltdown Guard}
        GuardCheck -->|Nominal (<= 0.5V Drop / <= 85°C)| OutputSink[Phase 4: Export 2D Harness Drawing, STEP & WORM Audit]
        GuardCheck -->|Anomaly / Overload| ZeroMemory[2-Pass ZDR Memory Purge & ASIL-D E-STOP]
    end

    ZeroMemory --> WORM_Log[WORM Cryptographic Receipt & 0.00MB Residual]
```

---

## 2. Full Lifecycle Sequence Diagram (sequenceDiagram)
```mermaid
sequenceDiagram
    autonumber
    participant Sovereign as 最高統帥 (Brain)
    participant Schema as EEA 原理圖算子 (Electrical)
    participant CAD as 3D 線束路由引擎 (Mechanical)
    participant BOM as 車用線纜 BOM 成本引擎 (Commercial)
    participant WORM as WORM 審計保險庫

    Sovereign->>Schema: 輸入車載 ECU 與感測器點位清單
    Schema->>CAD: 產出電氣邏輯連接表與網表 (Netlist)
    CAD->>CAD: 執行 3D 空間路由、曲率防護與干涉檢查
    CAD->>BOM: 傳遞線束長度、線徑 (AWG) 與端子數量
    BOM->>WORM: 計算銅價波動、包材與工時成本，簽發審計收執
```

---

## 3. Dynamic Numerical & Damping State Diagram (stateDiagram-v2)
```mermaid
stateDiagram-v2
    [*] --> HARNESS_INIT : 初始化車規線束與拓撲編排環境
    HARNESS_INIT --> NETLIST_LOCKED : 驗證電氣網表與安規合約
    NETLIST_LOCKED --> ROUTING_EXECUTION : 執行 3D 空間佈線與壓降運算
    
    state ROUTING_EXECUTION {
        [*] --> Path_Routing
        Path_Routing --> Thermal_Damping : 檢測線束溫升與電壓降
        Thermal_Damping --> Path_Routing : 效能正常 (<= 0.5V 壓降)
        Thermal_Damping --> Damping_Trip : 負載過高觸發 1.35x 剛性絕緣阻尼
    }

    ROUTING_EXECUTION --> EXPORT_TRIGGER : 總圖確認與 2D/3D 成品導出
    EXPORT_TRIGGER --> ZDR_SEALED : 執行 2-Pass 清理與合規固化
    ZDR_SEALED --> [*]
```

---

## 4. Safety Boundary & Circuit Breaker Diagram (graph LR)
```mermaid
graph LR
    Command[Harness Master Engineering Spec] -->|Voltage Drop & Bend Radius Guard| Limit{Electrical Budgets OK?}
    Limit -->|Yes| Execute[Execute Automotive Harness Pipeline]
    Limit -->|No| Emergency[Trigger Hard Circuit Breaker E-STOP]
    Emergency --> WIPE[2-Pass ZDR Secure Wipe (0.00MB Residual)]
    Execute --> Audit[Sign WORM-HARNESS Cryptographic Receipt]
```

---

## 5. Defense Matrix (Table 1)
| 執行階段 (Phase) | 核心算子與模組 (Module / Kernel) | 資源與參數配置 (Resource Spec) | 致命失分/故障模式 (Anti-Pattern) | 門禁守衛與防禦標準 (Hard Gate) | 阻尼與修正策略 (Damping & Recovery) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | Netlist Parser / Pydantic | JSON/XML 網表、ECU 引腳合約校驗 | 引腳懸空、極性反接、訊號干擾 | 100% 網表邏輯與端點對應合規 | 自動檢測孤立節點並標記警告 |
| **Phase 2: Staging** | 3D Routing Arena | 車身本體 CAD 模型、佈線干涉區 | 最小彎曲半徑不足、銳邊摩擦破損 | 佈線路徑幾何與最小彎曲半徑檢核 | 自動套用橡膠護套與固定扣補償 |
| **Phase 3: Compute** | Electrical & BOM Operators | 銅導體壓降算子、4 層 BOM 穿透 | 壓降超標 ($>0.5\text{V}$)、成本嚴重超支 | 壓降 $\le 0.5\text{V}$ 且線束毛利達標 | 啟動 1.35x 導體截面積擴增與優化 |
| **Phase 4: Governance** | ZDR & WORM Guard | 2-Pass 實體清理與指紋簽章 | 暫存檔案殘留、審計憑證遺失 | 敏感殘留量 $= 0.00\text{ MB}$，WORM 簽收 | 執行強制實體覆寫並鎖定導出閘門 |
