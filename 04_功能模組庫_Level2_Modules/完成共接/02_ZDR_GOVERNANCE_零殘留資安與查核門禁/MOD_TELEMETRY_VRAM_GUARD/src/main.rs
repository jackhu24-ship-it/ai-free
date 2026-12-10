use mod_telemetry_vram_guard::{
    collector::spawn_multi_gpu_telemetry_collector,
    server::create_telemetry_router,
    ComputeBrain, LifecyclePhase, TelemetryHub, VRAM_MELTDOWN_LIMIT_MB,
};
use std::net::SocketAddr;

#[tokio::main]
async fn main() {
    let hub = TelemetryHub::new("MOD_TELEMETRY_VRAM_GUARD");
    hub.transition_state(
        "MOD_TELEMETRY_VRAM_GUARD",
        LifecyclePhase::Compute,
        ComputeBrain::DualBrain,
    );

    let collector_hub = hub.clone();
    tokio::spawn(async move {
        spawn_multi_gpu_telemetry_collector(collector_hub, 50, VRAM_MELTDOWN_LIMIT_MB, None).await;
    });

    let app = create_telemetry_router(hub);
    let addr = SocketAddr::from(([127, 0, 0, 1], 9090));
    let listener = tokio::net::TcpListener::bind(addr).await.unwrap();
    axum::serve(listener, app).await.unwrap();
}
