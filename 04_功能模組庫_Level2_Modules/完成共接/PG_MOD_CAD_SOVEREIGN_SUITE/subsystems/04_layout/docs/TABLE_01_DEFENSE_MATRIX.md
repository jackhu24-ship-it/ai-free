# PHANToM Grid :: 表一：系統資源調配、臨界邊界與防禦矩陣表
> **文件編號**：`TABLE_01_DEFENSE_MATRIX.md`  
> **所屬模組**：`cad_layout_production_engine` (PG-MOD-34-LAYOUT)  
> **核心標準**：ASIL-D 零腦裂、DWG To PDF.pc3 向量導出、Defpoints 視口隔離與鎖定防護、PSLTSCALE=1

---

### 🛡️ 表一：系統資源調配、臨界邊界與防禦矩陣表 (docs/TABLE_01_DEFENSE_MATRIX.md)

| 執行階段 (Phase) | 核心算子與模組 (Module / Kernel) | 資源與參數配置 (Resource Spec) | 致命失分/故障模式 (Anti-Pattern) | 門禁守衛與防禦標準 (Hard Gate) | 阻尼與修正策略 (Damping & Recovery) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | `ModelSpaceIngress` / `1:1 Engine` | 1:1 實際幾何座標、毫米/公尺單位系 | 幾何尺寸基準錯誤、單位混淆、未依實際比例繪製 | 1:1 幾何精度與單位校驗 100% 通過 | 自動套用標準圖幅與比例換算校正 |
| **Phase 2: Staging** | `LayoutStaging` / `Page Setup` | A3/A4 佈局頁面、DWG To PDF.pc3 驅動 | 頁面設定未鎖定、紙張尺寸跑版、CTB 樣式遺失 | 佈局 1:1 輸出與圖幅邊界硬校驗 | 自動載入標準出圖樣式與頁面設定 |
| **Phase 3: Compute** | `ViewportEngine` / `MVIEW` | 視口比例（如 1:50、1:100）、Defpoints 圖層 | 視口比例未鎖定導致縮放漂移、視口邊線外露 | 視口比例鎖定且邊線位於 Defpoints 圖層 | 強制鎖定視口比例並將邊線設為不列印 |
| **Phase 4: Governance** | `PlotGovernance` / `PSLTSCALE` | 向量 PDF 導出、線型比例（PSLTSCALE=1） | 佈局中線型變成實線、圖框文字重疊或超出邊界 | WORM 憑證簽發與向量 PDF 輸出檢核 | 執行硬中斷 E-STOP 並重新調整視口與線型 |

---

### ⚠️ AutoCAD 版面佈局安全警告 (Safety Warning)
> **在佈局空間調整視口比例後，務必在性質面板中將「顯示鎖定 (Display Locked)」設為「是 (Yes)」，並確保視口圖層為 `Defpoints`，否則不小心滾動滑鼠滾輪會直接破壞精確的出圖比例！**
