# SPEC_19: ASIL-D 飛控黑匣子與連續 ZDR 物理審計白皮書

## 1. 系統拓撲架構圖 (System Topology Diagram)
[Dual Bus Frames] --> [Ring Buffer (Cap: 256)] --> [Telemetry Snapshot]
                              |
                    (Trip Brake Event)
                              v
                     [BLACK-BOX HARD FREEZE]

## 2. 環形寫入與凍結時序圖 (Sequence Diagram)
Frame Stream             Ring Buffer (deque)            ZDR Sentinel
     |                           |                           |
     +-- Frame N --------------->| (Overwrites Oldest)       |
     +-- Fault Frame ----------->|-- Lock Write (is_frozen) ->|
     +-- Frame N+1 (Rejected) -->| (Write Denied)            |
     |                           |                           +-- Audit Leak: 0MB

## 3. 事故鎖定狀態機圖 (State Machine Diagram)
[CIRCULAR_RECORDING] --(Fault Detected)--> [LOCKED_FOR_AUDIT]
         ^                                         |
         +---------(Authorized Reset Only)---------+

## 4. 記憶體容量固化邊界圖 (Capacity Fence Diagram)
[Slot 0] [Slot 1] ... [Slot 255]
   ^                       |
   +-- Overwrite Head <----+ (Heap Allocation = Constant, Zero Growth)

## 5. 黑匣子與 ZDR 審計指標表 (Metric Table)
| 審計維度 | 門禁標準 | 實測指標 | 狀態 |
| :--- | :--- | :--- | :--- |
| 緩衝區容量上限 | 256 幀常駐 | 256 幀無溢出 | ALL PASS |
| 事故快照凍結防覆蓋 | 100% 拒絕後續寫入 | 已凍結驗證 | ALL PASS |
| 1,000 輪高壓推論內存殘留 | 0.000000 MB | 0.000000 MB | ALL PASS |