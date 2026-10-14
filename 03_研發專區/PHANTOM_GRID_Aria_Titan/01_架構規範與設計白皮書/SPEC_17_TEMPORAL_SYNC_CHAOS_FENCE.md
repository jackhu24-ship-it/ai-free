# SPEC_17: 雙流實時濾波與時鐘對齊門禁白皮書

## 1. 系統拓撲架構圖 (System Topology Diagram)
[CAN-FD Chassis Bus 0x1A0] ----+
                                +--> [DualStreamPTPAligner (L1)] ---> [ChaosFaultInjector (L2)] ---> [Titan Engine]
[SOME/IP Vision Bus 0x1001] ---+
                                          ^                                     |
                                          | (Time Skew <= 5ms)                  v (Trip)
                                   [PTP Clock Master]                   [Hard Brake Fence]

## 2. 雙流時序對齊圖 (Sequence Diagram)
CAN-FD Frame (ts_can)   --> PTP Aligner --> Check |ts_can - ts_eth| <= 5.0ms
SOME/IP Vision (ts_eth) --> PTP Aligner
Decision 1: If Skew <= 5.0ms -> State = PTP_LOCKED, Forward to L2
Decision 2: If Skew >  5.0ms -> State = CLOCK_SKEW_FAULT -> Action = TRIP_BRAKE

## 3. 數據合流狀態機圖 (State Machine Diagram)
[BOOT] ---> [PTP_SEARCHING] --- (Skew <= 5ms) ---> [PTP_LOCKED] ---> (Bus Fault / CRC Error) ---> [TRIP_BRAKE]
                   |                                                                                     |
                   +------------------------ (Timeout > 50ms) -------------------------------------------+

## 4. 硬熔斷抱閘邊界圖 (Safety Fence Diagram)
Normal Envelope : | Steer Angle | <= 45.0 deg , Skew <= 5.0 ms , CRC == 0xB8A2
Breach Boundary : | Steer Angle | >  45.0 deg OR Skew > 5.0 ms OR CRC != 0xB8A2
Action Response : safe_state = True, Hard Brake Trigger, Disallow Drive Forward

## 5. ASIL-D 核心防禦與容差指標表 (Metric Table)
| 監控維度 | 門禁閾值 | 熔斷動作 | 恢復條件 | 驗收狀態 |
| :--- | :--- | :--- | :--- | :--- |
| PTP 時鐘偏差 (Skew) | <= 5.0 ms | TRIP_BRAKE | 連續 3 幀同步 | ALL PASS |
| CAN-FD CRC16 校驗 | 0xB8A2 | TRIP_BRAKE | 系統人工復位 | ALL PASS |
| 底盤轉角極限門禁 | [-45.0 deg, +45.0 deg] | TRIP_BRAKE | 舵角回中校準 | ALL PASS |
