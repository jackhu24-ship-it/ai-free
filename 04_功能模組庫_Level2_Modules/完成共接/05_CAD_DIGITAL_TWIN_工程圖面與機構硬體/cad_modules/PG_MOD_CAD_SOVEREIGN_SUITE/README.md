# PHANToM Grid :: AutoCAD 主權工程旗艦大模組 (PG_MOD_CAD_SOVEREIGN_SUITE)
> **模組代號**：`PG-MOD-CAD-TITAN` / `PG_MOD_CAD_SOVEREIGN_SUITE`  
> **統攝規模**：精密拉線 ✕ 零件圖塊 ✕ 5階識圖/GD&T ✕ 版面視口鎖定出圖 四大子系統端到端閉環  
> **規格標準**：ASIL-D 零腦裂、50GB 顯存硬熔斷、2-Pass ZDR (0.00MB) 物理置零、四圖一表無損完整落盤

---

## 🏛️ 模組定位與架構

本大模組為 PHANToM Grid 專為工業級 AutoCAD 工程繪圖、線束設計與製造識圖所打造的**航母級旗艦大模組**。
將全軍分散之 AutoCAD 專用技能全面聚合為四大內部子系統：

```text
PG_MOD_CAD_SOVEREIGN_SUITE/
├── subsystems/
│   ├── 01_routing/          # 子系統 1：精密繪圖與拉線 (OSNAP 零歪斜、FILLET R=0 閉合)
│   ├── 02_component/        # 子系統 2：零件圖塊管理 (BLOCK、ATTDEF、LISP、Python BOM)
│   ├── 03_inspector/        # 子系統 3：5階識圖與 GD&T (標題欄、圖層、公差配合、粗糙度)
│   └── 04_layout/           # 子系統 4：版面出圖管線 (A0~A4 視口鎖定、Defpoints、DWG To PDF)
├── pipeline/
│   └── cad_master_pipeline.py # 端到端一鍵全流程自動化審圖與出圖流水線
├── docs/
│   ├── charts/              # 旗艦四大架構圖 (系統拓樸、時序、狀態、安全邊界)
│   └── TABLE_01_DEFENSE_MATRIX.md # 表一：系統資源調配、臨界邊界與防禦矩陣表
└── tests/
    └── test_master_suite.py # 端到端 ASIL-D 閉環自測 (100% PASS)
```

---

## 🚀 統一控制台操作

在終端機輸入：
```powershell
cad
```
即可進入統一 1-N 互動式選單，或直接調用子模組：
```powershell
cad routing          # 精密拉線規範與檢查
cad component        # 零件圖塊與 BOM 萃取
cad inspector        # 5階圖面識讀與公差智審
cad layout           # 版面視口鎖定與批次出圖
cad test             # 執行大模組端到端自動化測試
cad status           # 輸出全軍大模組狀態 JSON
```
