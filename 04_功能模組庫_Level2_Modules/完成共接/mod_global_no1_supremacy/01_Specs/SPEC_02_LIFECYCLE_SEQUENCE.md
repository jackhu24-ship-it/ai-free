# 圖二：全生命週期時序圖

> 原始向量圖：[mmd/spec_02_lifecycle_sequence.mmd](mmd/spec_02_lifecycle_sequence.mmd)（單一真理源，修改請先改 .mmd）

```mermaid
sequenceDiagram
    autonumber
    participant SC as 最高統帥
    participant CP as 指揮所大腦
    participant O2 as 二辦
    participant O1 as 一辦
    participant O3 as 三辦
    participant TST as tests 抽屜
    participant AG as 海關安檢署

    SC->>CP: 下達全球第一推進軍令
    CP->>O2: 四圖一表與 MMD 編寫工單
    O2-->>CP: 01_Specs (MD + MMD) 落盤
    CP->>O1: 底層微內核與算子封裝
    O1-->>CP: 算子自測全綠回執
    CP->>O3: 10 大抽屜與多媒體總裝
    O3->>TST: 觸發全套門禁
    TST-->>AG: closure + chaos 全綠回執
    AG->>AG: 顯存 < 50GB / ZDR = 0 / 幾何審計 / 雙簽
    AG-->>SC: SHA-256 放行憑證
    SC->>SC: 驗收蓋印
```n