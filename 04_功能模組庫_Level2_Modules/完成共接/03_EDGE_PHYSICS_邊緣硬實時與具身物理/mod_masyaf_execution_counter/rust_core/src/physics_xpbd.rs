use zeroize::{Zeroize, ZeroizeOnDrop};

#[derive(Debug, Clone)]
pub struct XpbdPhysicsConfig {
    pub rope_nodes: usize,
    pub rope_segment_length: f32,
    pub rope_compliance: f32,       // 柔度 alpha (越小越剛硬)
    pub xpbd_substeps: usize,
    pub gravity: f32,
    pub shockwave_radius: f32,      // 落地衝擊波影響半徑 (m)
    pub shockwave_impulse: f32,     // 落地雪塵爆發推力
    pub landing_vel_threshold: f32, // 觸發衝擊波之最低向下速度 (m/s)
}

impl Default for XpbdPhysicsConfig {
    fn default() -> Self {
        Self {
            rope_nodes: 12,
            rope_segment_length: 0.35,
            rope_compliance: 1e-5,
            xpbd_substeps: 4,
            gravity: 9.81,
            shockwave_radius: 3.5,
            shockwave_impulse: 4.2,
            landing_vel_threshold: 2.5,
        }
    }
}

/// XPBD 繩索狀態容器（離開作用域自動執行物理級記憶體覆寫清零）
#[derive(Zeroize, ZeroizeOnDrop)]
pub struct RopeState {
    pub pos: Vec<f32>,      // [rope_nodes * 3]
    pub prev_pos: Vec<f32>, // [rope_nodes * 3]
    pub inv_mass: Vec<f32>, // [rope_nodes], 0.0 表示固定錨點
}

impl RopeState {
    pub fn new_vertical(anchor: [f32; 3], nodes: usize, seg_len: f32) -> Self {
        let mut pos = vec![0.0_f32; nodes * 3];
        let mut inv_mass = vec![1.0_f32; nodes];
        inv_mass[0] = 0.0; // 頂端處刑架錨點鎖死

        for i in 0..nodes {
            pos[i * 3] = anchor[0];
            pos[i * 3 + 1] = anchor[1] - (i as f32) * seg_len;
            pos[i * 3 + 2] = anchor[2];
        }
        let prev_pos = pos.clone();
        Self { pos, prev_pos, inv_mass }
    }
}

/// 執行單幀 XPBD 繩索張力求解，回傳投影收斂後的殘差最大張力誤差 (m)
pub fn step_xpbd_rope(
    rope: &mut RopeState,
    tail_target: [f32; 3],
    cfg: &XpbdPhysicsConfig,
    dt: f32,
) -> f32 {
    let n = cfg.rope_nodes;
    let sub_dt = (dt / cfg.xpbd_substeps.max(1) as f32).max(1e-5);
    let alpha_tilde = cfg.rope_compliance / (sub_dt * sub_dt);

    for _ in 0..cfg.xpbd_substeps {
        // 1. 預測位置（Verlet 積分 + 重力）
        for i in 1..n {
            let idx = i * 3;
            let vx = (rope.pos[idx] - rope.prev_pos[idx]) * 0.992;
            let vy = (rope.pos[idx + 1] - rope.prev_pos[idx + 1]) * 0.992;
            let vz = (rope.pos[idx + 2] - rope.prev_pos[idx + 2]) * 0.992;

            rope.prev_pos[idx] = rope.pos[idx];
            rope.prev_pos[idx + 1] = rope.pos[idx + 1];
            rope.prev_pos[idx + 2] = rope.pos[idx + 2];

            rope.pos[idx] += vx;
            rope.pos[idx + 1] += vy - cfg.gravity * sub_dt * sub_dt;
            rope.pos[idx + 2] += vz;
        }

        // 末端節點受角色牽引（柔耦合）
        let last = (n - 1) * 3;
        rope.pos[last] = rope.pos[last] * 0.5 + tail_target[0] * 0.5;
        rope.pos[last + 1] = rope.pos[last + 1] * 0.5 + tail_target[1] * 0.5;
        rope.pos[last + 2] = rope.pos[last + 2] * 0.5 + tail_target[2] * 0.5;

        // 2. XPBD 距離約束投影 (多輪迭代消除伸長誤差)
        for _iter in 0..2 {
            for i in 0..(n - 1) {
                let a = i * 3;
                let b = (i + 1) * 3;
                let w1 = rope.inv_mass[i];
                let w2 = rope.inv_mass[i + 1];
                let w_sum = w1 + w2;
                if w_sum <= 0.0 {
                    continue;
                }

                let dx = rope.pos[b] - rope.pos[a];
                let dy = rope.pos[b + 1] - rope.pos[a + 1];
                let dz = rope.pos[b + 2] - rope.pos[a + 2];
                let dist = (dx * dx + dy * dy + dz * dz).sqrt().max(1e-6);
                let c = dist - cfg.rope_segment_length;

                let lambda = -c / (w_sum + alpha_tilde);
                let nx = dx / dist;
                let ny = dy / dist;
                let nz = dz / dist;

                rope.pos[a] -= w1 * lambda * nx;
                rope.pos[a + 1] -= w1 * lambda * ny;
                rope.pos[a + 2] -= w1 * lambda * nz;

                rope.pos[b] += w2 * lambda * nx;
                rope.pos[b + 1] += w2 * lambda * ny;
                rope.pos[b + 2] += w2 * lambda * nz;
            }
        }
    }

    // 計算收斂後各繩段與標準長度之間的真實殘差
    let mut post_stretch_error: f32 = 0.0;
    for i in 0..(n - 1) {
        let a = i * 3;
        let b = (i + 1) * 3;
        let dx = rope.pos[b] - rope.pos[a];
        let dy = rope.pos[b + 1] - rope.pos[a + 1];
        let dz = rope.pos[b + 2] - rope.pos[a + 2];
        let dist = (dx * dx + dy * dy + dz * dz).sqrt();
        let err = (dist - cfg.rope_segment_length).abs();
        post_stretch_error = post_stretch_error.max(err);
    }
    post_stretch_error
}

/// 落地衝擊波雪塵擴散模型：回傳受衝擊波激發的粒子數
pub fn apply_landing_shockwave(
    particles: &mut [f32],
    impact_origin: [f32; 3],
    impact_speed_down: f32,
    cfg: &XpbdPhysicsConfig,
) -> usize {
    if impact_speed_down < cfg.landing_vel_threshold {
        return 0;
    }

    let intensity = (impact_speed_down / cfg.landing_vel_threshold).min(3.0) * cfg.shockwave_impulse;
    let r_max = cfg.shockwave_radius.max(1e-3);
    let mut affected_count = 0usize;

    for p in particles.chunks_exact_mut(6) {
        let dx = p[0] - impact_origin[0];
        let dz = p[2] - impact_origin[2];
        let radial_dist = (dx * dx + dz * dz).sqrt();

        if radial_dist <= r_max {
            let decay = (-radial_dist / (r_max * 0.5)).exp();
            let inv_r = 1.0 / radial_dist.max(1e-4);
            // 徑向水平擴散 + 垂直捲揚雪塵
            p[3] += dx * inv_r * intensity * decay;
            p[4] += intensity * 0.65 * decay;
            p[5] += dz * inv_r * intensity * decay;
            affected_count += 1;
        }
    }
    affected_count
}
