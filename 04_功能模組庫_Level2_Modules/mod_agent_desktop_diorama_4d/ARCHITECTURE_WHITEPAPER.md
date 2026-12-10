# PHANToM Grid Level 2 架構白皮書：mod_agent_desktop_diorama_4d

- **來源影片**：http://www.youtube.com/watch?v=SUbZMytiOW4
- **來源標題**：讓 AI 操作電腦，不用再截圖了｜agent-desktop (YouTube Shorts, 45s)
- **落盤路徑**：`04_功能模組庫_Level2_Modules/mod_agent_desktop_diorama_4d`
- **安全紅線**：硬性 50.0 GB 顯存熔斷、零動態擴容靜態暫存、33%/66% 1.35x 阻尼抽檢、ZDR 清零與 SHA-256 審計。

## 系統架構拓撲圖 (Mermaid Topology)

```mermaid
graph LR
    subgraph Untrusted_Zone[非信任輸入邊界]
        IN1[外部骨骼姿態張量]
        IN2[粒子初始場張量]
    end
    subgraph Guard_Perimeter[Phase 1 & VRAM 守衛層]
        G1[Finite & Contiguous Gate]
        G2[AdaptiveVRAMGuard 硬上限 50.0GB]
    end
    subgraph Isolated_Compute[Phase 2-3 靜態隔離算力域]
        BUF[預分配靜態 Staging Buffer]
        STR[Non-Default Compute Stream]
    end
    subgraph ZDR_Vault[Phase 4 ZDR 零殘留治理域]
        ZERO[In-Place Zero-Fill 記憶體抹除]
        WEAK[WeakRef 歸零驗證器]
        HASH[Canonical JSON SHA-256 日誌]
    end
    IN1 & IN2 --> G1 --> G2 --> BUF --> STR --> ZERO --> WEAK --> HASH
```

## 表一：全階段資源調配、臨界邊界與 Fallback 防禦矩陣表

| 階段 | 核心職責 | 資源與顯存預算 | 臨界邊界條件 | 異常觸發與 Fallback 防禦機制 |
| :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | 張量維度、記憶體連續性、數值合法性驗證 | CPU/GPU O(1) 標記檢查，額外顯存 0 MB | pose.ndim == 3、particle.ndim == 3、無 NaN/Inf | 立即拋出 ValueError，阻斷異常張量進入算子核心，不分配任何緩衝區。 |
| **Phase 2: Staging** | 靜態暫存區預分配與形狀鎖定 | 單批次上限 ≤ 2.0 GB（零動態擴容） | 禁止在計算迴圈內呼叫動態 cat/append 擴容 | 若輸入批次超出靜態預留容量，回退為拒絕執行並要求主管線切片重送。 |
| **Phase 3: Compute** | 4D 關節角速度阻尼、PBR 材質與三態粒子推進 | 動態顯存硬紅線 50.0 GB | 角速度閾值 2.8 rad/s；33% / 66% 強制抽檢 | 超閾值或抽檢點即時套用 1.35x 阻尼係數；若顯存達 50.0 GB 立即觸發 VRAMFuseTrippedError 熔斷。 |
| **Phase 4: Governance** | 非預設流同步、暫存區清零、弱引用檢查與審計 | 審計開銷 < 5 MB，歸零殘留 0 Bytes | 弱引用計數必須為 0，SHA-256 必為 64 字元十六進位 | 若同步或清零失敗，強制執行 gc.collect() 與 cuda.empty_cache() 並標記審計異常。 |
