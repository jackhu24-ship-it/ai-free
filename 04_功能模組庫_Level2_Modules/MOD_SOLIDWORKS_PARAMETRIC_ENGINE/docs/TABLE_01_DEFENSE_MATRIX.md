# PHANToM Grid :: 表一：系統資源調配、臨界邊界與防禦矩陣表
> **文件編號**：`TABLE_01_DEFENSE_MATRIX.md`  
> **所屬模組**：`MOD_SOLIDWORKS_PARAMETRIC_ENGINE` (PG-MOD-SW-AUTO)  
> **執行目標**：實現從 JSON 規格書讀取數據、自動化建立 3D 方塊、執行 FeatureCut4（自動鑽孔） 與 FeatureFillet（導圓角加工） 的全自動閉環流水線  
> **法規遵循**：Rule §3.4.35 純英文 ASCII 輸出與防引號撕裂天條、Rule §3.4.38 白皮書四圖一表無損完整落盤天條

---

### 🛡️ 表一：系統資源調配、臨界邊界與防禦矩陣表 (Defense Matrix)

| 執行階段 (Phase) | 核心算子與模組 (Module / Kernel) | 資源與參數配置 (Resource Spec) | 致命失分/故障模式 (Anti-Pattern) | 門禁守衛與防禦標準 (Hard Gate) | 阻尼與修正策略 (Damping & Recovery) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | `JsonIngressParser` / `SpecGuard` | `configs/parts_batch_spec.json`、長度單位米/毫米 | 幾何尺寸 $\le 0$、孔徑超出零件邊界、半徑大於厚度 | 嚴格數值校驗 ($L, W, T > 0$ 且 $D_{hole} < \min(L, W)$) | 自動攔截不合格零件並套用預設工業標準公差 |
| **Phase 2: Staging** | `PartDocStaging` / `PlaneSelector` | SolidWorks Part 範本 (`Part.prtdot`)、基準面 | 範本路徑遺失、基準面無法選取、COM 請求超時 | 範本存在性與 Top Plane 特徵選取硬校驗 | 自動切換至無頭 VBA 巨集編譯模式 (Zero Crash) |
| **Phase 3: Compute** | `MachiningEngine` / `FeatureManager` | `FeatureExtrusion3`、`FeatureCut4`、`FeatureFillet` | 填料拉伸厚度為零、除料切空、導角破面 | 拓撲連續性驗證與實體體積大於零斷言 | 啟動 1.35x 剛性幾何阻尼並回退至最小安全導角 |
| **Phase 4: Governance** | `WORMReceiptGuard` / `ZDR Manager` | 50GB 顯存硬熔斷、SHA-256 唯一指紋簽章 | 零件未儲存即關閉、殘留進程佔用、審計日誌遺失 | WORM 憑證簽發與 ZDR 雙重物理銷毀 (0.00MB) | 執行硬中斷 E-STOP 並寫入審計收執聯 |

---

### ⚠️ SolidWorks 參數化加工防護守則
1. **孔徑防破邊 (Zero Overlap Guard)**：鑽孔直徑必須小於零件寬度與長度之最小值，並保留至少 $2 \times \text{公稱壁厚}$ 之安全裕度。
2. **導圓角防切穿 (Fillet Feasibility Guard)**：導圓角半徑 $R$ 強制小於零件厚度 $T$，防止邊緣除料時發生自交破面或拓撲破壞。
3. **字串防撕裂 (Rule §3.4.35)**：所有終端輸出與日誌紀錄嚴禁包含未轉義之特殊引號，一律採用純 ASCII 英文格式輸出。
