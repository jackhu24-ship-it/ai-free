//! PHANToM Grid :: PG-MOD-51-RUST-SPINAL-FOC Firmware Library
//! Pure ASCII Compliant. Zero-Heap Allocation (#![no_std] compatible).

#![cfg_attr(not(feature = "std"), no_std)]

pub mod foc;
pub mod spinal_guard;

pub use foc::{FocEngine, PhaseCurrents, AlphaBeta, DQCurrents, SvpwmDuty};
pub use spinal_guard::{SpinalGuard, SpinalReflexLimits, ReflexStatus, ReflexDecision};

/// In-SRAM fast sine approximation for zero-heap real-time execution
#[inline(always)]
pub fn fast_sin(mut x: f32) -> f32 {
    const PI: f32 = 3.14159265;
    const TWO_PI: f32 = 6.2831853;
    while x < -PI { x += TWO_PI; }
    while x > PI { x -= TWO_PI; }
    let x2 = x * x;
    x * (1.0 - x2 * (0.16666667 - x2 * 0.00833333))
}

#[inline(always)]
pub fn fast_cos(x: f32) -> f32 {
    fast_sin(x + 1.57079632)
}

#[no_mangle]
pub extern "C" fn rust_spinal_foc_step(
    v_bus: f32,
    ia: f32,
    _ib: f32,
    _ic: f32,
    vd: f32,
    vq: f32,
    theta_rad: f32,
    measured_torque_nm: f32,
    tilt_deg: f32,
    out_pwm_duty: *mut f32,
) -> i32 {
    let foc = FocEngine::new(v_bus);
    let mut guard = SpinalGuard::new(SpinalReflexLimits::default());

    // Evaluate spinal nociceptive reflex arc
    let decision = guard.evaluate_nociceptive_threshold(ia, measured_torque_nm, tilt_deg);
    if decision.pwm_inhibit {
        // Immediate Safe Torque Off (STO): PWM all zeros
        unsafe {
            if !out_pwm_duty.is_null() {
                *out_pwm_duty.add(0) = 0.0;
                *out_pwm_duty.add(1) = 0.0;
                *out_pwm_duty.add(2) = 0.0;
            }
        }
        return -1; // Trip Code
    }

    // FOC Calculation with zero-heap fast sin/cos
    let sin_t = fast_sin(theta_rad);
    let cos_t = fast_cos(theta_rad);
    let v_ab = foc.inv_park_transform(vd, vq, sin_t, cos_t);
    let svpwm = foc.calculate_svpwm(v_ab);

    unsafe {
        if !out_pwm_duty.is_null() {
            *out_pwm_duty.add(0) = svpwm.duty_u;
            *out_pwm_duty.add(1) = svpwm.duty_v;
            *out_pwm_duty.add(2) = svpwm.duty_w;
        }
    }

    0 // Success
}
