# GERBER_MANUFACTURING_SPEC.md
## SBW-CCU 6層車規高可靠性 PCB 製造製造規範 (IPC-6012 Class 3 Automotive)

### 1. 疊層設計 (Stackup Definition - 1.6mm Total Thickness)
- **Top Layer (L1 - Component & Signals)**: 2.0 oz Copper (70µm), 沉金 (ENIG: Au 0.05µm, Ni 4.0µm)
- **Dielectric 1-2**: Prepreg 1080 + 2116 (High-Tg FR4, Tg >= 180°C, Td >= 350°C)
- **Inner Layer 2 (L2 - Ground Plane)**: 1.0 oz Copper, 完整接地屏蔽，分割隔離模擬與功率地
- **Dielectric 2-3**: Core 0.35mm
- **Inner Layer 3 (L3 - 48V Power Bus / Power Traces)**: 2.0 oz Copper, 承載 120A 峰值轉向電流
- **Dielectric 3-4**: Prepreg 2116
- **Inner Layer 4 (L4 - 12V Logic & Gate Driver Signals)**: 1.0 oz Copper, 差分線阻抗 100Ω ± 10%
- **Dielectric 4-5**: Core 0.35mm
- **Inner Layer 5 (L5 - Secondary Ground)**: 1.0 oz Copper, 雙層地網對稱結構防翹曲
- **Bottom Layer (L6 - Power Stage & Heatsink Interface)**: 2.0 oz Copper, 大面積散熱過孔陣列 (Thermal Vias 0.3mm / Pitch 0.8mm)

### 2. 生產輸出檔案清冊 (Gerber File Manifest)
| 檔案名稱 | 說明 | 格式 |
| :--- | :--- | :--- |
| `SBW_CCU-F_Cu.gtl` | Top Copper (頂層銅箔) | RS-274X |
| `SBW_CCU-In1_Cu.g2` | Inner 1 Ground Plane (內層 1 地) | RS-274X |
| `SBW_CCU-In2_Cu.g3` | Inner 2 Power Plane (內層 2 48V 功率) | RS-274X |
| `SBW_CCU-In3_Cu.g4` | Inner 3 Signal Plane (內層 3 邏輯訊號) | RS-274X |
| `SBW_CCU-In4_Cu.g5` | Inner 4 Ground Plane (內層 4 備用屏蔽) | RS-274X |
| `SBW_CCU-B_Cu.gbl` | Bottom Copper (底層功率散熱) | RS-274X |
| `SBW_CCU-F_Mask.gts` | Top Solder Mask (頂層綠漆阻焊) | RS-274X (啞光黑啞漆) |
| `SBW_CCU-B_Mask.gbs` | Bottom Solder Mask (底層阻焊) | RS-274X |
| `SBW_CCU-F_SilkS.gto` | Top Silkscreen (頂層白油絲印) | RS-274X |
| `SBW_CCU-Edge_Cuts.gm1` | Board Outline (板框與銑槽) | RS-274X (160x120mm) |
| `SBW_CCU.drl` | Excellon NC Drill File (通孔鑽孔檔) | Excellon 2:4 Metric |
| `SBW_CCU-Pos.csv` | SMT Pick & Place File (座標貼片檔) | CSV (X, Y, Rotation, Layer) |
