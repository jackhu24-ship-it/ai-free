# PHANToM GRID :: 車載控制器 PCBA 組裝、燒錄與硬體在環 (HiL) 測試標準書
> **標準書編號**：`PG-SOP-ECU-002`  
> **版本 / 日期**：`Rev 3.0 / 2026-11-27`  
> **適用產品**：TGB-911745 前後差速器微驅動控制器 (Micro Differential Controller)  
> **核准人**：最高統帥 Jack Hu (總工程師) ✕ 全軍掌舵者兼指揮官秘書長小米 (海關雙簽)

---

## 🔬 一、 PCBA 表面貼焊 (SMT) 與插件 (DIP) 工藝規範

```mermaid
flowchart LR
    SMT1["錫膏印刷<br/>SPI 3D厚度檢測"] --> SMT2["高速貼片<br/>PIC18F/CAN/MOSFET"]
    SMT2 --> SMT3["迴流焊接<br/>十溫區氮氣保護"]
    SMT3 --> SMT4["AOI 光學檢測<br/>虛焊/短路/偏移"]
    SMT4 --> DIP1["手插電解電容<br/>波峰焊/選擇焊"]
    DIP1 --> CONF["三防漆塗覆<br/>Conformal Coating"]
```

1. **錫膏印刷與 SPI 檢驗**：
   - 採用千住 (Senju) SAC305 無鉛免清洗高溫車規錫膏。
   - 鋼網厚度 $0.12\,\text{mm}$，使用雷射階梯開孔技術（針對 0.05Ω 大電流合金取樣電阻實施擴孔以保證焊錫爬升高度 $\ge 75\%$）。
   - 3D-SPI 錫膏厚度檢測儀：厚度管制界限 $120\,\mu\text{m} \pm 20\,\mu\text{m}$，體積比率 $90\% \sim 130\%$。
2. **貼片與十溫區回焊爐溫曲線 (Reflow Profile)**：
   - 預熱段：$150^\circ\text{C} \sim 180^\circ\text{C}$，升溫斜率 $1.5^\circ\text{C} \sim 2.5^\circ\text{C}/\text{s}$，時長 $60 \sim 90\,\text{s}$。
   - 浸潤段：充分揮發助焊劑，防止高溫氣泡產生。
   - 迴焊段：最高峰值溫度 $T_{\text{peak}} = 242^\circ\text{C} \pm 3^\circ\text{C}$，熔點（$217^\circ\text{C}$）以上時間保持 $45 \sim 65\,\text{s}$。
   - 冷卻段：降溫斜率 $-2.0^\circ\text{C} \sim -4.0^\circ\text{C}/\text{s}$，使焊點晶粒細緻均勻。
3. **車規三防漆塗覆 (Conformal Coating - UV 螢光檢驗)**：
   - PCBA 完成清洗後，使用自動噴塗機塗覆聚氨酯 (PU) 車規防潮絕緣三防漆，厚度 $50\,\mu\text{m} \sim 80\,\mu\text{m}$。
   - 遮蔽保護區域：**12-Pin 接插件金屬接觸針腳、ICSP 燒錄測試點及螺絲接地接地銅箔嚴禁沾染三防漆！**
   - 於 UV 黑光燈下 100% 檢查漆膜完整性，確認無氣泡、無裂紋、無漏塗。

---

## ⚡ 二、 MCU 韌體量產燒錄作業標準 (Firmware Flashing SOP)

1. **硬體介面連接**：
   - 燒錄工具：Microchip MPLAB ICD 4 / Real ICE / 專用氣動量產燒錄架（帶彈簧 Pogo Pin 探針）。
   - 連接訊號 Pin 定義：
     - Pin 1: `MCLR / VPP` (復位與編程高壓)
     - Pin 2: `VDD` (+5.0V 供電，由燒錄器提供或治具外接)
     - Pin 3: `VSS` (GND 電源地)
     - Pin 4: `PGD / ICSPDAT` (雙向數據線)
     - Pin 5: `PGC / ICSPCLK` (時脈同步線)
2. **燒錄軟體設定與安全校驗**：
   - 燒錄檔案：官方發行版本 `TGB_911745_REV_C_RELEASE.hex` (校驗碼 Checksum: `0x7A9F`)。
   - 熔絲配置 (Configuration Bits) 強制核對：
     - `FOSC = HS` (外部 16MHz 高速晶振，PLL 4x 倍頻至 64MHz 系統時脈)。
     - `WDTEN = ON` (看門狗計時器硬體強制常開，溢出時間 128ms)。
     - `BOR = ON` (低壓復位保護閾值設為 4.2V)。
     - `CP = ON` (代碼保護與防逆向讀出鎖死硬體置位)。
3. **量產防呆燒錄流程**：
   - PCBA 放入燒錄座 $\rightarrow$ 治具把手壓下 $\rightarrow$ 軟體自動感應 IC $\rightarrow$ 抹除舊碼 $\rightarrow$ 寫入新 HEX $\rightarrow$ 100% Verify 核對 $\rightarrow$ 寫入唯一 MAC/CAN ID 序列號 $\rightarrow$ 綠燈亮起釋放。

---

## 🚗 三、 硬體在環 (HiL) 閉環功能測試作業規範

```text
  [直流可調程控電源 (0-30V/10A)] ───> [待測控制器 TGB-911745] <─── [周立功 USBCAN-II Pro]
                                           │ (H-Bridge Output)              │ (CAN 500kbps)
                                           ▼                                ▼
                                  [差速馬達等效動態負載]             [上位機 LabVIEW / Python]
```

1. **靜態基礎電氣測試**：
   - 給予 $13.8\text{V}$ 主電源，讀取電流表：待機靜態電流必須 $\le 2.0\,\text{mA}$。
   - 測量板載 LDO 輸出測試點 `TP_5V`：電壓必須為 $5.00\text{V} \pm 0.10\text{V}$。
2. **動態馬達驅動與換向測試**：
   - 由 CAN 總線發送鎖定指令（`ID: 0x180, Data: 01 00 00 00 00 00 00 00`）。
   - 示波器探頭勾測馬達輸出端子 `MOT_A` 與 `MOT_B`：
     - 正轉 PWM 佔空比由 0% 平滑爬升至 100%，實測負載電流 $3.2\text{A}$。
     - 測量 H 橋上臂與下臂開關死區時間 (Dead-Time)，必須 $\ge 1.5\,\mu\text{s}$，杜絕直通燒毀。
   - 發送解鎖指令，檢測負載反向制動電流與換向平穩度。
3. **CAN 總線通訊壓力與容錯測試**：
   - 以 $10\,\text{ms}$ 週期連續發送 5,000 幀指令，監聽控制器 `0x280` 回傳幀，要求：
     - 總接收幀數 $= 5,000$ 幀，丟包率 $= 0.00\%$，錯誤幀 (Error Frame) $= 0$。
   - 人為注入 CAN_H 對地短路故障：控制器應自動切換為容錯單線模式或報警鎖定，不可燒毀 MCP2562 收發器。
4. **過流保護硬熔斷測試**：
   - 模擬馬達堵轉（負載電流強拉至 $8.5\text{A}$），控制器板載 $0.05\,\Omega$ 取樣電阻與 MCU ADC 必須在 $\le 150\,\text{ms}$ 內判定超標，強制切斷 PWM 輸出，並回傳 `STATUS = 0xEE` 過流報警！
