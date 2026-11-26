use crate::{ComputeBrain, LifecyclePhase, TelemetryFrame, TelemetryHub, VRAM_MELTDOWN_LIMIT_MB};
use sha2::{Digest, Sha256};
use std::ptr;
use std::sync::Arc;
use std::time::{SystemTime, UNIX_EPOCH};

pub fn execute_zdr_purge_and_certify(
    hub: &Arc<TelemetryHub>,
    sandbox_payload: &mut Vec<u8>,
) -> String {
    let peak_vram = *hub.peak_vram_mb.read().unwrap_or_else(|e| e.into_inner());
    let module_id = hub
        .current_module
        .read()
        .unwrap_or_else(|e| e.into_inner())
        .clone();

    let now_ms = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .unwrap_or_default()
        .as_millis() as u64;

    unsafe {
        let ptr = sandbox_payload.as_mut_ptr();
        let len = sandbox_payload.len();
        ptr::write_bytes(ptr, 0xFF, len);
        std::sync::atomic::compiler_fence(std::sync::atomic::Ordering::SeqCst);
        ptr::write_bytes(ptr, 0x00, len);
        std::sync::atomic::compiler_fence(std::sync::atomic::Ordering::SeqCst);
    }
    sandbox_payload.clear();

    if let Ok(mut buf) = hub.ring_buffer.write() {
        buf.clear();
    }

    let mut hasher = Sha256::new();
    let audit_raw = format!(
        "PHANTOM_GRID_ZDR|MOD:{}|PEAK_VRAM_MB:{}|TS:{}|PASS:2",
        module_id, peak_vram, now_ms
    );
    hasher.update(audit_raw.as_bytes());
    let receipt_hash = hex::encode(hasher.finalize());

    if let Ok(mut phase) = hub.current_phase.write() {
        *phase = LifecyclePhase::Governance;
    }

    let final_frame = TelemetryFrame {
        timestamp_ms: now_ms,
        module_id,
        lifecycle_phase: LifecyclePhase::Governance,
        compute_brain: ComputeBrain::Idle,
        gpu_count: 1,
        hottest_gpu_index: 0,
        max_single_gpu_vram_mb: 0,
        vram_used_mb: 0,
        vram_total_mb: 0,
        vram_limit_mb: VRAM_MELTDOWN_LIMIT_MB,
        gpu_utilization_pct: 0,
        gpu_temp_c: 0,
        breaker_tripped: false,
        zdr_audit_hash: Some(receipt_hash.clone()),
    };
    hub.push_frame(final_frame);

    receipt_hash
}
