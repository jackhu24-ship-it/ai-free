# TASK-008: PHANTOM GRID :: TWIN SIMULATOR (車載 CAN-FD 數位孿生與端子金相純向量合成儀)

**任務編號**：`TASK-PG-2026-008`  
**分派對象**：特戰工兵 Bob (C:\ibm-bob\01_WORKSPACE)  
**最高指揮官指導**：「打造出來多是 PHANTOM GRID」與「全部做完」——全世界第一套專屬車載軟硬一體神經網絡、CAN-FD 確定性時序與金相壓接幾何的純本地向量合成儀！

---

## 1. 任務背景與目標
車載線束壓接標準（USCAR-21 / VW 60330）與 CAN-FD 確定性時序計算，傳統上高度依賴昂貴且笨重的第三方軟體。
工兵 Bob 必須利用 50 Bobcoins 雲端 GPU 算力，將車載軟硬一體物理模型逆向封裝為一套完全零外部依賴、純本地運行的單一獨立 Python CLI 工具：
**`phantom_grid_twin.py`**（支援別名 `pg-twin`）及配套單元測試 `test_phantom_grid_twin.py`。

---

## 2. 核心架構與功能規格

### 2.1 終端 ASCII 戰袍與品牌烙印 (Visual Branding)
執行時輸出標準 PHANTOM GRID 戰袍：
```text
================================================================================
██████╗ ██╗  ██╗ █████╗ ███╗   ██╗████████╗ ██████╗ ███╗   ███╗     ██████╗ ██████╗ ██╗██████╗ 
██╔══██╗██║  ██║██╔══██╗████╗  ██║╚══██╔══╝██╔═══██╗████╗ ████║    ██╔════╝ ██╔══██╗██║██╔══██╗
██████╔╝███████║███████║██╔██╗ ██║   ██║   ██║   ██║██╔████╔██║    ██║  ███╗██████╔╝██║██║  ██║
██╔═══╝ ██╔══██║██╔══██║██║╚██╗██║   ██║   ██║   ██║██║╚██╔╝██║    ██║   ██║██╔══██╗██║██║  ██║
██║     ██║  ██║██║  ██║██║ ╚████║   ██║   ╚██████╔╝██║ ╚═╝ ██║    ╚██████╔╝██║  ██║██║██████╔╝
╚═╝     ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝   ╚═╝    ╚═════╝ ╚═╝     ╚═╝     ╚═════╝ ╚═╝  ╚═╝╚═╝╚═════╝ 
================================================================================
              PHANTOM GRID™ :: TWIN SIMULATOR v1.0.0
          Commanded by Jack Hu ✕ Offline Zero-Dependency Architecture
================================================================================
```

### 2.2 三大物理與車載幾何合成引擎 (Core Engines)

1. **USCAR-21 Rev 4 / VW 60330 端子壓接金相微截面純向量合成引擎**：
   - 輸入端子厚度 $t$、導線標稱截面積 $A_{\text{wire}}$。
   - 自動幾何求解：
     - 端子壓接高度：$C_h$
     - 端子壓接寬度：$C_w$
     - 端子毛邊極限：$B_h \le 0.50 \times t$
     - 壓接壓縮比率：$C_r = (A_{\text{crimp}} / A_{\text{wire}}) \times 100\%$（標稱 75.0% ~ 85.0%，鎖定於 78.9% ~ 82.4% 黃金合格區間）。
   - 純本地代碼輸出 800x520 工業高精度純向量 SVG（`terminal_metallography.svg`），呈現端子雙翼閉合（Wing Tip Gap $W_g \ge 0.1 \times t$）、24+ 銅線完全塑性變形蜂窩密實多邊形核（100% Solidified Core，零微孔 Zero Micro-Voids）與工程尺寸標註線。

2. **CAN-FD 位元時序自動計算與暫存器矩陣引擎**：
   - 支援 Microchip PIC18F25K80 及 SJA1000 鮑率暫存器精確數學模型。
   - 輸入晶振頻率（如 16MHz/40MHz）、目標鮑率（500kbps / 2Mbps / 5Mbps）與標稱採樣點（75% / 80%）。
   - 自動計算 Prop_Seg, Phase_Seg1, Phase_Seg2, SJW 與 BRGCON1/2/3 暫存器二進位/十六進位配置值。

3. **ISO 26262 ASIL-D 故障注入數位孿生步進波形引擎**：
   - 仿真 CAN-FD 差分信號（CAN_H / CAN_L）在遭遇突波與 CRC 損毀時，硬體看門狗在 1.8ms 內（遠低於 ISO 5.0ms 門檻）快速切入 Safe State 之即時雙軌步進向量波形（`fault_injection_waveform.svg`）。

### 2.3 CLI 子指令規範 (Command Suite)
- **`metallography`**：`pg-twin metallography [--term-thick 0.3] [--wire-area 0.75] [--out terminal_metallography.svg]`
- **`timing`**：`pg-twin timing [--f-osc 16] [--baud 500] [--sample-point 75]`
- **`waveform`**：`pg-twin waveform [--fault-ms 1.8] [--out fault_waveform.svg]`
- **`all`**：一鍵生成全套車載物理純向量圖表與時序表。
- **`info`**：顯示數位孿生引擎規格與統帥大印。

---

## 3. 代碼與安全規範
- 零外部依賴，純標準庫數學幾何運算與 SVG 生成。
- UTF-8 編碼防護，單元測試 `test_phantom_grid_twin.py` 100% 通過。

---
**發布節點**：PHANTOM GRID Command HQ ✕ 小米海關  
