use mod_telemetry_vram_guard::{
    collector::spawn_telemetry_collector,
    server::create_telemetry_router,
    ComputeBrain, LifecyclePhase, TelemetryHub,
};
use std::net::SocketAddr;

#[tokio::main]
async fn main() {
    // 1. 初始化遙測中樞
    let telemetry_hub = TelemetryHub::new("phantom_4d_stgca");

    // 2. 背景啟動 50ms (20Hz) NVML 探針與 50GB VRAM 熔斷保護
    let collector_hub = telemetry_hub.clone();
    tokio::spawn(async move {
        spawn_telemetry_collector(collector_hub, 50, 0).await;
    });

    // 3. 背景啟動 Axum SSE 遙測伺服器
    let server_hub = telemetry_hub.clone();
    tokio::spawn(async move {
        let app = create_telemetry_router(server_hub);
        let addr = SocketAddr::from(([127, 0, 0, 1], 9090));
        let listener = tokio::net::TcpListener::bind(addr).await.unwrap();
        axum::serve(listener, app).await.unwrap();
    });

    // 4. 業務模組執行時僅需一行更新狀態機
    telemetry_hub.transition_state(
        "phantom_4d_stgca",
        LifecyclePhase::Compute,
        ComputeBrain::DualBrain,
    );
}
