# PHANToM Grid :: MOD_TELEMETRY_VRAM_GUARD
> **PHANToM Grid Level 2 Telemetry Collector & 50GB VRAM Circuit Breaker**  
> **規範標準**：LAW-ENG-09 鏡像沙盒隔離工法 ✕ 四階段生命週期（Ingress $\rightarrow$ Staging $\rightarrow$ Compute $\rightarrow$ Governance） ✕ ASIL-D 50GB VRAM 硬熔斷 ✕ 2-Pass ZDR (0.00MB) 物理銷毀

---

## 🏛️ 一、模組概述
本模組為 PHANToM Grid Level 2 核心遙測探針與 50GB VRAM 熔斷守護庫，採用純 Rust 零分配（Zero-Allocation）架構，具備以下四大特性：
1. **硬體級零顯存開銷**：透過 `nvml-wrapper` 直接透過 C ABI 讀取驅動層顯存計數器，不建立 CUDA 上下文，主機記憶體佔用極低，GPU 顯存開銷 0.00 MB。
2. **50GB VRAM 硬熔斷器**：48GB 預警水位（49,152 MB），50GB 強制熔斷（51,200 MB），突破臨界即刻向失控子進程發送強制終止信號（Windows `taskkill` / Linux `pkill -9`）。
3. **無鎖環形緩衝區（Ring Buffer）**：容量鎖死 1,200 幀（60 秒 @ 20Hz），記憶體開銷 < 256KB，杜絕長時間壓測 OOM 洩漏。
4. **2-Pass ZDR 物理銷毀**：Pass 1 (`0xFF`) 覆寫，Pass 2 (`0x00`) 歸零，配合 `compiler_fence` 防編譯器優化，生成不可篡改 SHA-256 治理憑證。

---

## 📁 二、檔案架構
```text
MOD_TELEMETRY_VRAM_GUARD/
├── Cargo.toml
├── README.md
├── src/
│   ├── lib.rs              # 模組對外介面、四階段狀態機與 TelemetryHub
│   ├── collector.rs        # NVML 硬體探針與 50GB VRAM 熔斷執行器
│   ├── server.rs           # Axum 零拷貝 SSE 串流與跨域介面
│   └── zdr_governance.rs   # 2-Pass ZDR 物理銷毀與 SHA-256 審計憑證生成
└── tests/
    └── test_vram_guard.rs  # 單元閉環測試
```

---

## ⚡ 三、使用範例
```rust
use mod_telemetry_vram_guard::{
    collector::spawn_telemetry_collector,
    server::create_telemetry_router,
    ComputeBrain, LifecyclePhase, TelemetryHub,
};
use std::net::SocketAddr;

#[tokio::main]
async fn main() {
    let hub = TelemetryHub::new("phantom_4d_stgca");

    // 啟動 20Hz (50ms) 探針與 50GB 熔斷器
    let collector_hub = hub.clone();
    tokio::spawn(async move {
        spawn_telemetry_collector(collector_hub, 50, 0).await;
    });

    // 啟動 SSE 串流伺服器
    let server_hub = hub.clone();
    tokio::spawn(async move {
        let app = create_telemetry_router(server_hub);
        let addr = SocketAddr::from(([127, 0, 0, 1], 9090));
        let listener = tokio::net::TcpListener::bind(addr).await.unwrap();
        axum::serve(listener, app).await.unwrap();
    });

    // 狀態機轉移
    hub.transition_state("phantom_4d_stgca", LifecyclePhase::Compute, ComputeBrain::DualBrain);
}
```
