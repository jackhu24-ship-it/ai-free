pub mod collector;
pub mod server;
pub mod zdr_governance;

use serde::{Deserialize, Serialize};
use std::collections::VecDeque;
use std::sync::{Arc, RwLock};
use tokio::sync::broadcast;

pub const VRAM_MELTDOWN_LIMIT_MB: u64 = 51_200;
pub const VRAM_WARNING_LIMIT_MB: u64 = 49_152;
pub const RING_BUFFER_CAPACITY: usize = 1_200;

#[derive(Debug, Clone, Copy, Serialize, Deserialize, PartialEq, Eq)]
#[repr(u8)]
pub enum LifecyclePhase {
    Ingress = 1,
    Staging = 2,
    Compute = 3,
    Governance = 4,
}

#[derive(Debug, Clone, Copy, Serialize, Deserialize, PartialEq, Eq)]
#[repr(u8)]
pub enum ComputeBrain {
    Idle = 0,
    RustCore = 1,
    OllamaVisionChat = 2,
    DualBrain = 3,
    FreeCloudToken = 4,
    PaidCloudToken = 5,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct TelemetryFrame {
    pub timestamp_ms: u64,
    pub module_id: String,
    pub lifecycle_phase: LifecyclePhase,
    pub compute_brain: ComputeBrain,
    pub gpu_count: u32,
    pub hottest_gpu_index: u32,
    pub max_single_gpu_vram_mb: u64,
    pub vram_used_mb: u64,
    pub vram_total_mb: u64,
    pub vram_limit_mb: u64,
    pub gpu_utilization_pct: u32,
    pub gpu_temp_c: u32,
    pub breaker_tripped: bool,
    pub zdr_audit_hash: Option<String>,
}

pub struct TelemetryHub {
    pub current_module: RwLock<String>,
    pub current_phase: RwLock<LifecyclePhase>,
    pub current_brain: RwLock<ComputeBrain>,
    pub ring_buffer: RwLock<VecDeque<TelemetryFrame>>,
    pub tx: broadcast::Sender<TelemetryFrame>,
    pub peak_vram_mb: RwLock<u64>,
}

impl TelemetryHub {
    pub fn new(initial_module: &str) -> Arc<Self> {
        let (tx, _) = broadcast::channel(256);
        Arc::new(Self {
            current_module: RwLock::new(initial_module.to_string()),
            current_phase: RwLock::new(LifecyclePhase::Ingress),
            current_brain: RwLock::new(ComputeBrain::Idle),
            ring_buffer: RwLock::new(VecDeque::with_capacity(RING_BUFFER_CAPACITY)),
            tx,
            peak_vram_mb: RwLock::new(0),
        })
    }

    pub fn transition_state(&self, module_id: &str, phase: LifecyclePhase, brain: ComputeBrain) {
        if let Ok(mut m) = self.current_module.write() {
            *m = module_id.to_string();
        }
        if let Ok(mut p) = self.current_phase.write() {
            *p = phase;
        }
        if let Ok(mut b) = self.current_brain.write() {
            *b = brain;
        }
    }

    pub fn push_frame(&self, frame: TelemetryFrame) {
        if let Ok(mut peak) = self.peak_vram_mb.write() {
            if frame.vram_used_mb > *peak {
                *peak = frame.vram_used_mb;
            }
        }
        if let Ok(mut buf) = self.ring_buffer.write() {
            if buf.len() >= RING_BUFFER_CAPACITY {
                buf.pop_front();
            }
            buf.push_back(frame.clone());
        }
        let _ = self.tx.send(frame);
    }
}
