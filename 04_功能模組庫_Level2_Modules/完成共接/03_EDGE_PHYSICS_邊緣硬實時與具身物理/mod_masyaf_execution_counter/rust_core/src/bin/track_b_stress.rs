use mod_masyaf_execution_counter::{KernelConfig, KernelError, MasyafRustKernel};
use serde::Serialize;
use std::sync::Arc;
use std::thread;
use std::time::Instant;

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

/// 確定性 LCG（避免外部 rand 依賴，確保離線可重現）
struct Lcg(u64);
impl Lcg {
    fn next_u32(&mut self) -> u32 {
        self.0 = self.0.wrapping_mul(6364136223846793005).wrapping_add(1442695040888963407);
        (self.0 >> 32) as u32
    }
    fn next_f32(&mut self, lo: f32, hi: f32) -> f32 {
        let u = (self.next_u32() as f32) / (u32::MAX as f32);
        lo + u * (hi - lo)
    }
}

#[derive(Serialize)]
struct StressReceipt {
    module_id: String,
    track: String,
    threads: usize,
    rounds_per_thread: usize,
    total_concurrent_runs: usize,
    zero_drift_passed: bool,
    physical_zeroize_all_passed: bool,
    output_sha256: String,
    canonical_audit_sha256: String,
    avg_latency_us: f64,
    fuzz_cases_total: usize,
    fuzz_cases_passed: usize,
    pitfall140_root_decouple_passed: bool,
    pitfall140_high_drop_root_speed_m_s: f32,
    pitfall140_shockwave_particles: usize,
    verdict: String,
}

fn main() {
    let json_mode = std::env::args().any(|a| a == "--json");
    let kernel = Arc::new(MasyafRustKernel::new(KernelConfig::default()));
    let (steps, joints, particles_n) = (18, 24, 256);
    let dt = 1.0_f32 / 30.0_f32;

    // ------------------------------------------------------------------
    // Track B-1: 8 執行緒 × 50 輪 = 400 次併發零漂移 & 100% 物理 Zeroize
    // ------------------------------------------------------------------
    let (g_pose, g_mat, g_pts) = build_golden(steps, joints, particles_n);
    let baseline = kernel
        .execute(steps, joints, &g_pose, &g_mat, &g_pts, dt, 12.0)
        .expect("Track B baseline failed");
    assert!(baseline.governance.physical_zeroize_verified);
    let expected_out_sha = baseline.governance.output_sha256.clone();
    let expected_audit_sha = baseline.governance.canonical_audit_sha256.clone();

    let num_threads = 8usize;
    let rounds_per_thread = 50usize;
    let t0 = Instant::now();
    let mut handles = Vec::with_capacity(num_threads);

    for _tid in 0..num_threads {
        let k = Arc::clone(&kernel);
        let p = g_pose.clone();
        let m = g_mat.clone();
        let pt = g_pts.clone();
        let exp_o = expected_out_sha.clone();
        let exp_a = expected_audit_sha.clone();

        handles.push(thread::spawn(move || -> (usize, bool, bool) {
            let mut zero_drift = true;
            let mut all_zeroize = true;
            for _r in 0..rounds_per_thread {
                let res = k
                    .execute(steps, joints, &p, &m, &pt, dt, 12.0)
                    .expect("Concurrent golden run failed");
                if res.governance.output_sha256 != exp_o
                    || res.governance.canonical_audit_sha256 != exp_a
                {
                    zero_drift = false;
                }
                if !res.governance.physical_zeroize_verified {
                    all_zeroize = false;
                }
            }
            (rounds_per_thread, zero_drift, all_zeroize)
        }));
    }

    let mut total_runs = 0usize;
    let mut zero_drift_passed = true;
    let mut all_zeroize_passed = true;
    for h in handles {
        let (cnt, zd, az) = h.join().expect("Worker thread panicked");
        total_runs += cnt;
        zero_drift_passed &= zd;
        all_zeroize_passed &= az;
    }
    let elapsed_us = t0.elapsed().as_secs_f64() * 1_000_000.0;
    let avg_latency_us = elapsed_us / (total_runs as f64);

    assert_eq!(total_runs, 400);
    assert!(zero_drift_passed, "400 次併發壓測偵測到 SHA-256 漂移！");
    assert!(all_zeroize_passed, "偵測到物理 Zeroize 驗證失敗！");

    // ------------------------------------------------------------------
    // Track B-2: 200 組確定性混沌 Fuzzing（合法極端值 + NaN/Inf + VRAM 紅線）
    // ------------------------------------------------------------------
    let mut rng = Lcg(0x5048_414E_544F_4D85);
    let fuzz_total = 200usize;
    let mut fuzz_passed = 0usize;

    for case_idx in 0..fuzz_total {
        let (mut f_pose, mut f_mat, mut f_pts) = build_golden(steps, joints, particles_n);
        let mode = case_idx % 4;
        match mode {
            0 => {
                // 極端混沌姿態尖峰 + 合法 VRAM
                for v in f_pose.iter_mut() {
                    *v += rng.next_f32(-30.0, 30.0);
                }
                let r = kernel.execute(steps, joints, &f_pose, &f_mat, &f_pts, dt, 24.5);
                if let Ok(out) = r {
                    if out.governance.physical_zeroize_verified
                        && out.pose.iter().all(|x| x.is_finite())
                        && out.particles.iter().all(|x| x.is_finite())
                    {
                        fuzz_passed += 1;
                    }
                }
            }
            1 => {
                // NaN / Inf 毒物注入 -> 必須攔截 IngressValidation
                let target = (rng.next_u32() as usize) % f_pose.len();
                f_pose[target] = if case_idx % 2 == 0 { f32::NAN } else { f32::INFINITY };
                if matches!(
                    kernel.execute(steps, joints, &f_pose, &f_mat, &f_pts, dt, 10.0),
                    Err(KernelError::IngressValidation(_))
                ) {
                    fuzz_passed += 1;
                }
            }
            2 => {
                // VRAM 超 50.0 GB 紅線 -> 必須觸發 VramCircuitBreaker
                let bad_vram = 50.0 + rng.next_f32(0.01, 20.0) as f64;
                if matches!(
                    kernel.execute(steps, joints, &f_pose, &f_mat, &f_pts, dt, bad_vram),
                    Err(KernelError::VramCircuitBreaker { .. })
                ) {
                    fuzz_passed += 1;
                }
            }
            _ => {
                // 極小 dt 與隨機材質/粒子值 -> 不可 NaN/panic 且 100% Zeroize
                for m in f_mat.iter_mut() {
                    *m = rng.next_f32(-2.0, 3.0);
                }
                for p in f_pts.iter_mut() {
                    *p = rng.next_f32(-5.0, 5.0);
                }
                let tiny_dt = rng.next_f32(1e-4, 0.05);
                let r = kernel.execute(steps, joints, &f_pose, &f_mat, &f_pts, tiny_dt, 49.9);
                if let Ok(out) = r {
                    if out.governance.physical_zeroize_verified
                        && out.pose.iter().all(|x| x.is_finite())
                        && out.material.iter().all(|x| x.is_finite())
                        && out.particles.iter().all(|x| x.is_finite())
                    {
                        fuzz_passed += 1;
                    }
                }
            }
        }
    }
    assert_eq!(fuzz_passed, fuzz_total, "混沌 Fuzzing 未達 100% 通過");

    // ------------------------------------------------------------------
    // Track B-3: PITFALL-140 專項回歸（Root 高空高速墜落 19.5 m/s 不被關節 12.5 阻尼截斷）
    // ------------------------------------------------------------------
    let (mut drop_pose, d_mat, d_pts) = build_golden(steps, joints, particles_n);
    // 模擬自高空 y=0.65m -> y=0.0m（vy = 19.5 m/s > max_angular_velocity=12.5），同時 j=5 注入尖峰
    drop_pose[(13 * joints) * 3 + 1] = 0.65;
    drop_pose[(14 * joints) * 3 + 1] = 0.0;
    let j5_cur = (9 * joints + 5) * 3;
    let j5_prev = (8 * joints + 5) * 3;
    drop_pose[j5_cur] += 50.0;

    let drop_res = kernel
        .execute(steps, joints, &drop_pose, &d_mat, &d_pts, dt, 12.0)
        .expect("PITFALL-140 decouple test failed");
    let j5_disp = ((drop_res.pose[j5_cur] - drop_res.pose[j5_prev]).powi(2)
        + (drop_res.pose[j5_cur + 1] - drop_res.pose[j5_prev + 1]).powi(2)
        + (drop_res.pose[j5_cur + 2] - drop_res.pose[j5_prev + 2]).powi(2))
    .sqrt();
    let root_y_land = drop_res.pose[(14 * joints) * 3 + 1];
    let pitfall140_ok = root_y_land <= 0.05
        && drop_res.telemetry.max_observed_root_speed_m_s >= 18.0
        && drop_res.telemetry.shockwave_affected_particles == particles_n
        && j5_disp <= 12.5 * dt + 1e-3
        && drop_res.governance.physical_zeroize_verified;
    assert!(pitfall140_ok, "PITFALL-140 Root/關節解耦專項回歸失敗");

    let receipt = StressReceipt {
        module_id: "PG-MOD-85-MASYAF-EXECUTION-COUNTER".to_string(),
        track: "TRACK_B_CONCURRENT_AND_FUZZ".to_string(),
        threads: num_threads,
        rounds_per_thread,
        total_concurrent_runs: total_runs,
        zero_drift_passed,
        physical_zeroize_all_passed: all_zeroize_passed,
        output_sha256: expected_out_sha,
        canonical_audit_sha256: expected_audit_sha,
        avg_latency_us: (avg_latency_us * 100.0).round() / 100.0,
        fuzz_cases_total: fuzz_total,
        fuzz_cases_passed: fuzz_passed,
        pitfall140_root_decouple_passed: pitfall140_ok,
        pitfall140_high_drop_root_speed_m_s: drop_res.telemetry.max_observed_root_speed_m_s,
        pitfall140_shockwave_particles: drop_res.telemetry.shockwave_affected_particles,
        verdict: "ALL_PASS".to_string(),
    };

    if json_mode {
        println!("{}", serde_json::to_string_pretty(&receipt).unwrap());
    } else {
        println!("============================================================");
        println!("PHANToM Grid :: PG-MOD-85 Track B Concurrent & Fuzz Stress");
        println!("============================================================");
        println!("[PASS] Track B-1: 8 threads x 50 rounds = 400/400 zero-drift SHA256 (avg {:.2} us/run)", receipt.avg_latency_us);
        println!("       Output SHA256: {}", receipt.output_sha256);
        println!("       Audit  SHA256: {}", receipt.canonical_audit_sha256);
        println!("[PASS] Track B-2: Deterministic Chaos Fuzzing {}/{} PASS (100% Zeroize)", receipt.fuzz_cases_passed, receipt.fuzz_cases_total);
        println!("[PASS] Track B-3: PITFALL-140 Root/Joint Decouple PASS (root_speed={:.2} m/s, shockwave={} particles)", receipt.pitfall140_high_drop_root_speed_m_s, receipt.pitfall140_shockwave_particles);
    }
}
