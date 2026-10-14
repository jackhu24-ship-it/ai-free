# SPEC_17: 雙流實時濾波與時鐘對齊門禁白皮書

## 1. 系統拓撲架構圖 (System Topology Diagram)
[CAN-FD Bus] ----+
                 +--> [DualStreamPTPAligner (Level 1)] --> [ChaosFaultInjector (Level 2)] --> [Nominal Path]
[SOME/IP Eth] ---+             ^                                   |
                               |                                   v (Trip)
                        [PTP Clock Master]                 [Hard Brake Fence]

## 2. 雙流時序對齊圖 (Sequence Diagram)
CAN-FD Frame       SOME/IP Vision        PTP Aligner           Safety Fence
    |                    |                    |                     |
    +--(ts_can)--------->+------------------->|                     |
    |                    +--(ts_eth)--------->|                     |
    |                    |                    |-- Skew <= 5ms ----->| (Pass)
    |                    |                    |-- Skew > 5ms ------>| (TRIP_BRAKE)

## 3. 數據合流狀態機圖 (State Machine Diagram)
[BOOT] --> [PTP_SEARCHING] --(Skew <= 5ms)--> [PTP_LOCKED] --(Fault Injected)--> [TRIP_BRAKE]
                 |                                                                     |
                 +------------------(Timeout > 50ms)-----------------------------------+

## 4. 硬熔斷抱閘邊界圖 (Safety Fence Diagram)
   Normal Envelope: | Steer | <= 45.0 deg , Skew <= 5.0 ms , CRC == 0xB8A2
   ------------------------------------------------------------------------
   [OUT OF BOUNDS] --> Immediate FTTI Hard Brake Flag (safe_state = True)

## 5. ASIL-D 核心防禦與容差指標表 (Metric Table)
| 監控維度 | 門禁閾值 | 熔斷動作 | 恢復條件 | 驗收狀態 |
| :--- | :--- | :--- | :--- | :--- |
| PTP 時鐘偏差 (Skew) | <= 5.0 ms | TRIP_BRAKE | 連續 3 幀同步 | ALL PASS |
| CAN-FD CRC16 | 0xB8A2 | TRIP_BRAKE | 人工重置 | ALL PASS |
| 底盤轉向指令邊界 | [-45.0 deg, +45.0 deg] | TRIP_BRAKE | 回中校準 | ALL PASS |