use crate::zdr_governance::execute_zdr_purge_and_certify;
use crate::{ComputeBrain, LifecyclePhase, TelemetryFrame, TelemetryHub, VRAM_MELTDOWN_LIMIT_MB};
use nvml_wrapper::enum_wrappers::device::TemperatureSensor;
use nvml_wrapper::Nvml;
use std::process::Command;
use std::sync::Arc;
use std::time::{Duration, SystemTime, UNIX_EPOCH};
use tokio::time::interval;
use tracing::{error, info, warn};

#[derive(Debug, Clone, Copy)]
pub struct MultiGpuSnapshot {
    pub device_count: u32,
    pub total_vram_used_mb: u64,
    pub total_vram_capacity_mb: u64,
    pub max_single_gpu_vram_mb: u64,
    pub hottest_gpu_index: u32,
    pub avg_gpu_utilization_pct: u32,
    pub max_gpu_temp_c: u32,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct MeltdownEvaluation {
    pub tripped: bool,
    pub single_gpu_tripped: bool,
    pub cluster_sum_tripped: bool,
    pub effective_cluster_limit_mb: u64,
    pub zdr_receipt: Option<String>,
}

pub fn evaluate_multi_gpu_meltdown(
    hub: &Arc<TelemetryHub>,
    snapshot: &MultiGpuSnapshot,
    per_gpu_limit_mb: u64,
    cluster_limit_mb: Option<u64>,
    sandbox_wipe_buffer: &mut Vec<u8>,
) -> MeltdownEvaluation {
    let active_devices = snapshot.device_count.max(1);
    let effective_cluster_limit_mb =
        cluster_limit_mb.unwrap_or_else(|| per_gpu_limit_mb.saturating_mul(active_devices as u64));

    let single_gpu_tripped = snapshot.max_single_gpu_vram_mb >= per_gpu_limit_mb;
    let cluster_sum_tripped = snapshot.total_vram_used_mb >= effective_cluster_limit_mb;
    let tripped = single_gpu_tripped || cluster_sum_tripped;

    let mut zdr_receipt = None;
    if tripped {
        let receipt = execute_zdr_purge_and_certify(hub, sandbox_wipe_buffer);
        zdr_receipt = Some(receipt);
    }

    MeltdownEvaluation {
        tripped,
        single_gpu_tripped,
        cluster_sum_tripped,
        effective_cluster_limit_mb,
        zdr_receipt,
    }
}

pub async fn spawn_multi_gpu_telemetry_collector(
    hub: Arc<TelemetryHub>,
    poll_interval_ms: u64,
    per_gpu_limit_mb: u64,
    cluster_limit_mb: Option<u64>,
) {
    let (nvml, device_count) = match Nvml::init() {
        Ok(n) => {
            let count = n.device_count().unwrap_or(0);
            (Some(n), count)
        }
        Err(e) => {
            warn!("NVML fallback to multi-GPU sandbox mode: {}", e);
            (None, 2)
        }
    };

    let mut ticker = interval(Duration::from_millis(poll_interval_ms));
    loop {
        ticker.tick().await;
        let now_ms = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .unwrap_or_default()
            .as_millis() as u64;

        let snapshot = poll_all_gpus(&nvml, device_count);
        let module_id = hub.current_module.read().unwrap().clone();
        let phase = *hub.current_phase.read().unwrap();
        let brain = *hub.current_brain.read().unwrap();

        let mut wipe_buf = vec![0xAA; 1024];
        let eval = evaluate_multi_gpu_meltdown(
            &hub,
            &snapshot,
            per_gpu_limit_mb,
            cluster_limit_mb,
            &mut wipe_buf,
        );

        if eval.tripped {
            error!("[CRITICAL] Multi-GPU VRAM Meltdown Tripped!");
            trigger_emergency_process_kill();
        }

        let frame = TelemetryFrame {
            timestamp_ms: now_ms,
            module_id,
            lifecycle_phase: if eval.tripped {
                LifecyclePhase::Governance
            } else {
                phase
            },
            compute_brain: if eval.tripped {
                ComputeBrain::Idle
            } else {
                brain
            },
            gpu_count: snapshot.device_count,
            hottest_gpu_index: snapshot.hottest_gpu_index,
            max_single_gpu_vram_mb: snapshot.max_single_gpu_vram_mb,
            vram_used_mb: snapshot.total_vram_used_mb,
            vram_total_mb: snapshot.total_vram_capacity_mb,
            vram_limit_mb: eval.effective_cluster_limit_mb,
            gpu_utilization_pct: snapshot.avg_gpu_utilization_pct,
            gpu_temp_c: snapshot.max_gpu_temp_c,
            breaker_tripped: eval.tripped,
            zdr_audit_hash: eval.zdr_receipt,
        };

        hub.push_frame(frame);
        if eval.tripped {
            info!("Meltdown closure finished; entering cooldown.");
            tokio::time::sleep(Duration::from_secs(3)).await;
        }
    }
}

pub async fn spawn_telemetry_collector(
    hub: Arc<TelemetryHub>,
    poll_interval_ms: u64,
    _legacy_gpu_index: u32,
) {
    spawn_multi_gpu_telemetry_collector(hub, poll_interval_ms, VRAM_MELTDOWN_LIMIT_MB, None).await;
}

fn poll_all_gpus(nvml: &Option<Nvml>, device_count: u32) -> MultiGpuSnapshot {
    if let Some(ref nvml_inst) = nvml {
        let mut total_used_mb = 0u64;
        let mut total_cap_mb = 0u64;
        let mut max_single_mb = 0u64;
        let mut peak_gpu_idx = 0u32;
        let mut sum_util_pct = 0u64;
        let mut max_temp_c = 0u32;
        let mut valid_devices = 0u64;

        for idx in 0..device_count {
            if let Ok(device) = nvml_inst.device_by_index(idx) {
                valid_devices += 1;
                if let Ok(mem) = device.memory_info() {
                    let used = mem.used / (1024 * 1024);
                    let cap = mem.total / (1024 * 1024);
                    total_used_mb = total_used_mb.saturating_add(used);
                    total_cap_mb = total_cap_mb.saturating_add(cap);
                    if used > max_single_mb {
                        max_single_mb = used;
                        peak_gpu_idx = idx;
                    }
                }
                if let Ok(util) = device.utilization_rates() {
                    sum_util_pct = sum_util_pct.saturating_add(util.gpu as u64);
                }
                if let Ok(temp) = device.temperature(TemperatureSensor::Gpu) {
                    if temp > max_temp_c {
                        max_temp_c = temp;
                    }
                }
            }
        }

        let avg_util = if valid_devices > 0 {
            (sum_util_pct / valid_devices) as u32
        } else {
            0
        };

        MultiGpuSnapshot {
            device_count,
            total_vram_used_mb: total_used_mb,
            total_vram_capacity_mb: total_cap_mb,
            max_single_gpu_vram_mb: max_single_mb,
            hottest_gpu_index: peak_gpu_idx,
            avg_gpu_utilization_pct: avg_util,
            max_gpu_temp_c: max_temp_c,
        }
    } else {
        MultiGpuSnapshot {
            device_count: 2,
            total_vram_used_mb: 2048,
            total_vram_capacity_mb: 131_072,
            max_single_gpu_vram_mb: 1024,
            hottest_gpu_index: 0,
            avg_gpu_utilization_pct: 14,
            max_gpu_temp_c: 43,
        }
    }
}

fn trigger_emergency_process_kill() {
    #[cfg(target_os = "windows")]
    {
        let _ = Command::new("taskkill")
            .args(["/F", "/IM", "ollama.exe", "/T"])
            .output();
    }
    #[cfg(not(target_os = "windows"))]
    {
        let _ = Command::new("pkill").args(["-9", "ollama"]).output();
    }
}
