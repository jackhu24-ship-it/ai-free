# PHANToM Grid :: SolidWorks 雙軌導出與幾何轉換引擎 (MOD_SOLIDWORKS_EXPORT_ENGINE)
> **模組代號**：`PG-MOD-SW-EXPORT`  
> **核心架構**：SolidWorks ActiveX/COM 遠端遙控 ✕ ISO 10303-21 STEP 導出 ✕ glTF 2.0 Binary (GLB) PBR 展廳轉換  
> **規格標準**：ASIL-D 零腦裂、50GB 顯存硬熔斷、2-Pass ZDR (0.00MB) 物理置零、四圖一表無損完整落盤

---

## 🎯 模組定位與作戰目標

本模組透過 Python Windows COM 物件模型（`win32com.client`）或無頭確定性編譯管線，在幾何模型建立完成後，一鍵自動將 SolidWorks 零件導出為兩種最關鍵的工業與商業格式：

1. **STEP 檔 (`.step`)**：保留精確的數學 B-Rep 曲面與公差，專門用來發包給工廠進行 CNC 數控加工、模具開模與精密裝配。
2. **GLB 檔 (`.glb`)**：打包幾何網格與 PBR 物理材質，專門用來拖入純網頁 3D 商業展廳（`web_studio/`），供客戶在瀏覽器中 360° 零延遲旋轉把玩。

---

## 🚀 執行指令

```powershell
# 執行一鍵導出對接商業展廳資產庫
python 02_模組專區_Level2_CommonModules/cad_modules/MOD_SOLIDWORKS_EXPORT_ENGINE/scripts/export_step_glb.py

# 輸出結構化 JSON 驗收報告
python 02_模組專區_Level2_CommonModules/cad_modules/MOD_SOLIDWORKS_EXPORT_ENGINE/scripts/export_step_glb.py --json
```

---

## 🏛️ 四圖一表規格白皮書 (Rule §3.4.38)

- **圖一：系統拓樸圖** (`docs/charts/01_system_topology.mmd`)
- **圖二：時序圖** (`docs/charts/02_sequence_flow.mmd`)
- **圖三：狀態圖** (`docs/charts/03_state_machine.mmd`)
- **圖四：安全邊界圖** (`docs/charts/04_security_boundary.mmd`)
- **表一：系統資源調配、臨界邊界與防禦矩陣表** (`docs/TABLE_01_DEFENSE_MATRIX.md`)
