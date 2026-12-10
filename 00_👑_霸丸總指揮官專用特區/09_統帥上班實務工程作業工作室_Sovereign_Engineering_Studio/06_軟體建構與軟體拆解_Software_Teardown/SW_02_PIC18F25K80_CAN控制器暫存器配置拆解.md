# PHANToM GRID :: PIC18F25K80 ECAN 增強型控制器暫存器配置拆解
> **文檔編號**：`PG-SW-ECAN-002`  
> **晶片型號**：Microchip PIC18F25K80  
> **通訊標準**：CAN 2.0B 主動模式 / 500 kbps / 標準 11-bit ID  
> **總架構師**：最高統帥 Jack Hu (物理本質總導師 ✕ Solo Architect)  
> **海關審核**：全軍掌舵者兼指揮官秘書長小米 (海關雙簽)

---

## ⚙️ 一、 ECAN 工作模式切換與暫存器時序

PIC18F25K80 的 ECAN 模組具備 3 種架構模式（模式 0: 傳統相容模式、模式 1: 增強型 FIFO 模式、模式 2: 增強型郵箱模式）。本專案配置為**模式 0 (Mode 0 - Standard Legacy Enhanced)**：

```assembly
; ==============================================================================
; ECAN 模式切換常式 (切換至配置模式 Configuration Mode)
; ==============================================================================
    MOVLW   b'10000000'         ; REQOP<2:0> = 100 (請求進入 Configuration Mode)
    MOVWF   CANCON
WAIT_CAN_CFG:
    MOVF    CANSTAT, W
    ANDLW   b'11100000'         ; 檢查 OPMODE<2:0>
    XORLW   b'10000000'
    BNZ     WAIT_CAN_CFG        ; 等待硬體確認進入配置模式
```

---

## ⏱️ 二、 500 kbps 波特率暫存器精確計算與配置

系統在 $64\,\text{MHz}$ 核心時脈下，Fosc $= 64\,\text{MHz}$，CAN 時脈基礎週期 $T_{\text{CY}} = 1/64\mu\text{s}$：

### 1. 位元時間 (Nominal Bit Time, NBT) 分解
設定 1 個 CAN 位元由 $16\,\text{Tq}$ 組成：
- **波特率**：$500\,\text{kbps} \rightarrow T_{\text{bit}} = \frac{1}{500,000} = 2.0\,\mu\text{s}$。
- **時間配額 (Time Quantum, $T_q$)**：$T_q = \frac{2.0\,\mu\text{s}}{16} = 125\,\text{ns}$。
- **波特率預分頻器 (Baud Rate Prescaler, BRP)**：
  $$T_q = 2 \times (\text{BRP} + 1) \times \frac{1}{F_{\text{osc}}} \implies 125\,\text{ns} = 2 \times (\text{BRP} + 1) \times 15.625\,\text{ns}$$
  $$(\text{BRP} + 1) = \frac{125}{31.25} = 4 \implies \mathbf{BRP = 3}$$

### 2. 位元定時段暫存器 (BRGCON1, BRGCON2, BRGCON3)
- **同步段 (Sync_Seg)**：$1\,\text{Tq}$ (硬體固定)。
- **傳播時間段 (Prop_Seg)**：$3\,\text{Tq}$ $\rightarrow$ `PRSEG<2:0> = 010` (值為 2)。
- **相位緩衝段 1 (Phase_Seg1)**：$8\,\text{Tq}$ $\rightarrow$ `SEG1PH<2:0> = 111` (值為 7)。
- **相位緩衝段 2 (Phase_Seg2)**：$4\,\text{Tq}$ $\rightarrow$ `SEG2PH<2:0> = 011` (值為 3)。
- **採樣點 (Sample Point)**：
  $$\text{Sample Point} = \frac{1 + 3 + 8}{16} = \frac{12}{16} = \mathbf{75.0\%} \quad (\text{完美符合車規 } 75\% \sim 80\%)$$
- **同步跳轉寬度 (SJW)**：$1\,\text{Tq}$ $\rightarrow$ `SJW<1:0> = 00`。

```assembly
; ==============================================================================
; 寫入波特率暫存器
; ==============================================================================
    MOVLW   b'00000011'         ; SJW = 1Tq, BRP = 3
    MOVWF   BRGCON1
    MOVLW   b'10111010'         ; SAM=1 (採樣3次), SEG2PHTS=1, Phase1=8Tq, Prop=3Tq
    MOVWF   BRGCON2
    MOVLW   b'00000011'         ; Phase2 = 4Tq, 喚醒濾波關閉
    MOVWF   BRGCON3
```

---

## 🎯 三、 接收濾波器 (Filter) 與屏蔽碼 (Mask) 鎖定

為防止總線上其他無關車載報文干擾 MCU 中斷，硬體配置 `RXM0` 屏蔽碼及 `RXF0`/`RXF1` 濾波器：

- **目標接收 ID**：
  - `0x180` (二進制: `001 1000 0000b`)：主機控制指令。
  - `0x200` (二進制: `010 0000 0000b`)：周立功診斷測試指令。
- **屏蔽碼 RXM0 設置**：
  - 僅比對特定關鍵位元，濾除其他 ID，確保零 CPU 開銷！

```assembly
; ==============================================================================
; 設置 RXF0 濾波器為 0x180 (標準 11-bit)
; ==============================================================================
    MOVLW   0x30                ; RXF0SIDH: ID<10:3> = 00110000b = 0x30
    MOVWF   RXF0SIDH
    MOVLW   0x00                ; RXF0SIDL: ID<2:0> = 000b, EXIDEN = 0
    MOVWF   RXF0SIDL

; 切換回正常模式 (Normal Mode)
    CLRF    CANCON              ; REQOP = 000 (Normal Mode)
WAIT_CAN_NORM:
    MOVF    CANSTAT, W
    ANDLW   b'11100000'
    BNZ     WAIT_CAN_NORM       ; 等待進入正常通訊模式
```
