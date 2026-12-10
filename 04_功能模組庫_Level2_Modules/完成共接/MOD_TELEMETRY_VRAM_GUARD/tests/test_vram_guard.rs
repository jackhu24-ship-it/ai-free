use mod_telemetry_vram_guard::{
    server::create_telemetry_router,
    zdr_governance::execute_zdr_purge_and_certify,
    ComputeBrain, LifecyclePhase, TelemetryFrame, TelemetryHub,
    RING_BUFFER_CAPACITY, VRAM_MELTDOWN_LIMIT_MB, VRAM_WARNING_LIMIT_MB,
};

#[test]
fn test_telemetry_hub_lifecycle_and_ring_buffer() {
    let hub = TelemetryHub::new("test_module");
    assert_eq!(*hub.current_module.read().unwrap(), "test_module");
    assert_eq!(*hub.current_phase.read().unwrap(), LifecyclePhase::Ingress);
    assert_eq!(*hub.current_brain.read().unwrap(), ComputeBrain::Idle);

    // Transition state
    hub.transition_state("test_module_stg", LifecyclePhase::Compute, ComputeBrain::DualBrain);
    assert_eq!(*hub.current_phase.read().unwrap(), LifecyclePhase::Compute);
    assert_eq!(*hub.current_brain.read().unwrap(), ComputeBrain::DualBrain);

    // Push 1,300 frames to verify bounded ring buffer behavior (<= 1,200)
    for i in 0..1300 {
        let frame = TelemetryFrame {
            timestamp_ms: 1000 + i,
            module_id: "test_module_stg".to_string(),
            lifecycle_phase: LifecyclePhase::Compute,
            compute_brain: ComputeBrain::DualBrain,
            gpu_count: 1,
            hottest_gpu_index: 0,
            max_single_gpu_vram_mb: 2048,
            vram_used_mb: 2048 + (i % 100),
            vram_total_mb: 65536,
            vram_limit_mb: VRAM_MELTDOWN_LIMIT_MB,
            gpu_utilization_pct: 50,
            gpu_temp_c: 45,
            breaker_tripped: false,
            zdr_audit_hash: None,
        };
        hub.push_frame(frame);
    }

    let buf_len = hub.ring_buffer.read().unwrap().len();
    assert_eq!(buf_len, RING_BUFFER_CAPACITY);
    assert_eq!(buf_len, 1200);

    // Verify peak vram
    let peak = *hub.peak_vram_mb.read().unwrap();
    assert!(peak >= 2048);
}

#[test]
fn test_2pass_zdr_purge_and_certify() {
    let hub = TelemetryHub::new("zdr_test_mod");
    let mut payload = vec![0x42u8; 4096];

    let hash = execute_zdr_purge_and_certify(&hub, &mut payload);
    assert_eq!(hash.len(), 64); // SHA-256 hex string length
    assert_eq!(payload.len(), 0); // Purged and cleared

    // Ring buffer must be cleared
    assert_eq!(hub.ring_buffer.read().unwrap().len(), 1); // Only the final locked governance frame pushed
    let final_frame = hub.ring_buffer.read().unwrap().front().unwrap().clone();
    assert_eq!(final_frame.lifecycle_phase, LifecyclePhase::Governance);
    assert_eq!(final_frame.compute_brain, ComputeBrain::Idle);
    assert_eq!(final_frame.vram_used_mb, 0);
    assert_eq!(final_frame.zdr_audit_hash, Some(hash));
}

#[test]
fn test_vram_limits() {
    assert_eq!(VRAM_MELTDOWN_LIMIT_MB, 51_200);
    assert_eq!(VRAM_WARNING_LIMIT_MB, 49_152);
    assert_eq!(RING_BUFFER_CAPACITY, 1_200);
}

#[tokio::test]
async fn test_axum_router_creation() {
    let hub = TelemetryHub::new("router_test");
    let _router = create_telemetry_router(hub);
}
