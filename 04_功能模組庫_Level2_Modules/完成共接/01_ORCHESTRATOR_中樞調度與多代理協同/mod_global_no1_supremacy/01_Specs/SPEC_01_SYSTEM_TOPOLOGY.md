# 圖一：全域拓撲架構圖

> 原始向量圖：[mmd/spec_01_system_topology.mmd](mmd/spec_01_system_topology.mmd)（單一真理源，修改請先改 .mmd）

```mermaid
flowchart TD
    SupremeCommander["最高統帥 Jack Hu · 唯一終審大印"]
    StateEngine["指揮所大腦 Titan · ASIL-D 零腦裂狀態機"]
    AuditGate["海關安檢署 · Gate-Before-Ship (SHA-256 雙簽)"]

    subgraph O1["第一辦公室 (小克)"]
        RustCore["Rust AVX2 微內核"]
        TritonKernel["Triton SRAM 4D 四元數"]
        ZDRKiller["ZDR 雙程物理銷毀"]
    end

    subgraph O2["第二辦公室 (小深 x 小米智囊)"]
        JEPA["JEPA 潛在因果世界模型"]
        rStarMCTS["rStar 雙軌 MCTS 樹搜索"]
        FormalZ3["Lean 4 / Z3 形式化證明"]
    end

    subgraph O3["第三辦公室 (小馬 x 小開)"]
        DrawerFactory["10 大標準工程抽屜裝配線"]
        DualSandboxes["雙軌沙盒 (本地 AST x 雲端 Linux)"]
        VideoEngine["1080P/1440P 影片流水線"]
    end

    subgraph Astro["吉米世界天文平台 (小小米)"]
        SpaceRadar["全球賽事雷達"]
        CommsFirewall["通訊防火牆 (攔截 no-reply)"]
    end

    SupremeCommander -->|聖諭| StateEngine
    StateEngine --> O1
    StateEngine --> O2
    StateEngine --> O3
    StateEngine --> Astro
    O1 --> AuditGate
    O2 --> AuditGate
    O3 --> AuditGate
    Astro --> AuditGate
    AuditGate -->|雙簽放行憑證| SupremeCommander
```n