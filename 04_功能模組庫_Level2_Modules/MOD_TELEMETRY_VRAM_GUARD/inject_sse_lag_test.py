# -*- coding: utf-8 -*-
"""
PHANToM Grid - Pure ASCII Test Injector for SSE Lagged Frame Drop Resilience
"""
from pathlib import Path

TARGET_FILES = [
    Path(r"G:\我的雲端硬碟\260803_opencode\04_功能模組庫_Level2_Modules\MOD_TELEMETRY_VRAM_GUARD\tests\test_task_meltdown_zdr.rs"),
    Path(__file__).resolve().parent / "tests" / "test_task_meltdown_zdr.rs",
]

TEST_CODE = """
/// Gate 8: 高頻推播下 SSE BroadcastStream 落後幀丟棄 (Lagged Frame Drop) 防阻塞抗壓測試
/// 驗證項目：
/// 1. 在慢速 SSE 客戶端連線後暫停讀取期間，高頻連續推入 800 幀 (遠超 broadcast::channel(256) 容量)
/// 2. 驗證背景推播不發生任何阻塞或 Panic
/// 3. 客戶端恢復讀取時，BroadcastStream 自動丟棄落後舊幀並無縫接收最新幀 (timestamp_ms = 9_999_999)
#[tokio::test]
async fn test_gate_sse_lagged_frame_drop_backpressure_resilience() {
    use futures::StreamExt;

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

    // 1. 建立慢速客戶端連線，建立訂閱後刻意暫不消費 byte_stream
    let sse_url = format!("http://{}/telemetry/stream", local_addr);
    let resp = client
        .get(&sse_url)
        .send()
        .await
        .expect("Failed to connect slow SSE client");
    assert_eq!(resp.status(), reqwest::StatusCode::OK);

    // 2. 高頻突發推入 800 幀 (超越 broadcast::channel 256 佇列上限，強制觸發 Lagged)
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

    // 3. 推入一筆具有明確識別標記的最新基準幀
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

    // 4. 慢速客戶端恢復消費串流，驗證未斷線且成功接收到最新幀 (9_999_999)
    let mut byte_stream = resp.bytes_stream();
    let mut raw_buf = String::new();
    let mut saw_latest_frame = false;

    let drain_res = tokio::time::timeout(Duration::from_secs(3), async {
        while let Some(chunk_res) = byte_stream.next().await {
            let chunk = chunk_res.expect("SSE stream disconnected unexpectedly after Lagged error");
            raw_buf.push_str(&String::from_utf8_lossy(&chunk));

            while let Some(pos) = raw_buf.find("\\n\\n") {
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
"""


def main() -> None:
    for target in TARGET_FILES:
        if not target.exists():
            continue
        existing = target.read_text(encoding="utf-8")
        if "test_gate_sse_lagged_frame_drop_backpressure_resilience" in existing:
            print(f"[SKIP] Gate 8 test already exists in: {target}")
            continue
        target.write_text(existing.rstrip() + "\n" + TEST_CODE, encoding="utf-8")
        print(f"[OK] Injected Gate 8 test into: {target}")


if __name__ == "__main__":
    main()
