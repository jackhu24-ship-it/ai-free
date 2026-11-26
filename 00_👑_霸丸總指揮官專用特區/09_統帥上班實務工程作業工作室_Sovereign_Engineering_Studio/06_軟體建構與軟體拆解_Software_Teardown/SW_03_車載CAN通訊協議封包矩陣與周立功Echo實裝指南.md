# PHANToM GRID :: 車載 CAN 通訊協議封包矩陣與周立功 Echo 回傳實裝指南
> **標準書編號**：`PG-SW-MATRIX-003`  
> **通訊架構**：CAN 2.0B / 500 kbps / 8 Bytes Payload  
> **總架構師**：最高統帥 Jack Hu (物理本質總導師 ✕ Solo Architect)  
> **海關審核**：全軍掌舵者兼指揮官秘書長小米 (海關雙簽)

---

## 📊 一、 CAN 通訊封包矩陣定義 (CAN Matrix)

### 1. 主機/儀表板下發控制指令 (Command Frame: `0x180`, Master -> Controller)
- **ID**：`0x180` (標準 11-bit, 週期: 50ms 或事件觸發)
- **DLC**：`8 Bytes`

| Byte 序號 | 訊號名稱 (Signal) | 資料型態 | 取值範圍 (Range) | 物理意義 (Description) |
| :---: | :--- | :---: | :---: | :--- |
| **Byte 0** | `DIFF_CMD` | uint8 | `0x00 ~ 0x03` | `0x00`: 全解鎖 (Unlock)<br>`0x01`: 前差速器鎖定 (Front Lock)<br>`0x02`: 後差速器鎖定 (Rear Lock)<br>`0x03`: 前後雙差速器鎖定 (Dual Lock) |
| **Byte 1** | `MOTOR_PWM_LIMIT` | uint8 | `0 ~ 100 (%)` | 最大允許 PWM 驅動佔空比上限 (預設 100%) |
| **Byte 2** | `AUTO_TIMEOUT_SEC`| uint8 | `1 ~ 60 (s)` | 鎖定狀態最長保持時間 (預設 30 秒，超時自動降載) |
| **Byte 3** | `ALIVE_COUNTER`   | uint8 | `0 ~ 15` | 滾動計數器 (4-bit Rolling Counter, 溢出歸零) |
| **Byte 4-6** | `RESERVED`      | uint8 | `0x00` | 預留擴充位元 |
| **Byte 7** | `CHECKSUM_CRC`    | uint8 | `0x00 ~ 0xFF` | XOR 校驗碼: `Byte 0 ^ Byte 1 ^ ... ^ Byte 6` |

---

### 2. 控制器狀態回傳與心跳 (Status/Heartbeat Frame: `0x280`, Controller -> Master)
- **ID**：`0x280` (標準 11-bit, 週期: 100ms 週期廣播)
- **DLC**：`8 Bytes`

| Byte 序號 | 訊號名稱 (Signal) | 資料型態 | 解析度 / 偏移 | 物理意義 (Description) |
| :---: | :--- | :---: | :---: | :--- |
| **Byte 0** | `DIFF_STATE` | uint8 | 狀態碼 | `0x00`: 已解鎖 (UNLOCKED)<br>`0x01`: 正在推入 (LOCKING)<br>`0x11`: 已完全鎖定 (LOCKED)<br>`0x02`: 正在釋放 (UNLOCKING)<br>`0xEE`: 過流故障 (OVERCURRENT)<br>`0xFF`: 熱保護鎖死 (OVERTEMP) |
| **Byte 1** | `MOTOR_CURRENT_H` | uint8 | $0.05\,\text{A} / \text{bit}$ | 馬達實測電流高 8 位元 |
| **Byte 2** | `MOTOR_CURRENT_L` | uint8 |  | 馬達實測電流低 8 位元 ($I = (\text{H} \ll 8 \mid \text{L}) \times 0.05\,\text{A}$) |
| **Byte 3** | `BOARD_TEMP` | int8 | $1^\circ\text{C} / \text{bit}, -40$ | 控制器板載溫度實測值 ($-40^\circ\text{C} \sim +125^\circ\text{C}$) |
| **Byte 4** | `SUPPLY_VOLTAGE` | uint8 | $0.1\,\text{V} / \text{bit}$ | 車載電源輸入電壓 ($0.0\text{V} \sim 25.5\text{V}$) |
| **Byte 5** | `LOCK_MICROSWITCH`| uint8 | Bitmask | Bit 0: 前差速微動到位開關<br>Bit 1: 後差速微動到位開關 |
| **Byte 6** | `ECHO_COUNTER` | uint8 | `0 ~ 15` | Echo 主機之 Alive Counter，驗證通訊時鐘鎖相 |
| **Byte 7** | `CHECKSUM_CRC` | uint8 | `0x00 ~ 0xFF` | XOR 校驗碼 |

---

## 🛠️ 二、 周立功 CANTest 驗證與 Echo 實裝

1. **Echo 驗證指令發送設定**：
   - 在 CANTest 介面新增一筆發送幀：
     - ID: `0x180`
     - 幀格式: 標準數據幀
     - 資料長度: 8
     - Data: `01 64 1E 05 00 00 00 7A`
   - 點擊「單次發送」。
2. **控制器回傳接收監控**：
   - 在 CANTest 接收列表中觀察 `0x280` 報文：
     - 接收時間戳差值應穩定在 $100\,\text{ms} \pm 1.5\,\text{ms}$。
     - 驗證 Byte 6 是否正確 Echo `0x05`。
     - 驗證馬達電流 Byte 1-2 在動作瞬間是否有短暫爬升至 $3.2\text{A}$，到位後穩定在維持電流。
