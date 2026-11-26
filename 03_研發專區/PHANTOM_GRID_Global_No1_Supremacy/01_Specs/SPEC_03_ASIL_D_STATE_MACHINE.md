# 圖三：ASIL-D 零腦裂狀態機轉移圖

> 原始向量圖：[mmd/spec_03_state_machine.mmd](mmd/spec_03_state_machine.mmd)（單一真理源，修改請先改 .mmd）

```mermaid
stateDiagram-v2
    [*] --> STANDBY
    STANDBY --> INGRESS: 接收軍令/工單
    INGRESS --> SPEC_FIRST: 四圖一表先行
    SPEC_FIRST --> COMPUTING: 圖紙就緒
    COMPUTING --> TESTING_GATE: 提交 tests 門禁
    TESTING_GATE --> AUDIT_GATE: 測試全綠
    TESTING_GATE --> ERROR_CIRCUIT_BREAKER: 測試失敗
    AUDIT_GATE --> DISPATCHED: 雙簽通過
    AUDIT_GATE --> ERROR_CIRCUIT_BREAKER: 指標未達標
    ERROR_CIRCUIT_BREAKER --> SPEC_FIRST: 回爐重做
    DISPATCHED --> STANDBY: 狀態歸零
```n