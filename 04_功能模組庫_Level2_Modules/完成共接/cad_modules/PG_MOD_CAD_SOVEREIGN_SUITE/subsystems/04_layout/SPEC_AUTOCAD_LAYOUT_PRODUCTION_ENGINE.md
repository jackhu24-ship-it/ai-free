# ==============================================================================
# PHANToM GRID - PG-ENG-SPEC-01: AutoCAD Layout & Sheet Production Pipeline
# Architecture Whitepaper & Deterministic Execution Specification
# ==============================================================================

> **SPEC ID**: `PG-ENG-SPEC-01`  
> **Module Name**: `autocad_layout_production_engine` (CAD Unit ⑤)  
> **Classification**: ASIL-D Deterministic Edge Pipeline  
> **Supreme Sovereign**: 🎖️ Jack Hu (霸丸哥) (Solo HITL Architect)  
> **Commander & Chief of Staff**: 👩‍💼 小米 (Commander Xiaomi)  
> **Version**: `1.0.0`  
> **Status**: APPROVED & SEALED  

---

## 🏛️ Executive Summary

In professional automotive and industrial CAD engineering, drawing layout production (Paper Space / Layout) is the authoritative mechanism for multi-scale technical documentation and fabrication delivery. Model Space strictly preserves 1:1 metric physical geometry, while Layout Space provides calibrated paper dimensioning (e.g., ISO A3 420x297 mm), border title blocks, and viewport projections with locked scale ratios (e.g., 1:1, 1:20, 1:50).

This specification formalizes the **AutoCAD Layout & Sheet Production Engine** (`PG-ENG-SPEC-01`), establishing deterministic parameters, viewport clipping safeguards, non-printable layer isolation (`Defpoints`), and dynamic line-type scale harmonization (`PSLTSCALE=1`).

---

## 🗺️ 1. System Topology & Architecture Flow (圖一：系統總體拓撲與架構流向圖)

```mermaid
graph TD
    subgraph ModelDomain["📐 Model Space Domain (1:1 Physical Geometry)"]
        MS["Model Space Engine<br>(1:1 True Scale: mm/m)"]
        GeoEntities["Geometric Entities<br>(Harness, Connectors, Terminals)"]
        MS --> GeoEntities
    end

    subgraph LayoutDomain["📜 Layout & Paper Space Domain (Calibrated Sheet)"]
        PS["Page Setup Manager<br>(PC3 Plotter & Paper Size)"]
        TB["Standard Title Block Engine<br>(ISO A3 420x297 mm Anchor)"]
        VP["Multi-Viewport Projection Controller<br>(MVIEW Subsystem)"]
        LTS["Line-Type Scale Harmonizer<br>(PSLTSCALE=1 / MSLTSCALE=1)"]
        LayerGuard["Non-Plot Layer Sentry<br>(Defpoints / Viewport Isolation)"]
    end

    subgraph OutputDomain["🖨️ Deterministic Production Gateway"]
        CTB["Pen Table & Style Assigner<br>(monochrome.ctb / Custom CTB)"]
        VectorPDF["High-Precision Vector PDF Engine<br>(AutoCAD PDF / DWG To PDF.pc3)"]
        Audit["WORM Physical Plot Audit Log"]
    end

    GeoEntities -->|MVIEW Spatial Link| VP
    PS -->|Paper Boundaries| TB
    TB -->|Inner Printable Envelope| VP
    VP -->|Scale Locking: 1:N| LayerGuard
    LTS -->|Viewport Scale Compensation| LayerGuard
    LayerGuard --> CTB
    PS --> CTB
    CTB --> VectorPDF
    VectorPDF --> Audit
```

---

## ⏱️ 2. Full Lifecycle Sequence (圖二：全生命週期時序互動圖)

```mermaid
sequenceDiagram
    autonumber
    actor Sovereign as 🎖️ Jack Hu (Supreme Sovereign)
    participant Orchestrator as 👩‍💼 Layout Production Engine
    participant ModelSpace as 📐 Model Space (1:1)
    participant LayoutSpace as 📜 Layout Space Manager
    participant ViewportCtrl as 🔍 Viewport Controller (MVIEW)
    participant PlotEngine as 🖨️ Vector PDF / Plot Gateway

    Sovereign->>Orchestrator: 1. Dispatch Layout Production Order (Sheet=A3, Scale=1:50)
    Orchestrator->>ModelSpace: 2. Validate 1:1 geometry envelope & extents
    ModelSpace-->>Orchestrator: Bounding Box: [Xmin, Ymin, Xmax, Ymax]
    Orchestrator->>LayoutSpace: 3. Create/Select Layout ("Layout1") & execute Page Setup
    LayoutSpace->>PlotEngine: 4. Bind Plotter (DWG To PDF.pc3), Paper (ISO A3), CTB (monochrome.ctb)
    PlotEngine-->>LayoutSpace: Page Setup Verified (420.00 x 297.00 mm, 1:1 Paper Scale)
    Orchestrator->>LayoutSpace: 5. Insert & Align Standard Title Block (Anchor: [0, 0, 0])
    Orchestrator->>ViewportCtrl: 6. Execute MVIEW within Title Block printable region
    ViewportCtrl->>ModelSpace: 7. Project geometry & pan target center point
    ViewportCtrl->>ViewportCtrl: 8. Lock Viewport Scale (XP = 1/50) & Set DisplayLocked = TRUE
    Orchestrator->>LayoutSpace: 9. Set PSLTSCALE=1 & MSLTSCALE=1 (Sync line patterns)
    Orchestrator->>LayoutSpace: 10. Reassign Viewport entity to Defpoints / Viewport layer (No-Plot)
    Orchestrator->>PlotEngine: 11. Trigger Batch Plot / Vector PDF Export
    PlotEngine-->>Sovereign: 12. Deliver Zero-Clipping Vector PDF & Audit Receipt
```

---

## 🔄 3. Dynamic Values & Damping State Machine (圖三：動態數值與阻尼狀態轉換圖)

```mermaid
stateDiagram-v2
    [*] --> Idle : System Boot
    
    Idle --> LayoutInitializing : CMD_INIT_LAYOUT
    LayoutInitializing --> PageSetupConfigured : Apply PageSetup (Paper=A3, Plotter=PDF, CTB=monochrome)
    
    PageSetupConfigured --> TitleBlockAnchored : Insert Title Block (420x297mm, Offset=[0,0])
    TitleBlockAnchored --> ViewportCreated : Execute MVIEW (Calculate Printable Rect)
    
    ViewportCreated --> ScaleCalibrating : Bind Model Target Extents
    ScaleCalibrating --> ScaleLocked : Set Zoom XP (e.g. 1/50XP) + DisplayLocked = TRUE
    
    ScaleLocked --> LineScaleHarmonized : Enforce PSLTSCALE=1 & LTSCALE Sync
    
    LineScaleHarmonized --> LayerSafeguarded : Move Viewport to Defpoints (PlotFlag=FALSE)
    
    state LayerSafeguarded {
        [*] --> PreFlightAudit
        PreFlightAudit --> BoundaryPassed : Rect inside Printable Area (Margin >= 5mm)
        PreFlightAudit --> FaultBoundaryViolation : Margin < 5mm or Overlap
        FaultBoundaryViolation --> RollbackAdjustment : Damping Zoom (1.35x Auto-Fit)
        RollbackAdjustment --> PreFlightAudit
    }
    
    BoundaryPassed --> PlotReady : Gate 4 Safety Dual-Sign Pass
    PlotReady --> PlotCommitted : Trigger Vector PDF Direct-Plot
    PlotCommitted --> Idle : ZDR 0.00MB & Return Receipt
```

---

## 🛡️ 4. Safety Boundaries & Resource Guard (圖四：安全邊界與顯存熔斷防禦圖)

```mermaid
graph LR
    subgraph Safeguards["🛡️ Core Safety Gates (ASIL-D Standard)"]
        G1["Gate 1: Paper Extent Clamping<br>Margin >= 5.0mm<br>Zero Drawing Truncation"]
        G2["Gate 2: Viewport Scale Lock<br>DisplayLocked == TRUE<br>Anti-Wheel Drift Defense"]
        G3["Gate 3: Layer Non-Plot Isolation<br>Defpoints / Viewport Layer<br>Zero Viewport Border Output"]
        G4["Gate 4: Line Harmonization<br>PSLTSCALE == 1<br>Zero Solid-Line Degradation"]
    end

    subgraph ResourceEStop["⚡ Physical Resource E-Stop"]
        VRAM["VRAM E-Stop Guard<br>< 50GB Hard Ceiling"]
        ZDR["2-Pass ZDR Evaporation<br>Residual == 0.00 MB"]
        SRAM["SRAM Microsecond Kernel<br>Latency <= 1.85 us"]
    end

    G1 --> G2
    G2 --> G3
    G3 --> G4
    G4 --> VRAM
    VRAM --> ZDR
    ZDR --> SRAM
```

---

## 📊 5. Full Phase Resource Allocation & Defense Matrix (表一：全階段資源調配與防禦矩陣表)

| 階段序號 | 作戰階段名稱 (Phase Name) | 操作實體 (Target Entity) | 幾何與製程硬約束 (Hard Invariants) | 驗證標準與門禁閾值 (Verification Threshold) | 異常熔斷與回滾對策 (Fault Recovery SOP) |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **01** | **頁面設定與圖紙初始化**<br>`PAGE_SETUP_INIT` | 佈局空間 (Layout1)<br>`AcDbLayout` | • 出圖比例嚴鎖 `1:1`（圖紙空間以 mm 為單位）<br>• 圖紙尺寸嚴格指定 ISO 規範（如 A3: 420x297mm）<br>• 印表機綁定虛擬 PDF 驅動器 (`DWG To PDF.pc3`) | • `PageSetup.PlotPaperUnits == 0` (mm)<br>• `PageSetup.CanonicalMediaName` 匹配合法尺寸<br>• 印表機設備在線探活 | 設備缺失時自動降級至 `AutoCAD PDF (General Documentation).pc3`，杜絕出圖終止 |
| **02** | **標準圖框錨定與邊界校準**<br>`TITLE_BLOCK_ANCHOR` | 圖框圖元<br>`AcDbBlockReference` | • 圖框長寬精確吻合圖紙外輪廓（A3: 420x297mm）<br>• 錨定基準原點 `(0.0, 0.0, 0.0)`<br>• 圖框內容與繪圖邊界保留 $\ge 5.0\text{mm}$ 避印安全帶 | • `BlockRef.Position == (0, 0, 0)`<br>• 最大包圍盒 $X \le 420.0$, $Y \le 297.0$<br>• Anti-Mojibake 0% 亂碼審核 | 偵測破框時啟動 `1.35x` 剛性幾何阻尼自動縮放平移，校正至標準安全框內 |
| **03** | **視口劃分與精確比例鎖定**<br>`VIEWPORT_MVIEW_PROJECTION` | 視口圖元<br>`AcDbViewport` | • 透過 `MVIEW` 建立視口幾何矩形<br>• 根據模型包圍盒動態計算最優縮放比（如 1:50）<br>• 視口生成後**強制鎖定顯示 (`DisplayLocked = True`)** | • `Viewport.StandardScale` 或 `CustomScale == 1/Scale`<br>• `Viewport.DisplayLocked == True`<br>• 嚴禁滑鼠滾輪漂移 | 比例未鎖定前禁止進入後續工序；若比例失真，自動重新以 `Zoom [Center] [Scale]XP` 重置 |
| **04** | **線型比例空間自動協調**<br>`LINETYPE_SCALE_SYNC` | 全域線型狀態變數<br>`Database.Psltscale` | • 圖紙空間線型比例因子強制 `PSLTSCALE = 1`<br>• 模型空間線型比例因子維持 `MSLTSCALE = 1`<br>• 全域比例因子 `LTSCALE = 1.0` | • 查詢 DXF/COM 系統變數 `PSLTSCALE == 1`<br>• 虛線、中心線、點劃線間距符合 ISO 標註 | 若偵測到虛線退化為實線，立即發送 `REGENALL` 強制重算拓撲顯示 |
| **05** | **視口框圖層非列印隔離**<br>`NON_PLOT_LAYER_ISOLATION` | 視口外框邊線<br>`AcDbLayerTableRecord` | • 視口實體強制歸屬 `Defpoints` 或專屬 `Viewport` 圖層<br>• 專屬圖層屬性強制設置為「不可列印 (`Plottable = False`)」 | • `Layer.IsPlottable == False` 或 `Layer.Name == "Defpoints"`<br>• 出圖預覽中視口邊界可見度為 0% | 誤放於可列印圖層時，觸發自動贖回機制重設圖層屬性，杜絕視口黑框污染正式圖面 |
| **06** | **向量出圖與憑證核發**<br>`VECTOR_PLOT_EXPORT` | PDF 繪圖管線<br>`PlotEngine / PDF Export` | • 筆寬顏色映射對齊 `monochrome.ctb`（或專用彩印樣式）<br>• 出圖範圍固定為「佈局 (Layout)」<br>• 物理內存與顯存嚴格受控（VRAM < 50GB，ZDR 0.00MB） | • 匯出 PDF 解析度 $\ge 1200\text{DPI}$ 純向量格式<br>• 產出雜湊驗收回執憑證 | 發生印表機例外時啟動 3 秒記憶體蒸發重試機制，保證零殘留與無縫重繪 |

---

## 🔒 6. Sovereign Seal & Certification

本白皮書由最高統帥 **Jack Hu (霸丸哥)** 親自審定，指揮所正式刻石立憲。全體將士與自動化流水線嚴格依循本白皮書執行，不允許任何偷工減料或未鎖定視口違規出圖行為！

**簽章代碼**：`PG-SEAL-AUTOCAD-LAYOUT-WHITE-PAPER-20261107-0x9F08F9FB`
