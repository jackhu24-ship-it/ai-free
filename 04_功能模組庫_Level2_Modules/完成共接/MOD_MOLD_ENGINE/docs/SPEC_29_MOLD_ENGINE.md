# TECHNICAL SPECIFICATION: MOD_MOLD_ENGINE (PG-MOD-29-MOLD)
> **Document Serial**: `SPEC-29-MOLD-ENGINE-V1.0.0`  
> **Module Serial**: `PG-MOD-29-MOLD`  
> **Chinese Name**: PHANToM Grid 參數化智慧模具型腔分割與公母模冷卻流道工程模組  
> **English Name**: Parametric Mold Cavity Parting & Conformal Cooling Automation Nexus  
> **Safety Standard**: ASIL-D / Draft Angle >= 1.5° / 50GB VRAM E-STOP / 2-Pass ZDR (0.00MB)  

---

## 1. System Overall Topology (graph TD)
```mermaid
graph TD
    Sovereign([最高統帥 Jack Hu / Solo HITL]) -->|產品 3D STEP / 幾何尺寸| IngressGate[Phase 1: Ingress 拔模角與幾何合法性審查]

    subgraph MOLD_ENGINE_NEXUS [PG-MOD-29 智慧模具製造核心管線]
        IngressGate --> ShrinkageCalc[Phase 2: 材料收縮率補償計算 & 縮水率預放]
        ShrinkageCalc --> PartingSplit[Phase 3: 自動分型面 Parting Surface 延伸]
        PartingSplit --> CoreCavityGen[Core/Cavity 公母模板塊布林布線分割]
        
        CoreCavityGen --> CoolingRoute[隨形水路 Conformal Cooling 自動走道]
        CoolingRoute --> ClampForceCheck{鎖模力 Ton 與熱應力硬熔斷審計}
        
        ClampForceCheck -->|Normal (干涉 0 / 拔模角 >= 1.5°)| DualExport[Phase 4: 雙軌導出 - CNC 電極 STEP & Sinker EDM 網表]
        ClampForceCheck -->|倒勾倒角 / 應力撕裂| DampingTrip[1.35x 剛性幾何阻尼修復 & 滑塊倒勾重劃]
    end

    DualExport --> SolidWorksCAM[SolidWorks/CAM 加工路徑組裝與干涉覆核]
    DualExport --> WORM_Vault[簽發 WORM-MOLD 防偽審計收執與 2-Pass ZDR]
```

---

## 2. Full Lifecycle Sequence Diagram (sequenceDiagram)
```mermaid
sequenceDiagram
    autonumber
    participant Sovereign as 最高統帥 (Brain)
    participant Ingress as 幾何合法性審查核 (Ingress)
    participant CoreCavity as 公母模分型核 (Splitter)
    participant Cooling as 隨形水路拓撲核 (Conformal Cooling)
    participant WORM as WORM 審計保險庫

    Sovereign->>Ingress: 傳送零件 3D 幾何與樹脂材質 (ABS/PC)
    Ingress->>CoreCavity: 拔模角 >= 1.5° 驗證通過，傳遞收縮率張量
    CoreCavity->>CoreCavity: 計算分型線，執行公模 (Core) 與母模 (Cavity) 布林分割
    CoreCavity->>Cooling: 傳遞模腔幾何，自動走道隨形水路
    Cooling->>WORM: 鎖模力與水壓檢核通過，簽發 WORM-MOLD 收執與 2-Pass ZDR
```

---

## 3. Dynamic Numerical & Damping State Diagram (stateDiagram-v2)
```mermaid
stateDiagram-v2
    [*] --> MOLD_INIT : 初始化模具型腔與幾何審查環境
    MOLD_INIT --> DRAFT_VERIFIED : 拔模斜度 >= 1.5° 且倒勾檢驗 0 錯誤
    DRAFT_VERIFIED --> SHRINKAGE_SCALED : 套用材質收縮率 (±0.002mm)
    SHRINKAGE_SCALED --> SPLIT_EXECUTION : 執行公母模布林分割與隨形水路編排
    
    state SPLIT_EXECUTION {
        [*] --> Parting_Surface
        Parting_Surface --> Thermal_Check : 水壓試驗與熱應力檢測
        Thermal_Check --> Parting_Surface : 效能正常 (鎖模力額定內)
        Thermal_Check --> Damping_Trip : 熱應力過高觸發 1.35x 剛性曲率阻尼
    }

    SPLIT_EXECUTION --> EXPORT_TRIGGER : 導出 CNC STEP 與 EDM 網表
    EXPORT_TRIGGER --> ZDR_SEALED : 執行 2-Pass ZDR 清零與 WORM 簽章
    ZDR_SEALED --> [*]
```

---

## 4. Safety Boundary & Circuit Breaker Diagram (graph LR)
```mermaid
graph LR
    Command[Mold Master Engineering Spec] -->|Draft Angle >= 1.5° & Clamp Force Guard| Limit{Mold Safety Budgets OK?}
    Limit -->|Yes| Execute[Execute Core/Cavity Parting & Conformal Cooling]
    Limit -->|No| Emergency[Trigger Hard Circuit Breaker E-STOP]
    Emergency --> WIPE[2-Pass ZDR Secure Wipe (0.00MB Residual)]
    Execute --> Audit[Sign WORM-MOLD Cryptographic Receipt]
```

---

## 5. Defense Matrix (Table 1)
| 檢測階段 (Phase) | 監控物理量 / 算子 | 安全裕度標準 (Tolerance) | 致命缺陷模式 (Anti-Pattern) | 門禁守衛標準 (Hard Gate) | 阻尼與自愈動作 (Recovery) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | DraftAngleGuard | 拔模斜度 $\ge 1.5^\circ$ | 零拔模角導致脫模拉傷 | 倒勾 (Undercut) 檢測 0 Error | 自動標註滑塊 (Slider) 機構干涉區 |
| **Phase 2: Staging** | ShrinkageCompensator | 縮水率補償公差 $\pm 0.002\text{mm}$ | 塑料冷卻收縮變形未預放 | 尺寸封閉矩陣 100% 完整 | 依材質庫（ABS/PC/PA66）強制套用尺度張量 |
| **Phase 3: Compute** | CoreCavitySplitter | 分型面貼合間隙 $< 0.005\text{mm}$ | 模具咬合毛邊 (Flash) 溢料 | 水壓試驗與 50GB 顯存熔斷 | 啟動 1.35x 剛性曲率平滑阻尼 |
| **Phase 4: Governance** | WORMTransferEngine | 2-Pass ZDR 清零 ($0.00\text{MB}$) | 0KB 空白檔、STEP 實體破裂 | 母庫 SHA-256 Hash 吻合 | 抹除本地快取，簽發 WORM-MOLD 憑據 |
