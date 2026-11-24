# TASK-019: PHANTOM GRID :: BATTERY NEURAL PREDICTOR (車載高壓 BMS 電池健康小波預測神經儀)

**任務編號**：`TASK-PG-2026-019`（第 15 把）  
**分派對象**：特戰工兵 Bob (C:\ibm-bob\01_WORKSPACE)  
**最高指揮官指導**：「打造出來多是 PHANTOM GRID」——車載高壓鋰電池電芯 SOH 衰退與熱失控阻斷神經大腦，純數學物理微秒級建模！

---

## 1. 核心規格
1. **電化學等效電路模型 (Thevenin ECM)**：純 Python 離散微積分求解 OCV、內阻 $R_0$、擴散阻抗 $R_{ct}/C_{dl}$。
2. **SOH 衰退小波神經預測器**：基於充放電安時積分（Coulomb Counting）與內阻增長曲線，預測電池剩餘壽命（RUL）。
3. **熱失控 (Thermal Runaway) 早期突波熔斷門禁**：$\frac{dT}{dt} > 1.5^\circ\text{C/s}$ 瞬間切入接觸器切斷狀態。
4. **純向量電芯壓差衰退曲線圖直出**：`bms_cell_degradation_curve.svg`。
5. **CLI 指令**：`pg-bms simulate`, `pg-bms health`, `pg-bms curve`, `pg-bms info`。
6. **代碼與測試**：`phantom_grid_bms.py` ＋ `test_phantom_grid_bms.py`，100% PASS。

---
**發布節點**：PHANTOM GRID Command HQ ✕ 小米海關  
