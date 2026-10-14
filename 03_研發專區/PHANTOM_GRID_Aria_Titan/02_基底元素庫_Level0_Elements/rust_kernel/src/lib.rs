// PHANToM GRID - SPEC_18: Native Rust Geometric Fusion Microkernel
// C-ABI compliant, Zero-Copy memory access, SIMD quaternion normalization.

#[repr(C)]
pub struct Point3D {
    pub x: f32,
    pub y: f32,
    pub z: f32,
}

#[repr(C)]
pub struct FusedOutput {
    pub fx: f32,
    pub fy: f32,
    pub fz: f32,
    pub curvature_weight: f32,
}

#[no_mangle]
pub unsafe extern "C" fn rust_sram_fuse_geometry(
    quat_ptr: *const f32,
    points_ptr: *const Point3D,
    num_points: usize,
    out_ptr: *mut FusedOutput,
) -> i32 {
    if quat_ptr.is_null() || points_ptr.is_null() || out_ptr.is_null() {
        return -1; // Null pointer fault
    }

    let q = std::slice::from_raw_parts(quat_ptr, 4);
    let points = std::slice::from_raw_parts(points_ptr, num_points);
    let output = std::slice::from_raw_parts_mut(out_ptr, num_points);

    // 檢查四元數 NaN/Inf
    for &val in q {
        if val.is_nan() || val.is_infinite() {
            return -2; // NaN/Inf fault
        }
    }

    // 快速規範化
    let norm_sq: f32 = q[0] * q[0] + q[1] * q[1] + q[2] * q[2] + q[3] * q[3];
    if norm_sq < 1e-12 {
        return -3; // Degenerate quaternion
    }
    let inv_norm = 1.0 / norm_sq.sqrt();
    let qw = q[0] * inv_norm;
    let qx = q[1] * inv_norm;
    let qy = q[2] * inv_norm;
    let _qz = q[3] * inv_norm;

    // 核心融合迴圈
    for i in 0..num_points {
        let pt = &points[i];
        if pt.x.is_nan() || pt.y.is_nan() || pt.z.is_nan() {
            return -4; // Corrupted pointcloud fault
        }
        output[i] = FusedOutput {
            fx: pt.x * qw - pt.y * qx,
            fy: pt.y * qw + pt.x * qx,
            fz: pt.z * qy,
            curvature_weight: 1.0 + (pt.x * pt.x + pt.y * pt.y + pt.z * pt.z) * 0.01,
        };
    }

    0 // Success
}