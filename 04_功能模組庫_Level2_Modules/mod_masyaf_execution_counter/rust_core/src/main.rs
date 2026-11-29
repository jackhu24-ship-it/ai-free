use mod_masyaf_execution_counter::{KernelConfig, KernelError, MasyafRustKernel};

fn build_golden(steps: usize, joints: usize, particles_n: usize) -> (Vec<f32>, Vec<f32>, Vec<f32>) {
    let mut pose = vec![0.0_f32; steps * joints * 3];
    for t in 0..steps {
        let phase = (t as f32 / steps as f32 * std::f32::consts::PI).sin() * 0.25;
        for j in 0..joints {
            let idx = (t * joints + j) * 3;
            pose[idx] = phase;
            pose[idx + 1] = phase * 0.5;
            pose[idx + 2] = 0.02;
        }
    }
    let material = vec![0.6_f32; 16 * 3];
    let particles = vec![0.1_f32; particles_n * 6];
    (pose, material, particles)
}

fn main() {
    let kernel = MasyafRustKernel::new(KernelConfig::default());
    let (steps, joints) = (18, 24);
    let dt = 1.0 / 30.0;

    println!("============================================================");
    println!("PHANToM Grid :: mod_masyaf_execution_counter Rust Core");
    println!("============================================================");

    // Task 1: Golden Benchmark + 3-Pass 物理級 Zeroize 驗證
    let (pose, mat, pts) = build_golden(steps, joints, 256);
    let res = kernel.execute(steps, joints, &pose, &mat, &pts, dt, 12.0).expect("Task 1 failed");
    assert!(res.governance.physical_zeroize_verified);
    assert_eq!(res.governance.output_sha256.len(), 64);
    assert!(res.telemetry.damping_triggered_count >= 2);
    println!("[PASS] Rust Task 1: Golden Benchmark & 3-Pass Physical Zeroize");
    println!("       Output SHA256: {}", res.governance.output_sha256);
    println!("       Canonical Audit: {}", res.governance.canonical_audit_sha256);

    // Task 2: Chaos Pose Spike 1.35x Damping
    let (mut spike_pose, mat2, pts2) = build_golden(steps, joints, 256);
    let spike_idx = (9 * joints + 5) * 3;
    spike_pose[spike_idx] += 50.0;
    let res2 = kernel.execute(steps, joints, &spike_pose, &mat2, &pts2, dt, 12.0).expect("Task 2 failed");
    let prev_idx = (8 * joints + 5) * 3;
    let dx = res2.pose[spike_idx] - res2.pose[prev_idx];
    let dy = res2.pose[spike_idx + 1] - res2.pose[prev_idx + 1];
    let dz = res2.pose[spike_idx + 2] - res2.pose[prev_idx + 2];
    let disp = (dx * dx + dy * dy + dz * dz).sqrt();
    assert!(disp <= 12.5 * dt + 1e-3);
    println!("[PASS] Rust Task 2: Chaos Pose Spike 1.35x Damping Verified (disp={:.4} <= max_disp={:.4})", disp, 12.5 * dt);

    // Task 3: NaN / Inf 攔截
    let (mut nan_pose, mat3, pts3) = build_golden(steps, joints, 256);
    nan_pose[10] = f32::NAN;
    let err3 = kernel.execute(steps, joints, &nan_pose, &mat3, &pts3, dt, 12.0);
    assert!(matches!(err3, Err(KernelError::IngressValidation(_))));
    println!("[PASS] Rust Task 3: NaN / Inf Numeric Anomaly Ingress Interception");

    // Task 4: 50.0 GB VRAM 紅線熔斷
    let (pose4, mat4, pts4) = build_golden(steps, joints, 256);
    let err4 = kernel.execute(steps, joints, &pose4, &mat4, &pts4, dt, 50.12);
    assert!(matches!(err4, Err(KernelError::VramCircuitBreaker { .. })));
    println!("[PASS] Rust Task 4: 50.0 GB VRAM Redline Circuit Breaker Tripped");

    // Task 5: XPBD 繩索張力收斂 + 落地雪塵衝擊波驗證
    let (mut land_pose, mat5, pts5) = build_golden(steps, joints, 256);
    // 模擬自空中真實下墜降落至地面 (第 13 步 y=0.35m -> 第 14 步 y=0.0m，向下速度 10.5 m/s，既觸發衝擊波又符合角速度物理約束)
    land_pose[(13 * joints) * 3 + 1] = 0.35;
    land_pose[(14 * joints) * 3 + 1] = 0.0;
    let res5 = kernel.execute(steps, joints, &land_pose, &mat5, &pts5, dt, 12.0).expect("Task 5 failed");
    assert!(res5.telemetry.xpbd_max_stretch_error_m < 0.5, "XPBD 繩索張力發散");
    assert!(res5.telemetry.shockwave_affected_particles > 0, "落地雪塵衝擊波未觸發");
    println!(
        "[PASS] Rust Task 5: XPBD Rope (err={:.4}m) & Shockwave ({} particles affected)",
        res5.telemetry.xpbd_max_stretch_error_m,
        res5.telemetry.shockwave_affected_particles
    );

    println!("\n[ ALL 5 RUST TASKS PASSED - XPBD & SHOCKWAVE PRODUCTION READY ]");
}
