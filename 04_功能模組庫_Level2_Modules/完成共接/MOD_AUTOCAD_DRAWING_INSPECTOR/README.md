# PHANToM Grid :: MOD_AUTOCAD_DRAWING_INSPECTOR
## AutoCAD 圖面識讀、5階工程解構與智審稽核引擎 (AutoCAD Drawing Inspection & Structural Deconstruction Engine)

> **全軍編號**：`PG-MOD-37-INSPECTOR` / `MOD_AUTOCAD_DRAWING_INSPECTOR`  
> **最高統帥**：🎖️ Jack Hu (霸丸哥)  
> **中樞指揮**：👩‍💼 指揮官小米 (Commander Xiaomi)  
> **安全等級**：ASIL-D 零腦裂合規 / ZDR (Zero Data Retention)  
> **技術標準**：CNS / ISO 國際工程識圖與裝配體審查標準  

---

## 🏛️ 一、5 階宏觀到微觀系統化看圖法典

1. **第 1 階：查閱圖框與標題欄 (Title Block - 掌握背景資訊)**
   - 檢視右下角圖框標題欄：確認圖面名稱、專案代號、繪圖比例、版次 (Revision)、單位（公釐 mm 或英寸 inch）及設計/審核簽章，建立空間尺度第一概念。
2. **第 2 階：檢視圖層與物件結構 (Layers - 拆解圖面資訊層級)**
   - 調用 `LAYER` 管理器：拆解輪廓線、中心線、尺寸標註、填充線與水電/管線層，透過圖層開關迅速釐清核心受力與骨架結構。
3. **第 3 階：區分模型空間與配置空間 (Model vs. Layout - 確認全貌與出圖視圖)**
   - `Model`（1:1 完整幾何幾何全貌）與 `Layout`（正式出圖視圖、多重剖面、局部放大詳圖），嚴格核對剖面線 (Section Line) 與對應視圖代號。
4. **第 4 階：閱讀技術備註與規範 (General Notes - 掌握隱性設計限制)**
   - 審查四周或空白處之技術規範：表面粗糙度 (Ra)、材料材質規格、熱處理、焊接標準、公差等級與安規限制。
5. **第 5 階：核對尺寸標註與零組件表 (Dimensions & BOM - 精確尺寸與裝配邏輯)**
   - 檢查基準面、幾何公差 (GD&T) 及零件球標 (Balloon) 與材料明細表 (BOM) 的雙向對齊與裝配相對關係。

---

## 🏛️ 二、四圖一表架構白皮書

### 1. 系統拓樸圖 (`docs/charts/01_system_topology.mmd`)
```mermaid
graph TD
    Drawing["AutoCAD 實體圖面 (*.dwg / *.dxf)"] --> Step1["第 1 階：查閱圖框與標題欄 (Title Block)"]
    Step1 --> Step2["第 2 階：檢視圖層與物件結構 (Layers)"]
    Step2 --> Step3["第 3 階：區分模型與配置空間 (Model vs. Layout)"]
    Step3 --> Step4["第 4 階：閱讀技術備註與規範 (General Notes)"]
    Step4 --> Step5["第 5 階：核對尺寸標註與零組件表 (Dimensions & BOM)"]
    Step5 --> AuditPass["ASIL-D 審計放行 + WORM SHA-256 + ZDR 0.00MB"]
```

### 2. 表一：系統資源調配、臨界邊界與防禦矩陣表 (`docs/tables/module_specification_matrix.csv`)
| 步驟 | 檢驗指標 | 目標參數 | 臨界邊界 | 回退防禦機制 |
| :--- | :--- | :--- | :--- | :--- |
| **Step 1** | 標題欄檢驗 | 比例、版次、工程單位 | 比例 $> 0$、單位合法 (mm/inch) | 鎖死尺寸計算並警告 |
| **Step 2** | 圖層分級檢驗 | 輪廓、中心線、尺寸標註層 | 嚴禁所有物件擠在 Layer 0 | 拒絕審查，要求圖層分離 |
| **Step 3** | 空間視口吻合 | 剖面線索引與詳圖代號 | 剖面線號 == 詳圖視圖號 | 標註剖面索引缺失警報 |
| **Step 4** | 技術備註覆蓋 | 材料規格、表面處理、公差 | 核心備註覆蓋率 100% | 提示隱性設計限制未宣告 |
| **Step 5** | 球標-BOM 雙向比對 | 零件球標編號與數量 | 球標集合 == BOM 清單項目 | 發起裝配缺件/幽靈件警報 |
