# PHANToM Grid :: 表一：系統資源調配、臨界邊界與防禦矩陣表
> **文件編號**：`TABLE_01_DEFENSE_MATRIX.md`  
> **所屬模組**：`PG_MOD_CAD_SOVEREIGN_SUITE` (AutoCAD 工業工程主權大旗艦)  
> **統攝範圍**：精密拉線、零件圖塊、5階識圖/GD&T、版面製作與向量出圖四大子系統  
> **核心標準**：ASIL-D 零腦裂、CNS/ISO 繪圖標準、ASME Y14.5、50GB 顯存熔斷與 ZDR 0.00MB 物理置零

---

### 🛡️ 表一：系統資源調配、臨界邊界與防禦矩陣表 (Master Defense Matrix)

| 執行階段 (Phase) | 核心算子與模組 (Module / Kernel) | 資源與參數配置 (Resource Spec) | 致命失分/故障模式 (Anti-Pattern) | 門禁守衛與防禦標準 (Hard Gate) | 阻尼與修正策略 (Damping & Recovery) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress & Inspection** | `AutoCADDrawingInspector` / `Subsystem 3` | 5 階工程解構、ISO 286 孔軸配合、ISO 1302 粗糙度、GD&T 框格 | 標題欄比例遺失、圖層未分類、配合代號自相矛盾 | 欄位完整度 100%、配合形態（間隙/過渡/干涉）正確解析 | 自動識別標註異常並標記為待人工複核項目 |
| **Phase 2: Routing & Geometry** | `CADWireRoutingPipeline` / `Subsystem 1` | OSNAP 精確捕捉、正交模式、FILLET R=0、PLINE 連續線 | 89.98° 假垂直歪斜、轉角微小開口 Gap、線條片段零碎 | 正交角度誤差 $\le 0.001^\circ$、端點絕對閉合 | 自動執行 FILLET R=0 剛性修剪並轉為聚合線 |
| **Phase 3: Component & BOM** | `CADComponentEngine` / `Subsystem 2` | ATTDEF 圖塊屬性、AutoLISP 批次插入、Python BOM 萃取 | 球標 (Balloon) 與 BOM 表數量不符、料號重複遺漏 | 球標與 BOM 表雙向 100% 映射一致性硬校驗 | 自動比對差異清單並列出缺失零件料號 |
| **Phase 4: Layout & Packaging** | `BatchLayoutExportPipeline` / `Subsystem 4` | A0~A4 佈局、MVIEW 1:1 鎖定、Defpoints 圖層、PSLTSCALE=1 | 視口未鎖定導致滾輪縮放跑版、邊界外露列印、線型失真 | 視口鎖定 `DisplayLocked=True`、圖層 `Defpoints` | 強制鎖定視口屬性並自動載入標準出圖樣式 |
| **Phase 5: Governance & WORM** | `CentralDockingHub` / `ZDR Manager` | 50GB 顯存硬熔斷、SHA-256 唯一指紋簽章 | 暫存張量未銷毀、記憶體殘留超標、審計指紋遺失 | WORM 憑證簽發與 ZDR 雙重物理銷毀 (0.00MB) | 執行硬中斷 E-STOP 並寫入全軍拒絕收執聯 |

---

### ⚠️ AutoCAD 旗艦大模組四大守護天條 (Flagship Guard Invariants)
1. **視口防漂移天條 (Anti-Wheel Drift Invariant)**：所有佈局空間視口建立時，必須強制賦予 `DisplayLocked=True` 與 `Defpoints` 圖層，嚴禁未鎖定出圖。
2. **正交零歪斜天條 (Zero-Skew Drafting Invariant)**：所有電氣配線與外框線條強制開啟正交/OSNAP 約束，嚴禁任何 $89.98^\circ$ 微小歪斜。
3. **角隅零縫隙天條 (Zero-Gap Fillet Invariant)**：所有多線轉折處強制以 `FILLET R=0` 閉合，消滅非線性開口。
4. **球標物料一致天條 (BOM Parity Invariant)**：圖面球標標號與 BOM 表清單必須保持雙向 100% 對齊，不允許懸空圖塊。
