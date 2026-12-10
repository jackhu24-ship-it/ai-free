# 模具鋼材開模與量產攤提工業成本分析 (MOLD_MANUFACTURING_COGS.md)
> **模組番號**：`PG-MOD-29-MOLD`  
> **標準規範**：車規與消費性電子級射出模具鋼材 (NAK80 / 718H / S136) 成本穿透  

---

## 一、 模具材料與加工成本組成 (4 層工業 BOM)
1. **模仁鋼材 (Core/Cavity Steel Material)**:
   - 預硬鏡面鋼 (NAK80 / HPM50): 適合高拋光外觀件，洛氏硬度 HRC 37~43。
   - 耐腐蝕不鏽鋼 (S136 / 420SS): 適合光學級與阻燃工程塑料 (PC/PA66+GF)。
2. **標準模座與導向件 (Standard Mold Base)**:
   - 富得巴 (Futaba) / 龍記 (LKM) 標準兩板模 / 三板模架 (S50C / 45# 中碳鋼)。
3. **CNC / EDM 加工與電極損耗**:
   - 3軸/5軸高速銑削加工工時 (High-speed CNC Machining)。
   - 紫銅 / 等靜壓石墨電極放電加工 (Sinker EDM)。
4. **隨形冷卻水路 3D 列印增材製造 (Conformal Cooling DMLS/SLM)**:
   - 18Ni300 / MS1 模具鋼粉末床熔融，縮短冷卻週期 30%~45%。

---

## 二、 量產攤提計算模型 (Amortization Formula)
$$\text{Part Tooling Cost} = \frac{\text{Total Mold Cost}}{\text{Production Volume (EAU)}} + \text{Shot Cost (Cycle Time} \times \text{Machine Rate)}$$
- **目標射出週期 (Target Cycle Time)**: 隨形冷卻導入後，由 32s 壓減至 18s。
- **良率指標 (Yield Target)**: 拔模角 $\ge 1.5^\circ$ 與零咬模，良品率 $\ge 99.85\%$。
