# PHANToM GRID :: H 橋馬達驅動電路、MOSFET 功率損耗與熱沉散熱防護解析
> **報告編號**：`PG-HW-MOTOR-004`  
> **專案代號**：`TGB-911745` (差速鎖定執行馬達驅動系統)  
> **編撰總工**：最高統帥 Jack Hu (物理本質總導師 ✕ Solo Architect)  
> **硬體審核**：一辦首席先鋒小克 ✕ 全軍掌舵者兼指揮官秘書長小米 (海關雙簽)

---

## ⚡ 一、 H 橋雙向旋轉與電氣煞車原理

```text
               +12V (車載動力電源)
                 │
       ┌─────────┴─────────┐
       │                   │
    [Q1: High A]        [Q3: High B]
       │                   │
       ├─────[馬達 M]─────┤  (差速鎖定致動馬達)
       │                   │
    [Q2: Low A]         [Q4: Low B]
       │                   │
       └─────────┬─────────┘
                 │
           [0.05Ω R_SENSE]
                 │
                GND (接地)
```

| 運行模式 (Mode) | Q1 (High A) | Q2 (Low A) | Q3 (High B) | Q4 (Low B) | 馬達運轉狀態 (Motor State) |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **正向驅動 (Forward Lock)** | **PWM 導通** | 關斷 | 關斷 | **常開 (ON)** | 電流由左向右流過馬達，執行器推入鎖定差速器 |
| **反向驅動 (Reverse Unlock)** | 關斷 | **常開 (ON)** | **PWM 導通** | 關斷 | 電流由右向左流過馬達，執行器縮回釋放差速器 |
| **動態煞車 (Dynamic Brake)** | 關斷 | **常開 (ON)** | 關斷 | **常開 (ON)** | 下臂兩顆同時導通，馬達反電動勢短路快速煞停 |
| **自由滑行 (Coast / Off)** | 關斷 | 關斷 | 關斷 | 關斷 | 四顆全關，高阻抗斷開 |
| **直通燒毀 (Shoot-Through)** | **導通** | **導通** | -- | -- | **【硬體致命死穴】嚴禁同側同時導通！** |

---

## 🔬 二、 MOSFET 功率損耗精確物理計算 (Thermal & Power Dissipation)

差速馬達連續工作電流 $I_{\text{RMS}} = 3.5\,\text{A}$，堵轉電流 $I_{\text{peak}} = 8.0\,\text{A}$，PWM 頻率 $f_{\text{PWM}} = 20\,\text{kHz}$：

### 1. 導通損耗 (Conduction Loss, $P_{\text{cond}}$)
MOSFET 於高溫 $100^\circ\text{C}$ 時導通電阻上升為 $R_{\text{DS(on)}} \approx 20\,\text{m}\Omega$：
$$P_{\text{cond}} = I_{\text{RMS}}^2 \times R_{\text{DS(on)}} = (3.5\,\text{A})^2 \times 0.020\,\Omega = 0.245\,\text{W}$$
在全橋中，同一時間有 2 顆 MOSFET 處於導通回路，總導通功耗為：
$$P_{\text{cond, total}} = 2 \times 0.245\,\text{W} = 0.490\,\text{W}$$

### 2. 開關損耗 (Switching Loss, $P_{\text{sw}}$)
MOSFET 開啟時間 $t_{\text{rise}} \approx 25\,\text{ns}$，關閉時間 $t_{\text{fall}} \approx 35\,\text{ns}$，母線電壓 $V_{\text{DS}} = 13.8\,\text{V}$：
$$P_{\text{sw}} = \frac{1}{2} \times V_{\text{DS}} \times I_{\text{RMS}} \times (t_{\text{rise}} + t_{\text{fall}}) \times f_{\text{PWM}}$$
$$P_{\text{sw}} = 0.5 \times 13.8\,\text{V} \times 3.5\,\text{A} \times (60 \times 10^{-9}\,\text{s}) \times (20 \times 10^3\,\text{Hz}) \approx 0.029\,\text{W}$$

### 3. 續流二極體損耗與總功耗
總功耗 $P_{\text{total}} \approx 0.490\,\text{W} + 0.058\,\text{W} \approx 0.55\,\text{W}$。在正常運轉時發熱量極低；但在馬達堵轉（$8.0\,\text{A}$）時，導通損耗劇增至 $2 \times (8.0)^2 \times 0.02 = 2.56\,\text{W}$，若不及時切斷，MOSFET 晶圓結溫將於 2 秒內突破 $175^\circ\text{C}$ 熔毀！

---

## 🛡️ 三、 三重散熱與過熱保護架構 (Three-Layer Thermal Defense)

1. **PCB 導熱過孔陣列 (Thermal Vias Array)**：
   - 每顆 MOSFET 封裝散熱片下方設置 6 個 $\phi 0.3\,\text{mm}$ 鍍銅孔，穿透至底層 $2\text{oz}$ 散熱銅皮。
   - 熱阻由原封裝 $\theta_{\text{JA}} = 62^\circ\text{C/W}$ 大幅降低至 $\theta_{\text{JA, effective}} \le 22^\circ\text{C/W}$。
2. **高導熱矽膠片與外殼熱沉 (Silicone Thermal Pad)**：
   - 選用導熱係數 $K = 3.5\,\text{W/m}\cdot\text{K}$、厚度 $1.5\,\text{mm}$ 車規導熱墊，將熱量直接傳導至金屬安裝底板。
3. **MCU 軟體溫升模型防護 (Software Thermal Limiting)**：
   - 韌體內部維護虛擬積分發熱模型，當馬達連續運轉超過 15 秒或堵轉超過 150ms，自動強制進入「冷卻保護週期（Cooling Down Period）」，鎖定馬達輸出 5 秒，確保硬體終生安全！
