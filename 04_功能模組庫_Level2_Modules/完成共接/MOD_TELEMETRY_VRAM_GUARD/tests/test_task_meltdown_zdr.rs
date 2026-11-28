use futures::StreamExt;
use mod_telemetry_vram_guard::{
    collector::{evaluate_multi_gpu_meltdown, MultiGpuSnapshot},
    server::create_telemetry_router,
    zdr_governance::execute_zdr_purge_and_certify,
    ComputeBrain, LifecyclePhase, TelemetryFrame, TelemetryHub, RING_BUFFER_CAPACITY,
    VRAM_MELTDOWN_LIMIT_MB,
};
use std::net::SocketAddr;
use std::time::{Duration, SystemTime, UNIX_EPOCH};

fn current_millis() -> u64 {
    SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .unwrap_or_default()
        .as_millis() as u64
}

#[test]
fn test_gate_1_ring_buffer_boundary_and_lifecycle() {
    let hub = TelemetryHub::new("phantom_4d_stgca");
    hub.transition_state("phantom_4d_stgca", LifecyclePhase::Compute, ComputeBrain::DualBrain);

    for i in 0..2_500u64 {
        hub.push_frame(TelemetryFrame {
            timestamp_ms: current_millis() + i,
            module_id: "phantom_4d_stgca".to_string(),
            lifecycle_phase: LifecyclePhase::Compute,
            compute_brain: ComputeBrain::DualBrain,
            gpu_count: 2,
            hottest_gpu_index: 0,
            max_single_gpu_vram_mb: 8192,
            vram_used_mb: 16_384,
            vram_total_mb: 65_536,
            vram_limit_mb: VRAM_MELTDOWN_LIMIT_MB,
            gpu_utilization_pct: 85,
            gpu_temp_c: 68,
            breaker_tripped: false,
            zdr_audit_hash: None,
        });
    }
    assert_eq!(hub.ring_buffer.read().unwrap().len(), RING_BUFFER_CAPACITY);
}

#[test]
fn test_gate_2_50gb_vram_meltdown_and_zdr_purge() {
    let hub = TelemetryHub::new("MOD_AUTOCAD_COMPONENT_ENGINE");
    let mut sensitive_buf: Vec<u8> = vec![0xDE; 4096];
    let raw_ptr = sensitive_buf.as_ptr();
    let receipt = execute_zdr_purge_and_certify(&hub, &mut sensitive_buf);

    assert_eq!(sensitive_buf.len(), 0);
    unsafe {
        let slice = std::slice::from_raw_parts(raw_ptr, 4096);
        assert!(slice.iter().all(|&b| b == 0x00));
    }
    assert_eq!(receipt.len(), 64);
}

#[tokio::test]
async fn test_gate_3_axum_embedded_dashboard_and_sse_endpoints() {
    let hub = TelemetryHub::new("phantom_4d_stgca");
    let app = create_telemetry_router(hub.clone());
    let listener = tokio::net::TcpListener::bind(SocketAddr::from(([127, 0, 0, 1], 0)))
        .await
        .unwrap();
    let local_addr = listener.local_addr().unwrap();
    let server_task = tokio::spawn(async move {
        axum::serve(listener, app).await.unwrap();
    });

    let client = reqwest::Client::builder()
        .timeout(Duration::from_secs(3))
        .build()
        .unwrap();
    let resp = client.get(format!("http://{}/", local_addr)).send().await.unwrap();
    assert_eq!(resp.status(), reqwest::StatusCode::OK);
    let body = resp.text().await.unwrap();
    assert!(body.contains("PHANToM Grid // MULTI-GPU VRAM GUARD"));

    server_task.abort();
}

#[test]
fn test_gate_4_multi_gpu_cluster_sum_meltdown() {
    let hub = TelemetryHub::new("phantom_4d_stgca_nvlink_4x");
    let snapshot = MultiGpuSnapshot {
        device_count: 4,
        total_vram_used_mb: 112_000,
        total_vram_capacity_mb: 327_680,
        max_single_gpu_vram_mb: 28_000,
        hottest_gpu_index: 2,
        avg_gpu_utilization_pct: 88,
        max_gpu_temp_c: 74,
    };
    let mut wipe_buf = vec![0xFF; 1024];
    let eval = evaluate_multi_gpu_meltdown(&hub, &snapshot, VRAM_MELTDOWN_LIMIT_MB, Some(102_400), &mut wipe_buf);
    assert!(eval.tripped && !eval.single_gpu_tripped && eval.cluster_sum_tripped);
}

#[test]
fn test_gate_5_multi_gpu_skewed_single_card_spike_meltdown() {
    let hub = TelemetryHub::new("MOD_MAYA_AUTOMATION_ENGINE");
    let snapshot = MultiGpuSnapshot {
        device_count: 4,
        total_vram_used_mb: 65_000,
        total_vram_capacity_mb: 327_680,
        max_single_gpu_vram_mb: 53_000,
        hottest_gpu_index: 3,
        avg_gpu_utilization_pct: 42,
        max_gpu_temp_c: 86,
    };
    let mut wipe_buf = vec![0xAA; 1024];
    let eval = evaluate_multi_gpu_meltdown(&hub, &snapshot, VRAM_MELTDOWN_LIMIT_MB, None, &mut wipe_buf);
    assert!(eval.tripped && eval.single_gpu_tripped && !eval.cluster_sum_tripped);
}

#[tokio::test]
async fn test_gate_6_axum_root_embedded_dashboard_http_200() {
    let hub = TelemetryHub::new("MOD_TELEMETRY_VRAM_GUARD_UI_GATE");
    hub.transition_state(
        "MOD_TELEMETRY_VRAM_GUARD_UI_GATE",
        LifecyclePhase::Compute,
        ComputeBrain::DualBrain,
    );

    let app = create_telemetry_router(hub);
    let listener = tokio::net::TcpListener::bind(SocketAddr::from(([127, 0, 0, 1], 0)))
        .await
        .expect("Failed to bind ephemeral localhost port for Axum root UI test");
    let local_addr = listener.local_addr().expect("Failed to read bound socket address");

    let server_task = tokio::spawn(async move {
        axum::serve(listener, app).await.unwrap();
    });

    let client = reqwest::Client::builder()
        .timeout(Duration::from_secs(3))
        .build()
        .expect("Failed to construct reqwest HTTP client");

    let root_url = format!("http://{}/", local_addr);
    let resp = client
        .get(&root_url)
        .send()
        .await
        .expect("HTTP GET / request to embedded dashboard failed");

    assert_eq!(resp.status(), reqwest::StatusCode::OK);

    let content_type = resp
        .headers()
        .get(reqwest::header::CONTENT_TYPE)
        .and_then(|v| v.to_str().ok())
        .unwrap_or("");
    assert!(content_type.to_lowercase().contains("text/html"));

    let html_payload = resp.text().await.expect("Failed to decode HTML body");
    assert!(html_payload.contains("<!DOCTYPE html>"));
    assert!(html_payload.contains("PHANToM Grid"));
    assert!(html_payload.contains("<canvas id=\"vram-canvas\"></canvas>"));
    assert!(html_payload.contains("/telemetry/stream"));

    server_task.abort();
}

#[tokio::test]
async fn test_gate_7_sse_telemetry_stream_realtime_json() {
    let hub = TelemetryHub::new("MOD_TELEMETRY_SSE_GATE");
    hub.transition_state(
        "MOD_TELEMETRY_SSE_GATE",
        LifecyclePhase::Compute,
        ComputeBrain::DualBrain,
    );

    hub.push_frame(TelemetryFrame {
        timestamp_ms: 1_700_000_001,
        module_id: "MOD_TELEMETRY_SSE_GATE".to_string(),
        lifecycle_phase: LifecyclePhase::Compute,
        compute_brain: ComputeBrain::DualBrain,
        gpu_count: 2,
        hottest_gpu_index: 0,
        max_single_gpu_vram_mb: 12_288,
        vram_used_mb: 20_480,
        vram_total_mb: 131_072,
        vram_limit_mb: VRAM_MELTDOWN_LIMIT_MB,
        gpu_utilization_pct: 64,
        gpu_temp_c: 58,
        breaker_tripped: false,
        zdr_audit_hash: None,
    });

    let app = create_telemetry_router(hub.clone());
    let listener = tokio::net::TcpListener::bind(SocketAddr::from(([127, 0, 0, 1], 0)))
        .await
        .expect("Failed to bind ephemeral localhost port for SSE stream test");
    let local_addr = listener.local_addr().expect("Failed to read bound socket address");

    let server_task = tokio::spawn(async move {
        axum::serve(listener, app).await.unwrap();
    });

    let client = reqwest::Client::builder()
        .timeout(Duration::from_secs(5))
        .build()
        .expect("Failed to build reqwest client");

    let sse_url = format!("http://{}/telemetry/stream", local_addr);
    let resp = client
        .get(&sse_url)
        .send()
        .await
        .expect("Failed to connect to /telemetry/stream SSE endpoint");

    assert_eq!(resp.status(), reqwest::StatusCode::OK);
    let content_type = resp
        .headers()
        .get(reqwest::header::CONTENT_TYPE)
        .and_then(|v| v.to_str().ok())
        .unwrap_or("");
    assert!(content_type.to_lowercase().contains("text/event-stream"));

    let producer_hub = hub.clone();
    tokio::spawn(async move {
        tokio::time::sleep(Duration::from_millis(80)).await;
        producer_hub.push_frame(TelemetryFrame {
            timestamp_ms: 1_700_000_002,
            module_id: "MOD_TELEMETRY_SSE_GATE".to_string(),
            lifecycle_phase: LifecyclePhase::Compute,
            compute_brain: ComputeBrain::DualBrain,
            gpu_count: 2,
            hottest_gpu_index: 1,
            max_single_gpu_vram_mb: 18_432,
            vram_used_mb: 32_768,
            vram_total_mb: 131_072,
            vram_limit_mb: VRAM_MELTDOWN_LIMIT_MB,
            gpu_utilization_pct: 89,
            gpu_temp_c: 71,
            breaker_tripped: false,
            zdr_audit_hash: None,
        });
    });

    let mut byte_stream = resp.bytes_stream();
    let mut raw_sse_buf = String::new();
    let mut received_frames: Vec<TelemetryFrame> = Vec::new();

    let read_result = tokio::time::timeout(Duration::from_secs(3), async {
        while let Some(chunk_res) = byte_stream.next().await {
            let chunk = chunk_res.expect("Error reading SSE byte chunk");
            raw_sse_buf.push_str(&String::from_utf8_lossy(&chunk));

            while let Some(pos) = raw_sse_buf.find("\n\n") {
                let event_block = raw_sse_buf[..pos].to_string();
                raw_sse_buf = raw_sse_buf[pos + 2..].to_string();

                for line in event_block.lines() {
                    if let Some(json_str) = line.strip_prefix("data:") {
                        let trimmed = json_str.trim();
                        if !trimmed.is_empty() && trimmed != "keep-alive" {
                            let parsed: TelemetryFrame = serde_json::from_str(trimmed)
                                .expect("Failed to deserialize SSE data payload");
                            received_frames.push(parsed);
                        }
                    }
                }
            }

            if received_frames.len() >= 2 {
                break;
            }
        }
    })
    .await;

    assert!(read_result.is_ok());
    assert_eq!(received_frames[0].timestamp_ms, 1_700_000_001);
    assert_eq!(received_frames[1].timestamp_ms, 1_700_000_002);
    assert_eq!(received_frames[1].vram_used_mb, 32_768);

    server_task.abort();
}

#[tokio::test]
async fn test_gate_8_sse_lagged_frame_drop_backpressure_resilience() {
    let hub = TelemetryHub::new("MOD_TELEMETRY_SSE_LAG_STRESS");
    hub.transition_state(
        "MOD_TELEMETRY_SSE_LAG_STRESS",
        LifecyclePhase::Compute,
        ComputeBrain::DualBrain,
    );

    let app = create_telemetry_router(hub.clone());
    let listener = tokio::net::TcpListener::bind(SocketAddr::from(([127, 0, 0, 1], 0)))
        .await
        .expect("Failed to bind ephemeral localhost port for SSE lag stress test");
    let local_addr = listener.local_addr().expect("Failed to read bound socket address");

    let server_task = tokio::spawn(async move {
        axum::serve(listener, app).await.unwrap();
    });

    let client = reqwest::Client::builder()
        .timeout(Duration::from_secs(5))
        .build()
        .expect("Failed to build reqwest client");

    let sse_url = format!("http://{}/telemetry/stream", local_addr);
    let resp = client
        .get(&sse_url)
        .send()
        .await
        .expect("Failed to connect slow SSE client");
    assert_eq!(resp.status(), reqwest::StatusCode::OK);

    for seq in 0..800u64 {
        hub.push_frame(TelemetryFrame {
            timestamp_ms: 2_000_000 + seq,
            module_id: "MOD_TELEMETRY_SSE_LAG_STRESS".to_string(),
            lifecycle_phase: LifecyclePhase::Compute,
            compute_brain: ComputeBrain::DualBrain,
            gpu_count: 2,
            hottest_gpu_index: 0,
            max_single_gpu_vram_mb: 16_384,
            vram_used_mb: 24_576,
            vram_total_mb: 131_072,
            vram_limit_mb: VRAM_MELTDOWN_LIMIT_MB,
            gpu_utilization_pct: 92,
            gpu_temp_c: 74,
            breaker_tripped: false,
            zdr_audit_hash: None,
        });
    }

    hub.push_frame(TelemetryFrame {
        timestamp_ms: 9_999_999,
        module_id: "MOD_TELEMETRY_SSE_LAG_STRESS".to_string(),
        lifecycle_phase: LifecyclePhase::Compute,
        compute_brain: ComputeBrain::DualBrain,
        gpu_count: 2,
        hottest_gpu_index: 1,
        max_single_gpu_vram_mb: 20_480,
        vram_used_mb: 40_960,
        vram_total_mb: 131_072,
        vram_limit_mb: VRAM_MELTDOWN_LIMIT_MB,
        gpu_utilization_pct: 95,
        gpu_temp_c: 76,
        breaker_tripped: false,
        zdr_audit_hash: None,
    });

    let mut byte_stream = resp.bytes_stream();
    let mut raw_buf = String::new();
    let mut saw_latest_frame = false;

    let drain_res = tokio::time::timeout(Duration::from_secs(3), async {
        while let Some(chunk_res) = byte_stream.next().await {
            let chunk = chunk_res.expect("SSE stream disconnected unexpectedly after Lagged error");
            raw_buf.push_str(&String::from_utf8_lossy(&chunk));

            while let Some(pos) = raw_buf.find("\n\n") {
                let block = raw_buf[..pos].to_string();
                raw_buf = raw_buf[pos + 2..].to_string();

                for line in block.lines() {
                    if let Some(data_str) = line.strip_prefix("data:") {
                        let trimmed = data_str.trim();
                        if !trimmed.is_empty() && trimmed != "keep-alive" {
                            let frame: TelemetryFrame = serde_json::from_str(trimmed)
                                .expect("Failed to parse SSE JSON frame after lag drop");
                            if frame.timestamp_ms == 9_999_999 && frame.vram_used_mb == 40_960 {
                                saw_latest_frame = true;
                            }
                        }
                    }
                }
            }

            if saw_latest_frame {
                break;
            }
        }
    })
    .await;

    assert!(
        drain_res.is_ok() && saw_latest_frame,
        "Slow SSE client failed to recover and receive latest frame after Lagged drop"
    );

    server_task.abort();
}
