# PHANToM GRID :: MPLAB X 組合語言/C 韌體架構全剖析手冊
> **手冊編號**：`PG-SW-ARCH-001`  
> **目標晶片**：Microchip PIC18F25K80 (Enhanced Flash MCU with ECAN)  
> **編譯環境**：MPLAB X IDE v6.20 / XC8 v2.46 / MPASM v5.87  
> **編撰總架構**：最高統帥 Jack Hu (物理本質總導師 ✕ Solo Architect)  
> **韌體審核**：一辦首席先鋒小克 ✕ 全軍掌舵者兼指揮官秘書長小米 (海關雙簽)

---

## 🏗️ 一、 韌體工程目錄與原始碼模組架構

```text
  TGB_911745_Firmware/
  ├── Header Files/
  │   ├── ConfigBits.inc      ; 晶片熔絲位元硬體配置 (FOSC, WDT, BOR, CP)
  │   ├── HardwareDef.inc     ; 腳位定義、I/O 暫存器別名、時脈常數
  │   ├── ECAN_Registers.inc  ; ECAN 控制與狀態暫存器位元遮罩
  │   └── ProtocolMatrix.h    ; CAN 報文 ID 定義與命令字結構體
  ├── Source Files/
  │   ├── Main.asm            ; 主程式入口、冷啟動初始化、主輪詢狀態機 (10ms)
  │   ├── Interrupt.inc       ; 高優先權中斷服務常式 (ISR: CAN_RX, Timer0, ADC)
  │   ├── MotorDrive.inc      ; H 橋 PWM 生成、死區保護、動態換向與煞車控制
  │   ├── ADC_Current.inc     ; 0.05Ω 取樣電阻採樣、均值濾波與 8A 堵轉超流判斷
  │   └── CAN_Handler.inc     ; CAN 報文解析 (0x180/0x200) 與狀態回傳 (0x280)
  └── Linker Script/
      └── 18f25k80_g.lkr      ; 記憶體分散載入腳本 (Flash & RAM 分區保護)
```

---

## ⚡ 二、 系統啟動、時鐘與熔絲硬體配置 (`ConfigBits.inc`)

```assembly
; ==============================================================================
; PHANToM GRID :: PIC18F25K80 HARDWARE CONFIGURATION BITS
; ==============================================================================
    CONFIG  FOSC = HS2          ; 高速外部晶振 (16MHz), 啟用 4x PLL (系統時脈 = 64MHz)
    CONFIG  PLLCFG = ON         ; 4x PLL 鎖相環致能
    CONFIG  FCMEN = ON          ; 故障安全時脈監視器 (Fail-Safe Clock Monitor) 致能
    CONFIG  IESO = OFF          ; 內部/外部振盪器切換關閉
    CONFIG  PWRTEN = ON         ; 上電延時計時器致能 (Power-up Timer 64ms)
    CONFIG  BOREN = ON          ; 硬體欠壓復位 (Brown-out Reset) 設為常開
    CONFIG  BORV = 3            ; BOR 閾值設定為 4.2V (車規電壓跌落硬防禦)
    CONFIG  WDTEN = ON          ; 硬體獨立看門狗致能 (Watchdog Timer Enabled)
    CONFIG  WDTPS = 128         ; 看門狗預分頻器 1:128 (逾時週期 ≈ 131ms)
    CONFIG  CANMX = PORTB       ; ECAN 專用引腳映射於 PORTB (RB2=CANTX, RB3=CANRX)
    CONFIG  CP0 = ON            ; 程式碼保護 Block 0 啟用 (防非法逆向讀出)
    CONFIG  CPB = ON            ; Boot Block 程式碼保護啟用
```

---

## 🔄 三、 主狀態機與硬即時中斷排程 (`Main.asm` & `Interrupt.inc`)

### 1. 主狀態機四步循環 (Main 10ms Cycle)
```mermaid
stateDiagram-v2
    [*] --> STATE_INIT : 上電復位 (POR)
    STATE_INIT --> STATE_IDLE : 自檢/RAM清零/ECAN就緒
    STATE_IDLE --> STATE_DRIVE : 收到 0x180 換向/運轉指令
    STATE_DRIVE --> STATE_BRAKE : 達到設定行程或超流報警
    STATE_BRAKE --> STATE_IDLE : 煞車 500ms 完成
    STATE_DRIVE --> STATE_ESTOP : 8.0A 堵轉超標 150ms
    STATE_ESTOP --> STATE_IDLE : 故障清除復位
```

### 2. 高優先權中斷服務常式 (High-Priority ISR)
- **CAN 接收中斷 (PIR5, RXB0IF)**：
  - 當收到標準 11-bit ID `0x180` 報文時，硬體瞬間產生中斷（延遲 $<1.25\,\mu\text{s}$）。
  - ISR 快速將 `RXB0D0 ~ RXB0D7` 數據拷貝至雙緩衝環形佇列 (Ring Buffer)，清除 `RXB0IF` 旗標後即刻退出，絕不在中斷內執行耗時計算！
- **Timer0 10ms 時基中斷**：
  - 驅動系統滴答計數器 (System Tick)，調度 ADC 取樣與 CAN 狀態週期心跳回傳 (`0x280`，週期 100ms)。
