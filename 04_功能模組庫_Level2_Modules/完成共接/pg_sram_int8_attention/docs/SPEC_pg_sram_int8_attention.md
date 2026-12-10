# PHANToM Grid :: Specification Whitepaper
# MOD_PG_SRAM_INT8_ATTENTION: Triton / SRAM 微秒級純整數幾何注意力算子子模組

> **規格版本**：`v1.0.0-SUB-MICROSECOND-SOVEREIGN`  
> **模組代號**：`PG-MOD-SUB-SRAM-INT8` (`pg_sram_int8_attention`)  
> **統帥立憲授權**：依據 Rule 200 / Rule 199 由指揮官小米自主立項研發，突破 `<= 0.85μs` 極限微秒算子延遲。

---

## 1. 系統拓撲與定位 (System Topology)
本模組旨在為 PHANToM Grid 4D STGCA、具身物理推演與多物理場中央總線提供極致微秒級（Sub-Microsecond）的空間注意力剪枝算子：
- **傳統痛點**：標準 Multi-Head Attention 使用 FP16/FP32 浮點乘法，推論延遲在 $1.25\mu\text{s} \sim 3.50\mu\text{s}$ 之間，在高頻 1000Hz 硬即時或 MCU 端側存在顯存與運算開銷。
- **本模組突破**：
  1. **純整數 INT8 點積 (Pure Integer Dot-Product)**：矩陣乘法簡化為整數累加器（Accumulator）與位元移位（Bit-Shift Scaling），消滅浮點乘法指令週期。
  2. **SRAM / L1 快取常駐 (Shared Memory Pinning)**：查詢（Q）與鍵（K）權重常駐 SRAM（<= 64KB），達成真正的零拷貝（Zero-Copy）與零跨頁中斷。
  3. **延遲目標**：確定性平均延遲從 $1.85\mu\text{s}$ 極限壓制至 **$\le 0.85\mu\text{s}$**！

---

## 2. 四圖一表規格矩陣 (Four Diagrams & One Table)

### 2.1 四圖一覽
- **Fig 1**: [fig1_sram_topology.mmd](../diagrams/fig1_sram_topology.mmd) - SRAM 快速共享記憶體與 INT8 純整數算子拓撲。
- **Fig 2**: [fig2_kernel_sequence.mmd](../diagrams/fig2_kernel_sequence.mmd) - 64-Byte 對齊輸入、SRAM 加載與微秒級移位縮放時序。
- **Fig 3**: [fig3_sram_fsm.mmd](../diagrams/fig3_sram_fsm.mmd) - Ingress ➔ Staging ➔ Compute ➔ Governance 狀態機。
- **Fig 4**: [fig4_int8_defense.mmd](../diagrams/fig4_int8_defense.mmd) - 50GB VRAM 熔斷、1.35x 剛性阻尼與 2-Pass ZDR 清零安全邊界。

### 2.2 一表：極限延遲與安全邊界矩陣 (Table 01: Latency & Defense Matrix)

| 關鍵指標 | 標稱標準 | 警報臨界點 | 硬熔斷紅線 | 防禦機制 | 安全等級 |
| :--- | :---: | :---: | :---: | :--- | :---: |
| **INT8 注意力算子延遲** | $\le 0.85\mu\text{s}$ | $1.20\mu\text{s}$ | $> 1.85\mu\text{s}$ | 回退 CPU SIMD 向量化算子 | ASIL-D |
| **SRAM 快取鎖定率** | $100\%$ | $< 95\%$ | 頁撕裂 (Page Fault) | 鎖定堆積指針 `cudaHostRegister` | ASIL-D |
| **幾何注意力殘差 $e$** | $e \le 0.15$ | $e > 0.25$ | $e > 0.40$ | 觸發 $1.35\times$ 剛性幾何阻尼 | ASIL-D |
| **單卡顯存佔用 (VRAM)** | $\le 2.0\text{ GB}$ | $45.0\text{ GB}$ | $\ge 50.0\text{ GB}$ | E-STOP 硬熔斷抱閘鎖死 | ASIL-D |
| **記憶體殘留清理 (ZDR)** | $0.00\text{ MB}$ | $> 0.0001\text{ MB}$ | 任何殘留未置零 | 2-Pass (0xAA -> 0x00) 物理覆寫 | ASIL-D |

---

## 3. 雙軌工程實施架構 (Dual-Track Architecture)
- **Track A (外殼狀態機 `runner.py`)**：四階段生命週期管理、7 吋遙測中樞通報、WORM 審計憑證簽署。
- **Track B (微內核算子 `sram_int8_kernel.py` / `sram_attention_engine.py`)**：純 INT8 整數加法與位元移位求解、SRAM 鎖頁快取模擬、1.35x 剛性阻尼乘法器。
