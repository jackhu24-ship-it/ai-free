# 圖四：混沌防禦與反脆弱架構圖

> 原始向量圖：[mmd/spec_04_chaos_defense_tree.mmd](mmd/spec_04_chaos_defense_tree.mmd)（單一真理源，修改請先改 .mmd）

```mermaid
flowchart LR
    ChaosInject["極限混沌擾動 (1,500 輪注入)"]
    D1["防線1: ASIL-D 快速熔斷器"]
    D2["防線2: 四元數邊界鉗位 (||q||=1)"]
    D3["防線3: ZDR 雙程置零 (0xAA -> 0x00)"]
    D4["防線4: Rule 44 負樣本免疫記憶"]
    Outcome["不崩潰 · 顯存不溢出 · 殘留 0 MB"]
    ChaosInject --> D1 --> D2 --> D3 --> D4 --> Outcome
```n