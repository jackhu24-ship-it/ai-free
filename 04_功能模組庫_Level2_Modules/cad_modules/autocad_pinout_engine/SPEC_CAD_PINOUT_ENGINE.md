# 🏛️ SPEC_CAD_PINOUT_ENGINE: 接插件引腳過濾、同編號串接與等比縮放排版技術白皮書

> **最高指揮官**：🎖️ 霸丸總指揮官 Jack Hu (Solo Architect / 唯一終審大印)  
> **執行秘書處**：👩‍💼 小米海關安檢署  
> **專案抽屜**：`02_模組專區_Level2_CommonModules/cad_modules/autocad_pinout_engine/`  
> **模組代號**：`PG-MOD-CAD-01 (autocad_pinout_engine)`  
> **法定立憲標準**：📘《100%學習模組部件》✕ 方案 A 檔案樹置頂 ✕ AutoCAD 2021 COM/LISP 雙軌 ✕ ISO 26262 ASIL-D 線束審計  
> **法定落款收執**：`[ RATIFIED & CO-SIGNED BY: 🎖️ COMMANDER JACK HU ✕ 👩‍💼 EXECUTIVE SECRETARY XIAOMI ]`  

---

### 📂 模組實體檔案結構樹狀圖 (方案 A: 架構抽屜宣告)

```text
G:\我的雲端硬碟\260803_opencode\
│
├── 📜 AGENTS.md                                                           # 👑 全軍母法典 (SSOT，指針穿透至大總表)
├── 🌐 handoff.md                                                          # 🌐 全域主權交接斷點大盤
│
├── ⚙️ 02_模組專區_Level2_CommonModules\                                    # 👈 🌟【母體下獨立通用模組專區】
│   └── cad_modules\                                                       # 📐【工規 CAD 類別專用抽屜】
│       └── autocad_pinout_engine\                                         # 🔌【本模組實體專屬抽屜】
│           ├── SPEC_CAD_PINOUT_ENGINE.md                                  # 👈 [本白皮書] 四圖一表技術白皮書真身
│           ├── pinout_spec.py                                             # 軌道 B: 引腳直徑、文字搜尋鄰域與 4 大擴充 Hook
│           ├── pinout_runner.py                                           # 軌道 A: 四階段狀態機 ✕ 擴充外掛熱接座
│           ├── pin_filter_and_scale.lsp                                   # 實體 AutoLISP 一鍵執行腳本
│           ├── test_pinout_closure.py                                     # 五大工程閉環測試 (空腳/熔斷/ZDR/縮放/Hook)
│           ├── task_spec.yaml                                             # 黑盒任務驗收合約規格
│           ├── run_test_task.py                                           # 任務級黑盒雙場景極限驗收腳本
│           └── keywords_recipe.md                                         # 🎯 統帥提示詞/關鍵語意圖對照表
│
└── 03_研發專區\                                                           # 🔬【大型系統研發專區母港】
    └── PHANTOM_GRID_Aria_Titan\
        └── 00_System\Standards\
            ├── GLOBAL_ELEMENTS_REGISTRY.md                                # 📚 全域大總表 (在此登記 MOD-CAD-01 指針)
            └── CORE_PITFALLS_LEDGER.md                                    # 🛡️ 避坑裝甲庫 (排版與幾何天條)
    
 ```

### 圖一：系統總體架構與拓撲圖 (graph TD)

```mermaid
   graph TD
    subgraph CAD_Drawing["[AutoCAD 2021 圖紙現場 (Drawing1.dwg / WCS)]"]
        ConnectorBody["🔌 插頭幾何實體<br/>(Connector Body 封閉外框)"]
        PinArray["🔘 引腳幾何陣列<br/>(Pins: AcDbCircle 直徑 1.5~2.5mm)"]
        PinLabels["🏷️ 引腳編號文字<br/>(AcDbText / AcDbMText, 如 1, 2, 3...)"]
        EmptyPins["⚪ 未標註文字之空腳<br/>(Unused Pins / NC 懸空腳位)"]
        TargetTableGrid["📑 圖紙右側固定定義表格<br/>(Pinout Matrix Table Cells)"]
    end

    subgraph Phase1_Scan["[Phase 1: Ingress 幾何選集掃描與鄰域探測]"]
        IngressSelection["框選插頭幾何與文字標籤選集<br/>(SelectionFilter: CIRCLE + TEXT)"]
        CircleDetector["圓形幾何提取器<br/>(Centroid (x, y), Radius r)"]
        RadiusSearch["鄰域半徑探測門禁<br/>(Bounding Box Radius <= 5.0mm)"]
        Hook_PreScan["🔌 Hook 1: pre_scan_hook<br/>(預留: 自訂圖元過濾)"]
    end

    subgraph Phase2_Decision["[Phase 2: Staging 空腳過濾與有效引腳分類]"]
        TagMatchCheck{"探測半徑內<br/>是否有有效編號？"}
        DropNC["🚫 判定為空腳 (NC / 未使用)<br/>【物理拋棄：不連線、不縮放、不入表】"]
        ActivePinCluster["✅ 判定為有效使用腳位<br/>【引腳圓形 + 編號文字綁定為群組】"]
        Hook_CustomPin["🔌 Hook 2: custom_pin_eval<br/>(預留: 方形/異形腳位評估)"]
    end

    subgraph Phase3_Transform["[Phase 3: Compute 同編號串接與等比縮放排版]"]
        WireJoinEngine["同編號多段線串接核心<br/>(JOIN / PEDIT 連接同標籤線段)"]
        ScaleDownUnit["等比縮小變換核心<br/>(SCALE: 0.5x / 0.2x 基準縮小)"]
        TableAligner["表格單元格對齊器<br/>(Centroid 幾何中心移動對位)"]
        Hook_PostTransform["🔌 Hook 3: post_transform<br/>(預留: 尺寸標註與走線防干涉)"]
    end

    subgraph Phase4_Governance["[Phase 4: Governance 圖層歸位與 BOM 報表輸出]"]
        LockLayer["圖層標準化歸位與鎖定<br/>(0_Pins, 0_Harness, 0_Table)"]
        BOMExport["引腳對照表與 BOM 清單匯出<br/>(pinout_matrix.csv / Markdown)"]
        Hook_BOMExport["🔌 Hook 4: bom_export<br/>(預留: 第三方 ERP/MES 匯出)"]
    end

    ConnectorBody --> IngressSelection
    PinArray --> IngressSelection
    PinLabels --> IngressSelection
    EmptyPins --> IngressSelection

    IngressSelection --> Hook_PreScan
    Hook_PreScan --> CircleDetector
    CircleDetector --> RadiusSearch
    RadiusSearch --> TagMatchCheck

    TagMatchCheck -->|"無編號文字 (空腳)"| DropNC
    TagMatchCheck -->|"有編號文字 (有效腳)"| ActivePinCluster
    ActivePinCluster --> Hook_CustomPin

    Hook_CustomPin --> WireJoinEngine
    WireJoinEngine --> ScaleDownUnit
    ScaleDownUnit --> TableAligner
    TableAligner --> Hook_PostTransform
    Hook_PostTransform --> TargetTableGrid

    Hook_PostTransform --> LockLayer
    LockLayer --> BOMExport
    BOMExport --> Hook_BOMExport

 ```

### 圖二：全生命週期時序互動流向圖 (sequenceDiagram)

```mermaid
   sequenceDiagram
    autonumber
    actor Commander as 🎖️ 霸丸總指揮官 Jack 哥
    participant Agent as AUTOCAD_AGENT (中樞大腦)
    participant AutoCAD as AutoCAD 2021 繪圖引擎
    participant Engine as PG-MOD-CAD-01 核心
    participant BOM as 報表審計單元

    Commander->>Agent: 1. 下達關鍵語：「同編號串接排版」或開啟圖面
    Agent->>Engine: 2. 調用 pinout_runner.py 載入規格契約與擴充 Hook
    Engine->>AutoCAD: 3. 注入 AutoLISP 指令 (ProcessConnectorPins)
    AutoCAD->>AutoCAD: 4. 框選插頭幾何並掃描所有引腳與標註文字
    AutoCAD->>Engine: 5. 回傳所有圖元座標、直徑與鄰近文字數據
    Engine->>Engine: 6. 執行空腳辨識：未帶標籤圓形一律標記為 NC 物理拋棄
    Engine->>AutoCAD: 7. 下達同編號導線 JOIN 串接指令
    Engine->>AutoCAD: 8. 下達基準點複製與 SCALE 縮小指令 (0.5x / 0.2x)
    AutoCAD->>AutoCAD: 9. 精準平移對齊至右側固定表格單元格內
    Engine->>BOM: 10. 提取有效引腳清單與孔位座標陣列
    BOM-->>Commander: 11. 交付重構圖紙與 pinout_matrix.csv 引腳清單！

 ```

### 圖三：動態數值與阻尼狀態轉移圖 (stateDiagram-v2)

```mermaid
   stateDiagram-v2
    [*] --> Phase1_IDLE: 待命狀態 (等待統帥提式詞指令)
    Phase1_IDLE --> Phase2_SCANNING: 捕捉到插頭圖形與文字選集 (SelectionSet)
    
    state Phase2_SCANNING {
        [*] --> CheckEntity: 遍歷選集圖元
        CheckEntity --> IdentifyCircle: 圖元為圓形 (PIN 腳位)
        IdentifyCircle --> SearchLabel: 搜尋 5.0mm 鄰域文字
        SearchLabel --> TaggedActive: 找到文字標籤 -> 標記為 ACTIVE PIN
        SearchLabel --> UntaggedNC: 無文字標籤 -> 判定為 NC 空腳 (Drop)
    }

    Phase2_SCANNING --> Phase3_TRANSFORM: 篩選完畢 (有效引腳集合就緒)
    
    state Phase3_TRANSFORM {
        [*] --> JoinLines: 同編號導線 JOIN 串接成連續多段線
        JoinLines --> CopyEntities: 複製有效引腳與導線至暫存區
        CopyEntities --> ScaleDown: 等比縮小比例 (Scale <= 1.0)
        ScaleDown --> AlignTable: 幾何中心移動對齊表格單元格
    }

    Phase3_TRANSFORM --> Phase4_GOVERNANCE: 排版定位完成
    Phase4_GOVERNANCE --> Phase1_IDLE: 圖層 ByLayer 鎖定 / 匯出 BOM / 復歸待命

 ```

### 圖四：安全邊界、顯存熔斷與幾何防護隔離圖 (graph LR)

```mermaid
   graph LR
    subgraph Geometric_Boundary["[幾何約束與搜尋邊界]"]
        G1["標籤搜尋半徑: Radius <= 5.0mm"]
        G2["空腳判定門禁: 無文字即刻 NC 隔離"]
        G3["縮放比例限制: Scale >= 0.05x 防破框"]
        G4["表格單元邊距: Safe Margin >= 2.0mm"]
    end

    subgraph Protection_Actions["[防護隔離與處置動作]"]
        A1["未標籤空腳 100% 物理拋棄 (不入表/不連線)"]
        A2["同標籤多段線強制 JOIN 封閉 (零碎片線段)"]
        A3["圖元自動置中平移 (防擠壓吃字/防出界)"]
        A4["COM 通訊 1000ms 逾時釋放鎖 (防軟體假死)"]
    end

    subgraph Governance_Vault["[圖紙規範與審計收執]"]
        V1["標準圖層強制歸位 (0_Pins, 0_Harness, 0_Table)"]
        V2["ByLayer 顏色淨化 (消除個別手動覆蓋色)"]
        V3["BOM 報表不可篡改 SHA-256 存證收執"]
    end

    G1 --> A1
    G2 --> A1
    G3 --> A2
    G4 --> A3
    A1 --> V1
    A2 --> V1
    A3 --> V2
    A4 --> V3 

```
---

### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 核心監測指標與合約變數 | 正常規格 (Nominal) | 臨界超標門檻 (Critical Limit) | 自動防禦處置動作 (Action) | Fallback 逃生路徑 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress**<br/>選集獲取與圖元過濾 | **圖元數量上限**<br/>(`selection_entity_count`) | <= 500 個圖元 | **> 2000 個圖元**<br/>(非預期全選圖面) | 拒絕全域批次處理，提示縮小框選區域至單一插頭幾何。 | 僅過濾當前視圖 (ViewExtents) 內之圖元 |
| **Phase 1: Ingress**<br/>引腳標籤搜尋鄰域 | **文字搜尋半徑**<br/>(`pin_label_search_radius_mm`) | 半徑 <= 5.0 mm | **> 8.0 mm**<br/>(文字距離過遠失聯) | 判定為失聯引腳，拒絕自動關聯，標記警告日誌。 | 需統帥人工點選指定引腳標籤 |
| **Phase 2: Staging**<br/>空腳過濾判定 (NC) | **未編號空腳過濾率**<br/>(`empty_pin_drop_ratio`) | 100% 物理排除 | **偵測到未編號引腳被串接**<br/>(邏輯防線擊穿) | 即刻中止串接流水線，強制將無標籤圓形自 ActiveSet 移除。 | 回退至純人工選取模式 |
| **Phase 3: Compute**<br/>同編號多段線串接 | **斷裂線條串接成功率**<br/>(`polyline_join_success_rate`) | 100% 閉合多段線 | **存在端點距離 > 0.1mm 未閉合**<br/>(導線幾何斷裂) | 自動在端點間注入微小延伸線 (Fuzz Distance <= 0.2mm) 強制閉合。 | 保留原獨立線段並標註端點標籤 |
| **Phase 3: Compute**<br/>等比縮小與表格定位 | **表格單元邊距安全度**<br/>(`table_cell_safe_margin_px`) | 邊距 >= 2.0 mm | **< 1.0 mm 或文字破框**<br/>(圖元超出表格格子) | 啟動字體與線條自適應降階縮小 (Scale 係數再降 0.8x) 並重新居中。 | 自動在表格外部擴充備用引腳附表 |
| **Phase 4: Governance**<br/>圖層重構與 ByLayer 淨化 | **圖層歸位一致性**<br/>(`layer_bylayer_conformity`) | 100% ByLayer | **存在手動獨立色 (Color Override)**<br/>(圖紙顏色污染) | 強制將實體顏色屬性改寫為 256 (ByLayer)，線寬改為 -1 (ByLayer)。 | 凍結圖層並輸出樣式異常報表 |
| **Phase 4: Governance**<br/>引腳定義表清單產出 | **BOM 引腳統計一致性**<br/>(`pinout_bom_checksum`) | 實體引腳數 == 表格引腳數 | **數量不匹配**<br/>(漏計或重複計數) | 觸發硬性門禁阻斷落盤，重新校驗 ActiveSet 集合雜湊值。 | 輸出帶問號之待確認人工校驗清單 |