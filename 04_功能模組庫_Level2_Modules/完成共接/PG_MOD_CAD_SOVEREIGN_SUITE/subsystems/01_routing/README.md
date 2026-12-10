# PHANToM Grid :: MOD_AUTOCAD_ROUTING
## AutoCAD 工程級標準繪圖與精密拉線規範模組 (AutoCAD Drafting & Precision Wire Routing Engine)

> **全軍編號**：`PG-MOD-35-ROUTING` / `MOD_AUTOCAD_ROUTING`  
> **最高統帥**：🎖️ Jack Hu (霸丸哥)  
> **中樞指揮**：👩‍💼 指揮官小米 (Commander Xiaomi)  
> **安全等級**：ASIL-D 零腦裂合規 / ZDR (Zero Data Retention)  
> **技術標準**：CNS / ISO 國際工程製圖與電氣配線規範  

---

## 🏛️ 一、架構圖 (System Topology Diagram)

```mermaid
graph TD
    UserCmd["AutoCAD 拉線指令 / 坐標陣列"] --> Phase1["Phase 1: Ingress & Validation (Pydantic v2)"]
    Phase1 -->|合約驗證通過| Phase2["Phase 2: Staging Arena (Torch/NumPy 零拷貝張量池)"]
    Phase2 -->|空間坐標投影| Phase3["Phase 3: Core Engine Compute (PLINE / FILLET / Block)"]
    Phase3 -->|幾何圖元完成| Phase4["Phase 4: Egress & Governance (WORM SHA-256 + ZDR 清零)"]
    Phase4 --> OutDXF["標準 DXF / DWG / LISP 輸出"]
    Phase4 --> AuditLog["不可篡改審計指紋 (WORM SHA-256)"]
```

---

## ⏱️ 二、時序圖 (Sequence Flow Diagram)

```mermaid
sequenceDiagram
    autonumber
    actor Caller as 呼叫方 (Agent/CLI)
    participant Phase1 as Phase 1 (Ingress)
    participant Phase2 as Phase 2 (Staging)
    participant Phase3 as Phase 3 (Compute)
    participant Phase4 as Phase 4 (Egress ZDR)

    Caller->>Phase1: 傳入 RoutingCommand (Layer, Nodes, Fillet)
    Phase1->>Phase1: 幾何節點重複校驗 & ACI 1-255 驗證
    Phase1->>Phase2: stage_nodes(cmd.nodes)
    Phase2->>Phase2: 分配 CPU/CUDA 零拷貝 Scratchpad Buffer
    Phase2->>Phase3: compute_polyline_mesh(tensor, radius, is_closed)
    Phase3->>Phase3: 聚合線折點計算 + 導圓角 + DXF 實體生成
    Phase3->>Phase4: package_and_purge(compute_res, scratchpad)
    Phase4->>Phase4: 計算 WORM SHA-256 指紋
    Phase4->>Phase4: 執行 scratchpad.zero_() 物理清零 (ZDR)
    Phase4-->>Caller: 回傳審計憑證與 DXF 圖元負載
```

---

## 🔄 三、狀態圖 (State Machine Diagram)

```mermaid
stateDiagram-v2
    [*] --> UNINITIALIZED
    UNINITIALIZED --> INGRESS_VALIDATING: 接收 RoutingCommand
    INGRESS_VALIDATING --> STAGING_ALLOCATED: Pydantic v2 校驗通過
    INGRESS_VALIDATING --> REJECTED_BLOCKED: 座標重疊 / 參數超標
    STAGING_ALLOCATED --> COMPUTING_GEOMETRY: 張量池裝載完成
    COMPUTING_GEOMETRY --> EGRESS_PURGING: 聚合線與導圓角圖元生成
    EGRESS_PURGING --> AUDITED_AND_CLEARED: WORM 雜湊生成 + ZDR 就地置零
    AUDITED_AND_CLEARED --> [*]
```

---

## 🛡️ 四、防禦邊界圖 (Security Boundary Diagram)

```mermaid
graph LR
    subgraph External_Untrusted [外部輸入邊界]
        RawInput["原始拉線請求"]
    end

    subgraph Defense_Ring_1 [第一防禦環: 語義與邊界校驗]
        PydanticGuard["Pydantic v2 剛性合約<br/>(零重複點 / ACI 1-255)"]
    end

    subgraph Defense_Ring_2 [第二防禦環: 記憶體與幾何防禦]
        CapacityGuard["Max Vertices <= 5000<br/>Degenerate Segment Skip"]
    end

    subgraph Defense_Ring_3 [第三防禦環: 物理清零與存證]
        ZDRGuard["ZDR In-place zero_()<br/>WORM SHA-256 Digest"]
    end

    RawInput --> Defense_Ring_1
    Defense_Ring_1 --> Defense_Ring_2
    Defense_Ring_2 --> Defense_Ring_3
```

---

## 📊 五、表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段 (Stage) | 監控指標與項目 | 臨界邊界 (Critical Boundary) | 觸發條件 (Trigger Condition) | 回退防禦機制 (Fallback Action) |
| :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | Pydantic v2 合約、節點連續重複 | 零連續重複坐標點、ACI 1~255、線寬 0.0~2.11mm | $\Delta(x, y, z) = 0$ | 拋出 `ValidationError` 並物理熔斷 |
| **Phase 2: Staging** | Scratchpad 張量緩衝區 | 最大折點數 $\le 5000$、零動態記憶體碎片 | 頂點數量 $> 5000$ | 截斷緩衝區並引發記憶體溢出警報 |
| **Phase 3: Compute** | 線段長度向量模長、導圓角半徑 | 線段長度 $\ge 1\times 10^{-4}$ (退化線段保護) | 線段長度 $< 1\times 10^{-4}$ | 自動跳過退化微小線段，防止浮點崩潰 |
| **Phase 4: Egress** | ZDR 記憶體置零校驗、WORM 雜湊 | 張量就地 `zero_()` 殘留 $0.00\text{MB}$、SHA-256 一致性 | 雜湊校驗不匹配或未清零 | 強制快取擦除並鎖死系統輸出 |
