# PHANToM Grid :: Specification Whitepaper
# MOD_PG_TWIN_VIRTUAL_DYNO: 車載五大物理場數位孿生虛擬底盤動力台與極端工況閉環仿真子模組

> **規格版本**：`v1.0.0-ASIL-D-SOVEREIGN`  
> **模組代號**：`PG-MOD-SUB-TWIN-DYNO` (`pg_twin_virtual_dyno`)  
> **統帥立憲授權**：依據 Rule 199 由指揮官小米自主立項研發建置，強化全軍五大車載物理場動態閉環仿真能力。

---

## 1. 系統拓撲與定位 (System Topology)
本子模組作為 PHANToM Grid 車載多物理場核心與決策系統之間的動態仿真樞紐，匯聚五大物理場即時 CAN-FD 遙測：
- **MOD-01 STGCA (0x4D0)**: 4D 時空幾何錨定殘差 $e$
- **MOD-38 ATMOS (0x4E0)**: 大氣風場、橫向風切 $v_{cross}$、光學消光係數 $\beta$
- **MOD-39 TERRAIN (0x4F0)**: 地形輪廓、土壤/路面抓地摩擦係數 $\mu$、坡度 $\theta$
- **MOD-40 CHASSIS_BUS (0x4C0)**: 底盤中央仲裁權重 $W_{danger}$
- **MOD-37 OPTO (0x4B0)**: 光電失真指數、雨滴散射、EMP 干擾

虛擬馬力機（Virtual Dyno）整合四輪輪速、轉矩分配、滑移率與側向穩定性，即時閉環驗證車載控制演算法之 ASIL-D 安全冗餘。

---

## 2. 四圖一表規格矩陣 (Four Diagrams & One Table)

### 2.1 四圖一覽
- **Fig 1**: [fig1_system_topology.mmd](../diagrams/fig1_system_topology.mmd) - 頂層多物理場輸入與虛擬底盤動力學拓撲。
- **Fig 2**: [fig2_temporal_sequence.mmd](../diagrams/fig2_temporal_sequence.mmd) - 64B CAN-FD 採樣、剛性阻尼計算與逃逸制動時序。
- **Fig 3**: [fig3_state_machine.mmd](../diagrams/fig3_state_machine.mmd) - Ingress ➔ Staging ➔ Compute ➔ Governance 狀態機。
- **Fig 4**: [fig4_defense_matrix.mmd](../diagrams/fig4_defense_matrix.mmd) - 50GB VRAM 熔斷與 2-Pass ZDR 清零安全防衛陣列。

### 2.2 一表：防禦與物理約束矩陣 (Table 01: Defense & Constraint Matrix)

| 物理參量 / 邊界條件 | 觸發閾值 | 防禦動作 | 反應延遲 | 安全等級 |
| :--- | :--- | :--- | :--- | :--- |
| **路面摩擦係數 $\mu$** | $\mu < 0.20$ (黑冰/積水泥濘) | 差速全鎖，蠕行限速 $20\text{ km/h}$，啟動 $1.35\times$ 剛性阻尼 | $\le 1.85\mu\text{s}$ | ASIL-D |
| **橫向強烈風切 $v_{cross}$** | $> 55.0\text{ m/s}$ (暴風切變) | 逆風舵角補償，動力扭矩削弱 40% | $\le 2.50\mu\text{s}$ | ASIL-D |
| **4D 幾何對極殘差 $e$** | $e > 0.25$ (空間發散) | 逃逸錐介入，緊急點煞 $-9.8\text{ m/s}^2$ | $\le 1.50\mu\text{s}$ | ASIL-D |
| **單卡 VRAM 警戒線** | $\ge 48.0\text{ GB}$ | 拋棄高頻外觀神經層，回退純剛性物理求解 | $\le 50\mu\text{s}$ | ASIL-D |
| **單卡 VRAM 熔斷線** | $\ge 50.0\text{ GB}$ | E-STOP 硬熔斷，觸發 2-Pass ZDR (0.00MB) | $\le 10\mu\text{s}$ | ASIL-D |

---

## 3. 雙軌工程實施架構 (Dual-Track Architecture)
- **Track A (外殼狀態機 `runner.py`)**：四階段生命週期管理、意圖解析、7 吋遙測中樞通報、WORM 審計憑證簽署。
- **Track B (微內核算子 `virtual_dyno_engine.py` / `dyno_math_kernel.py`)**：純物理幾何與數值運算、向量化輪速滑移計算、1.35x 剛性阻尼乘法器、零拷貝張量映射。
