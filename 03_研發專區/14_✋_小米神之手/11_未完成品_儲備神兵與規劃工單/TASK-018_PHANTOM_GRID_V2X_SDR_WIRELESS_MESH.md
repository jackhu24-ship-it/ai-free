# TASK-018: PHANTOM GRID :: V2X & SDR WIRELESS MESH (車聯網無線訊號與物理層通訊儀)

**任務編號**：`TASK-PG-2026-018`（第 14 把）  
**分派對象**：特戰工兵 Bob (C:\ibm-bob\01_WORKSPACE)  
**最高指揮官指導**：「打造出來多是 PHANTOM GRID」——車聯網 C-V2X (PC5) / DSRC 物理層封包純向量微秒解析，純 Python 零依賴射頻訊號求解！

---

## 1. 核心規格
1. **C-V2X / DSRC 物理層微秒解析器**：純 Python 數學解析 5.9GHz 專用頻段 BSM (Basic Safety Message) 封包。
2. **都卜勒頻移與路徑損耗求解儀**：純本地計算高速移動車輛之都卜勒頻偏（Doppler Shift）與自由空間損耗。
3. **純向量無線頻譜星狀網拓撲圖直出**：`v2x_spectrum_constellation.svg`，直出 IQ 調變星座圖與車間通訊網狀拓撲。
4. **CLI 指令**：`pg-radio parse`, `pg-radio doppler`, `pg-radio constellation`, `pg-radio info`。
5. **代碼與測試**：`phantom_grid_radio.py` ＋ `test_phantom_grid_radio.py`，100% PASS。

---
**發布節點**：PHANTOM GRID Command HQ ✕ 小米海關  
