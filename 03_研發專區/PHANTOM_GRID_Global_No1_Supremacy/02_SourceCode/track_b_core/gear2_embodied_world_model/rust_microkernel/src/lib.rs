//! 四元數姿態積分微內核（f32，C ABI）。
//! 一個「控制步」= 對 n 個關節各做：q += 0.5*dt*(q ⊗ (0,ω))，再正規化。
//! 注意：此為純 Rust 標量實作，未手寫 AVX2；是否自動向量化由編譯器決定。
use std::time::Instant;

#[inline(always)]
fn step_one(q: &mut [f32], w: &[f32], dt: f32) {
    let (qw, qx, qy, qz) = (q[0], q[1], q[2], q[3]);
    let (wx, wy, wz) = (w[0], w[1], w[2]);
    let h = 0.5 * dt;
    let dw = -qx * wx - qy * wy - qz * wz;
    let dx = qw * wx + qy * wz - qz * wy;
    let dy = qw * wy + qz * wx - qx * wz;
    let dz = qw * wz + qx * wy - qy * wx;
    let (nw, nx, ny, nz) = (qw + h * dw, qx + h * dx, qy + h * dy, qz + h * dz);
    let n2 = nw * nw + nx * nx + ny * ny + nz * nz;
    // 退化輸入（NaN/0/inf）：重置為單位四元數，確保輸出恆為單位長度
    if !(n2.is_finite()) || n2 < 1e-12 {
        q[0] = 1.0; q[1] = 0.0; q[2] = 0.0; q[3] = 0.0;
        return;
    }
    let inv = 1.0 / n2.sqrt();
    q[0] = nw * inv; q[1] = nx * inv; q[2] = ny * inv; q[3] = nz * inv;
}

/// q: n*4（w,x,y,z）；omega: n*3。回傳 0 成功，-1 參數無效。
#[no_mangle]
pub unsafe extern "C" fn pg_quat_step(q: *mut f32, omega: *const f32, n: usize, dt: f32) -> i32 {
    if q.is_null() || omega.is_null() || n == 0 || !dt.is_finite() {
        return -1;
    }
    let qs = std::slice::from_raw_parts_mut(q, n * 4);
    let ws = std::slice::from_raw_parts(omega, n * 3);
    for i in 0..n {
        step_one(&mut qs[i * 4..i * 4 + 4], &ws[i * 3..i * 3 + 3], dt);
    }
    0
}

/// Rust 內部計時：重複 iters 次控制步，回傳每步平均奈秒（不含 ctypes 呼叫開銷）。
#[no_mangle]
pub unsafe extern "C" fn pg_bench_ns(n: usize, iters: usize) -> f64 {
    if n == 0 || iters == 0 {
        return -1.0;
    }
    let mut q = vec![0.0f32; n * 4];
    for i in 0..n { q[i * 4] = 1.0; }
    let w: Vec<f32> = (0..n * 3).map(|i| ((i % 7) as f32 - 3.0) * 0.1).collect();
    let t0 = Instant::now();
    for _ in 0..iters {
        let _ = pg_quat_step(q.as_mut_ptr(), w.as_ptr(), n, 0.001);
    }
    let el = t0.elapsed().as_nanos() as f64;
    std::hint::black_box(&q);
    el / iters as f64
}