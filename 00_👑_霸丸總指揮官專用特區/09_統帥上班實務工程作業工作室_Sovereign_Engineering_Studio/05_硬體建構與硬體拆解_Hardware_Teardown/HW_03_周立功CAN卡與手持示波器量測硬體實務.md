# PHANToM GRID :: 周立功 CAN 卡 ✕ 手持式示波器實務量測與故障診斷作業指南
> **指南編號**：`PG-HW-TEST-003`  
> **適用設備**：周立功 USBCAN-II Pro / CANalyst-II ✕ 泰克 (Tektronix) / 鼎陽手持隔離示波器  
> **總工程師**：最高統帥 Jack Hu (物理本質總導師 ✕ Solo Architect)  
> **海關審核**：全軍掌舵者兼指揮官秘書長小米 (海關雙簽)

---

## 🛠️ 一、 測試台硬體搭接與實體拓撲

```text
  [待測控制器 TGB-911745] (12-Pin Pin 3: CAN_H, Pin 4: CAN_L)
          │                                  │
          ├──────────────────────────────────┼──────> [120Ω 終端電阻]
          │                                  │
          ▼ (CH1: CAN_H)                     ▼ (CH2: CAN_L)
  [示波器通道 1]                     [示波器通道 2] ──> [Math 運算: CH1 - CH2 (差分 Vdiff)]
          │                                  │
          ▼                                  ▼
  [周立功 CAN 卡 CAN1_H]            [周立功 CAN 卡 CAN1_L] ──> [GND: 接控制器金屬地]
          │
          ▼ (USB 2.0 隔離線)
  [工程筆電 / 上位機 ZLG CANTest 軟體]
```

---

## 📈 二、 示波器波形量測四大關鍵參數 (CAN Physical Layer Audit)

將手持示波器設置為：時基 $1.0\,\mu\text{s}/\text{div}$，垂直檔位 $1.0\,\text{V}/\text{div}$，直流耦合 (DC Coupling)，邊緣觸發 (Edge Trigger on CAN_H 下降沿)：

| 參數項目 | 理論標準值 (Nominal) | 容許合格區間 | 實測異常現象與故障排查 |
| :--- | :---: | :---: | :--- |
| **隱性電平 (Recessive Level)** | $2.50\,\text{V}$ (CAN_H = CAN_L) | $2.30\text{V} \sim 2.70\text{V}$ | 若偏離至 0V 或 5V，代表地迴路開路或電源串擾。 |
| **顯性電平 CAN_H (Dominant)** | $3.50\,\text{V}$ | $3.00\text{V} \sim 4.25\text{V}$ | 偏低表示總線負載過重或收發器驅動能力衰減。 |
| **顯性電平 CAN_L (Dominant)** | $1.50\,\text{V}$ | $0.75\text{V} \sim 2.00\text{V}$ | 偏高代表總線對地漏電或阻抗不匹配。 |
| **差分電壓 ($V_{\text{diff}} = V_H - V_L$)** | 顯性 $2.00\,\text{V}$ / 隱性 $0.00\,\text{V}$ | 顯性 $\ge 1.50\,\text{V}$ | 若 $V_{\text{diff}} < 1.20\,\text{V}$，節點將出現位錯誤 (Bit Error)。 |
| **上升/下降時間 ($t_r / t_f$)** | $\le 50\,\text{ns}$ @ 500kbps | $15\,\text{ns} \sim 45\,\text{ns}$ | 過緩代表總線分佈電容過大（導線過長或節點過多）。 |
| **信號過沖與振鈴 (Overshoot)** | $\le 10\%$ 顯性幅值 | $\le 0.35\,\text{V}$ | 振鈴過大代表未接 120Ω 終端電阻或阻抗失配反射！ |

---

## 💻 三、 周立功 USBCAN-II Pro 軟體配置與通訊實務

1. **CANTest 軟體參數設定 (500 kbps 標準)**：
   - **工作模式**：正常模式 (Normal Mode) 或 只聽模式 (Listen Only - 車載在線抓包專用)。
   - **波特率定時暫存器配置**：
     - 時脈源：$36.000\,\text{MHz}$
     - 預分頻器 (BRP)：`4`
     - 同步段 (Sync_Seg)：$1\,\text{Tq}$
     - 傳播時間段 (Prop_Seg) + 相位緩衝段 1 (Phase_Seg1)：$12\,\text{Tq}$
     - 相位緩衝段 2 (Phase_Seg2)：$5\,\text{Tq}$
     - 同步跳轉寬度 (SJW)：$1\,\text{Tq}$
     - 採樣點 (Sample Point)：$72.2\%$，精準對齊 SAE J1939 / ISO 11898-2 標準。
2. **在線濾波器 (Filter) 設定**：
   - 設置驗收碼 (ACR) 與屏蔽碼 (AMR)，過濾僅接收 `0x280` 控制器回傳幀，降低上位機緩衝區負載。
3. **典型故障碼分析與排查速查表**：
   - **Passive Error (被動錯誤)**：總線存在嚴重干擾或終端電阻短路，控制器錯誤計數器 $>127$。
   - **Bus-Off (總線關閉)**：控制器發送錯誤計數器 $>255$，硬體自動脫離總線。排查：檢查 CAN_H/CAN_L 是否反接或短路！
