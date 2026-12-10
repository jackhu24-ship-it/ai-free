# SPEC_FLAGSHIP_SBW_CCU.md
## PHANToM Grid :: 車規級線控底盤控制器 (Steer-by-Wire & Chassis Control Unit, SBW-CCU)
**旗艦原型番號**：`PG-FLAGSHIP-CCU-01`  
**認證目標**：ISO 26262 ASIL-D, AEC-Q104/Q200, IP67/IP69K, MIL-STD-810H Vibration  
**百大模組收斂清單**：
1. **底層算力**：PG-MOD-39 (WAM 50步物理想像), PG-MOD-40 (BitNet 三元微內核), PG-MOD-26 (雙腦顯存仲裁)
2. **電機驅動**：PG-MOD-29 (PMSM FOC 向量控制 + SVPWM 空間調變)
3. **安全電氣**：BMS 壓降防塌保護 ($\le 0.5\text{V}$), 50ms 雙向看門狗, CAN-FD 64B 冗餘
4. **結構熱流**：Foster RC 散熱壓鑄鋁機殼, 125Hz 諧波陷波避振, SRAM PUF 防拆自毀

---

### 一、 系統總體硬體架構 (System Architecture)
```mermaid
graph TD
    Power[12V/24V/48V Dual Battery Bus] --> PMIC[Automotive PMIC + Sag Clamping <= 0.5V]
    CANBus[Dual Redundant CAN-FD 64B] --> MCU[Infineon AURIX TC397 / STM32H7 Dual-Core ASIL-D]
    
    subgraph CCU_COMPUTE [Sovereign Core Embedded Stack]
        MCU --> NoStdRust[no_std Rust Microkernel <= 1.85us]
        NoStdRust --> FOC[FOC PMSM Motor Control 20kHz]
        NoStdRust --> NotchFilter[125Hz Harmonic Notch Filter]
        NoStdRust --> Watchdog[50ms Hardware Watchdog]
    end

    FOC --> GateDriver[Automotive 3-Phase Gate Driver]
    GateDriver --> Inverter[6x SiC MOSFET Power Stage 48V/120A]
    Inverter --> Actuator[Dual-Winding Steer-by-Wire Servo Actuator]

    Sensors[Dual Resolver + 6-DOF IMU + 10-bit ADC] --> MCU
    MCU --> PUF[SRAM PUF Zeroize Security Shield]
```

### 二、 四大物理生死線收斂規格 (Four Physical Boundaries)
1. **電化學能源**：大動態轉向負載下，48V 匯流排突波壓降 $\le 0.5\text{V}$，具備毫秒級超電容緩衝與切換。
2. **熱網絡散熱**：壓鑄鋁 ADC12 外殼 + 導熱矽膠（3.5 W/mK），滿載 120A 溫升 $\le 45^\circ\text{C}$，熱平衡無熱失控。
3. **機械振動疲勞**：底盤 125Hz 結構諧波共振點配置二階數字陷波濾波器（Depth -32dB），消除焊點疲勞斷裂風險。
4. **防拆物理自毀**：機殼開箱行程微動開關觸發，SRAM PUF 密鑰於 $0.85\mu\text{s}$ 內 2-Pass ZDR 清零，智財零洩漏。
