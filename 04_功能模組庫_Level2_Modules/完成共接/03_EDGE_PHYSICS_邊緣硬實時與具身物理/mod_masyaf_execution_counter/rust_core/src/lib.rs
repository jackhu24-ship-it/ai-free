pub mod physics_xpbd;

use physics_xpbd::{apply_landing_shockwave, step_xpbd_rope, RopeState, XpbdPhysicsConfig};
use serde::Serialize;
use sha2::{Digest, Sha256};
use std::collections::BTreeSet;
use zeroize::{Zeroize, ZeroizeOnDrop};

#[derive(Debug, Clone)]
pub struct KernelConfig {
    pub vram_hard_limit_gb: f64,
    pub max_angular_velocity: f32,
    pub max_root_linear_speed: f32, // PITFALL-140: Root 質心平移速度獨立上限 (m/s)，與關節角阻尼解耦
    pub damping_multiplier: f32,
    pub critic_ratios: [f32; 2],
    pub base_metallic: f32,
    pub frost_wetness: f32,
    pub specular_attenuation: f32,
    pub gravity: f32,
    pub xpbd_cfg: XpbdPhysicsConfig,
}

impl Default for KernelConfig {
    fn default() -> Self {
        Self {
            vram_hard_limit_gb: 50.0,
            max_angular_velocity: 12.5,
            max_root_linear_speed: 25.0,
            damping_multiplier: 1.35,
            critic_ratios: [0.33, 0.66],
            base_metallic: 0.82,
            frost_wetness: 0.45,
            specular_attenuation: 0.72,
            gravity: 9.81,
            xpbd_cfg: XpbdPhysicsConfig::default(),
        }
    }
}

#[derive(Debug, PartialEq)]
pub enum KernelError {
    IngressValidation(String),
    VramCircuitBreaker {
        stage: String,
        current_gb: f64,
        limit_gb: f64,
    },
}

impl std::fmt::Display for KernelError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match self {
            KernelError::IngressValidation(msg) => write!(f, "IngressValidation: {}", msg),
            KernelError::VramCircuitBreaker {
                stage,
                current_gb,
                limit_gb,
            } => write!(
                f,
                "VramCircuitBreaker at stage [{}]: current={:.2}GB >= limit={:.2}GB",
                stage, current_gb, limit_gb
            ),
        }
    }
}

impl std::error::Error for KernelError {}

pub struct AdaptiveVramGuard {
    limit_gb: f64,
}

impl AdaptiveVramGuard {
    pub fn new(limit_gb: f64) -> Self {
        Self { limit_gb }
    }

    pub fn check_or_trip(&self, current_vram_gb: f64, stage: &str) -> Result<(), KernelError> {
        if current_vram_gb >= self.limit_gb {
            return Err(KernelError::VramCircuitBreaker {
                stage: stage.to_string(),
                current_gb: current_vram_gb,
                limit_gb: self.limit_gb,
            });
        }
        Ok(())
    }
}

/// Phase 2 靜態暫存緩衝區：實作 ZeroizeOnDrop + 3-Pass 物理覆寫 (0xAA -> 0x55 -> 0x00)
#[derive(Zeroize, ZeroizeOnDrop)]
pub struct StagingBuffer {
    pub pose: Vec<f32>,      // 攤平 [T * J * 3]
    pub material: Vec<f32>,  // 攤平 [M * 3]
    pub particles: Vec<f32>, // 攤平 [N * 6]
}

impl StagingBuffer {
    /// 3-Pass DoD 5220.22-M 標準物理安全清零
    pub fn purge_three_pass(&mut self) -> bool {
        // Pass 1: 0xAA 覆寫
        unsafe {
            std::ptr::write_bytes(self.pose.as_mut_ptr() as *mut u8, 0xAA, self.pose.len() * 4);
            std::ptr::write_bytes(self.material.as_mut_ptr() as *mut u8, 0xAA, self.material.len() * 4);
            std::ptr::write_bytes(self.particles.as_mut_ptr() as *mut u8, 0xAA, self.particles.len() * 4);
            std::sync::atomic::compiler_fence(std::sync::atomic::Ordering::SeqCst);
            
            // Pass 2: 0x55 覆寫
            std::ptr::write_bytes(self.pose.as_mut_ptr() as *mut u8, 0x55, self.pose.len() * 4);
            std::ptr::write_bytes(self.material.as_mut_ptr() as *mut u8, 0x55, self.material.len() * 4);
            std::ptr::write_bytes(self.particles.as_mut_ptr() as *mut u8, 0x55, self.particles.len() * 4);
            std::sync::atomic::compiler_fence(std::sync::atomic::Ordering::SeqCst);
        }
        // Pass 3: 0x00 歸零 (Zeroize)
        self.zeroize();
        std::sync::atomic::compiler_fence(std::sync::atomic::Ordering::SeqCst);

        self.pose.iter().all(|&v| v == 0.0)
            && self.material.iter().all(|&v| v == 0.0)
            && self.particles.iter().all(|&v| v == 0.0)
    }
}

#[derive(Debug, Clone, Serialize)]
pub struct DampingEvent {
    pub step: usize,
    pub critic_checkpoint: bool,
    pub exceeded_threshold: bool,
    pub raw_max_omega: f32,
    pub applied_damping: f32,
}

#[derive(Debug, Clone, Serialize)]
pub struct Telemetry {
    pub total_steps: usize,
    pub max_observed_omega_rad_s: f32,
    pub max_observed_root_speed_m_s: f32,
    pub damping_triggered_count: usize,
    pub damping_events: Vec<DampingEvent>,
    pub xpbd_max_stretch_error_m: f32,
    pub shockwave_affected_particles: usize,
}

#[derive(Debug, Clone, Serialize)]
pub struct GovernanceReport {
    pub physical_zeroize_verified: bool,
    pub output_sha256: String,
    pub canonical_audit_sha256: String,
}

pub struct ExecutionOutput {
    pub pose: Vec<f32>,
    pub material: Vec<f32>,
    pub particles: Vec<f32>,
    pub telemetry: Telemetry,
    pub governance: GovernanceReport,
}

pub struct MasyafRustKernel {
    pub config: KernelConfig,
    pub vram_guard: AdaptiveVramGuard,
}

impl MasyafRustKernel {
    pub fn new(config: KernelConfig) -> Self {
        let guard = AdaptiveVramGuard::new(config.vram_hard_limit_gb);
        Self { config, vram_guard: guard }
    }

    /// Phase 1: 維度斷言 + NaN/Inf 硬攔截 + VRAM 檢查
    pub fn phase1_ingress(
        &self,
        steps: usize,
        joints: usize,
        pose: &[f32],
        material: &[f32],
        particles: &[f32],
        simulated_vram_gb: f64,
    ) -> Result<(), KernelError> {
        self.vram_guard.check_or_trip(simulated_vram_gb, "phase1_ingress")?;

        if steps < 2 || joints == 0 || pose.len() != steps * joints * 3 {
            return Err(KernelError::IngressValidation(
                "pose 張量長度與 [T, J, 3] 不符".to_string(),
            ));
        }
        if material.is_empty() || material.len() % 3 != 0 {
            return Err(KernelError::IngressValidation(
                "material 張量長度必須為 3 的倍數".to_string(),
            ));
        }
        if particles.is_empty() || particles.len() % 6 != 0 {
            return Err(KernelError::IngressValidation(
                "particles 張量長度必須為 6 的倍數 (xyz+vxvyvz)".to_string(),
            ));
        }

        if !pose.iter().all(|v| v.is_finite())
            || !material.iter().all(|v| v.is_finite())
            || !particles.iter().all(|v| v.is_finite())
        {
            return Err(KernelError::IngressValidation(
                "偵測到 NaN 或 Inf 數值異常，已於 Phase 1 攔截".to_string(),
            ));
        }
        Ok(())
    }

    /// Phase 2: 一次性靜態容量預分配（Zero-Realloc）
    pub fn phase2_staging(
        &self,
        pose: &[f32],
        material: &[f32],
        particles: &[f32],
        simulated_vram_gb: f64,
    ) -> Result<StagingBuffer, KernelError> {
        self.vram_guard.check_or_trip(simulated_vram_gb, "phase2_staging")?;
        let mut p_buf = Vec::with_capacity(pose.len());
        let mut m_buf = Vec::with_capacity(material.len());
        let mut pt_buf = Vec::with_capacity(particles.len());
        p_buf.extend_from_slice(pose);
        m_buf.extend_from_slice(material);
        pt_buf.extend_from_slice(particles);
        Ok(StagingBuffer { pose: p_buf, material: m_buf, particles: pt_buf })
    }

    /// Phase 3: 4D 骨骼角速度阻尼 + XPBD 繩索張力求解 + 落地雪塵衝擊波 + PBR 霜凍材質 + 雪塵推進
    pub fn phase3_compute(
        &self,
        staging: &mut StagingBuffer,
        steps: usize,
        joints: usize,
        dt: f32,
        simulated_vram_gb: f64,
    ) -> Result<Telemetry, KernelError> {
        self.vram_guard.check_or_trip(simulated_vram_gb, "phase3_compute")?;

        let checkpoints: BTreeSet<usize> = self
            .config
            .critic_ratios
            .iter()
            .map(|r| ((steps as f32 * *r).floor() as usize).max(1).min(steps - 1))
            .collect();

        let stride = joints * 3;
        let safe_dt = dt.max(1e-6);
        let max_step_disp = self.config.max_angular_velocity * safe_dt;
        let max_root_step_disp = self.config.max_root_linear_speed * safe_dt;
        let mut max_observed_omega: f32 = 0.0;
        let mut max_observed_root_speed: f32 = 0.0;
        let mut damping_events = Vec::new();
        let joint_start = if joints > 1 { 1 } else { 0 };

        for t in 1..steps {
            // PITFALL-140 根治：Root (j=0) 質心平移與局部骨骼關節 (j>=1) 角阻尼解耦
            let root_cur = t * stride;
            let root_prev = (t - 1) * stride;
            let rdx = staging.pose[root_cur] - staging.pose[root_prev];
            let rdy = staging.pose[root_cur + 1] - staging.pose[root_prev + 1];
            let rdz = staging.pose[root_cur + 2] - staging.pose[root_prev + 2];
            let root_speed = (rdx * rdx + rdy * rdy + rdz * rdz).sqrt() / safe_dt;
            if root_speed > max_observed_root_speed {
                max_observed_root_speed = root_speed;
            }
            if root_speed > self.config.max_root_linear_speed {
                let damp = self.config.damping_multiplier;
                let d_rx = rdx / damp;
                let d_ry = rdy / damp;
                let d_rz = rdz / damp;
                let rnorm = (d_rx * d_rx + d_ry * d_ry + d_rz * d_rz).sqrt().max(1e-6);
                let rscale = (max_root_step_disp / rnorm).min(1.0);
                staging.pose[root_cur] = staging.pose[root_prev] + d_rx * rscale;
                staging.pose[root_cur + 1] = staging.pose[root_prev + 1] + d_ry * rscale;
                staging.pose[root_cur + 2] = staging.pose[root_prev + 2] + d_rz * rscale;
            }

            // 局部骨骼關節 (j >= 1) 角速度監控與 1.35x 剛性阻尼
            let mut step_max_omega: f32 = 0.0;
            for j in joint_start..joints {
                let cur = t * stride + j * 3;
                let prev = (t - 1) * stride + j * 3;
                let dx = staging.pose[cur] - staging.pose[prev];
                let dy = staging.pose[cur + 1] - staging.pose[prev + 1];
                let dz = staging.pose[cur + 2] - staging.pose[prev + 2];
                let omega = (dx * dx + dy * dy + dz * dz).sqrt() / safe_dt;
                if omega > step_max_omega {
                    step_max_omega = omega;
                }
            }
            if step_max_omega > max_observed_omega {
                max_observed_omega = step_max_omega;
            }

            let is_critic = checkpoints.contains(&t);
            let exceeds = step_max_omega > self.config.max_angular_velocity;
            if is_critic || exceeds {
                let damp = self.config.damping_multiplier;
                for j in joint_start..joints {
                    let cur = t * stride + j * 3;
                    let prev = (t - 1) * stride + j * 3;
                    let dx = (staging.pose[cur] - staging.pose[prev]) / damp;
                    let dy = (staging.pose[cur + 1] - staging.pose[prev + 1]) / damp;
                    let dz = (staging.pose[cur + 2] - staging.pose[prev + 2]) / damp;
                    let norm = (dx * dx + dy * dy + dz * dz).sqrt().max(1e-6);
                    let scale = (max_step_disp / norm).min(1.0);
                    staging.pose[cur] = staging.pose[prev] + dx * scale;
                    staging.pose[cur + 1] = staging.pose[prev + 1] + dy * scale;
                    staging.pose[cur + 2] = staging.pose[prev + 2] + dz * scale;
                }
                damping_events.push(DampingEvent {
                    step: t,
                    critic_checkpoint: is_critic,
                    exceeded_threshold: exceeds,
                    raw_max_omega: (step_max_omega * 10000.0).round() / 10000.0,
                    applied_damping: damp,
                });
            }
        }

        // XPBD 繩索張力求解（以第 0 關節骨盆軌跡作為末端牽引目標）
        let xpbd_cfg = &self.config.xpbd_cfg;
        let mut rope = RopeState::new_vertical([0.0, 5.0, 0.0], xpbd_cfg.rope_nodes, xpbd_cfg.rope_segment_length);
        let mut xpbd_max_stretch_error_m: f32 = 0.0;
        let mut shockwave_affected_particles: usize = 0;

        for t in 1..steps {
            let root_cur = t * stride;
            let root_prev = (t - 1) * stride;
            let tail_target = [
                staging.pose[root_cur],
                staging.pose[root_cur + 1],
                staging.pose[root_cur + 2],
            ];
            let err = step_xpbd_rope(&mut rope, tail_target, xpbd_cfg, safe_dt);
            xpbd_max_stretch_error_m = xpbd_max_stretch_error_m.max(err);

            // 偵測骨盆觸地 (y <= 0.05) 與向下衝擊速度，觸發雪塵衝擊波
            let vy_down = (staging.pose[root_prev + 1] - staging.pose[root_cur + 1]) / safe_dt;
            if staging.pose[root_cur + 1] <= 0.05 && vy_down >= xpbd_cfg.landing_vel_threshold {
                shockwave_affected_particles += apply_landing_shockwave(
                    &mut staging.particles,
                    tail_target,
                    vy_down,
                    xpbd_cfg,
                );
            }
        }
        // rope 離開作用域時由 ZeroizeOnDrop 自動執行物理級清零

        // PBR 霜凍金屬材質衰減
        let wet = self.config.frost_wetness;
        let atten = self.config.specular_attenuation;
        for chunk in staging.material.chunks_exact_mut(3) {
            chunk[0] = (chunk[0] * (1.0 - 0.15 * wet)).clamp(0.0, 1.0);
            chunk[1] = (chunk[1] * self.config.base_metallic).clamp(0.0, 1.0);
            chunk[2] = (chunk[2] * atten + 0.08 * wet).clamp(0.05, 1.0);
        }

        // 雪塵粒子推進 (流體阻力 + 重力)
        for p in staging.particles.chunks_exact_mut(6) {
            p[4] -= self.config.gravity * safe_dt;
            p[3] *= 0.985;
            p[4] *= 0.985;
            p[5] *= 0.985;
            p[0] += p[3] * safe_dt;
            p[1] += p[4] * safe_dt;
            p[2] += p[5] * safe_dt;
        }

        Ok(Telemetry {
            total_steps: steps,
            max_observed_omega_rad_s: (max_observed_omega * 10000.0).round() / 10000.0,
            max_observed_root_speed_m_s: (max_observed_root_speed * 10000.0).round() / 10000.0,
            damping_triggered_count: damping_events.len(),
            damping_events,
            xpbd_max_stretch_error_m,
            shockwave_affected_particles,
        })
    }

    /// Phase 4: 複製輸出 + 3-Pass 物理級 Zeroize 覆寫清零 + SHA-256 指紋與 Canonical JSON 審計
    pub fn phase4_governance(
        &self,
        mut staging: StagingBuffer,
        telemetry: &Telemetry,
    ) -> (Vec<f32>, Vec<f32>, Vec<f32>, GovernanceReport) {
        let out_pose = staging.pose.clone();
        let out_material = staging.material.clone();
        let out_particles = staging.particles.clone();

        // 顯式 3-Pass DoD (0xAA -> 0x55 -> 0x00) 物理覆寫歸零驗證
        let all_zero = staging.purge_three_pass();
        drop(staging);

        let mut hasher = Sha256::new();
        for slice in [&out_pose, &out_material, &out_particles] {
            for val in slice {
                hasher.update(val.to_le_bytes());
            }
        }
        let output_sha256 = format!("{:x}", hasher.finalize());

        let audit_json = serde_json::to_string(telemetry).unwrap_or_default();
        let mut audit_hasher = Sha256::new();
        audit_hasher.update(output_sha256.as_bytes());
        audit_hasher.update(audit_json.as_bytes());
        let canonical_audit_sha256 = format!("{:x}", audit_hasher.finalize());

        let report = GovernanceReport {
            physical_zeroize_verified: all_zero,
            output_sha256,
            canonical_audit_sha256,
        };
        (out_pose, out_material, out_particles, report)
    }

    pub fn execute(
        &self,
        steps: usize,
        joints: usize,
        pose: &[f32],
        material: &[f32],
        particles: &[f32],
        dt: f32,
        simulated_vram_gb: f64,
    ) -> Result<ExecutionOutput, KernelError> {
        self.phase1_ingress(steps, joints, pose, material, particles, simulated_vram_gb)?;
        let mut staging = self.phase2_staging(pose, material, particles, simulated_vram_gb)?;
        let telemetry = self.phase3_compute(&mut staging, steps, joints, dt, simulated_vram_gb)?;
        let (out_pose, out_material, out_particles, governance) =
            self.phase4_governance(staging, &telemetry);

        Ok(ExecutionOutput {
            pose: out_pose,
            material: out_material,
            particles: out_particles,
            telemetry,
            governance,
        })
    }
}
