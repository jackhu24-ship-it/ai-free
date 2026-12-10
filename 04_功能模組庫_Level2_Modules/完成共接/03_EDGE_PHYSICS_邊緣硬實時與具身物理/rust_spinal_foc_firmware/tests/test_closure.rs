use rust_spinal_foc_firmware::foc::{FocEngine, PhaseCurrents, AlphaBeta};
use rust_spinal_foc_firmware::spinal_guard::{SpinalGuard, SpinalReflexLimits, ReflexStatus};

#[test]
fn test_gate1_spinal_reflex_overload_trip() {
    let mut guard = SpinalGuard::new(SpinalReflexLimits::default());

    // 1. Nominal check
    let dec_nom = guard.evaluate_nociceptive_threshold(45.0, 20.0, 2.0);
    assert_eq!(dec_nom.status, ReflexStatus::Nominal);
    assert_eq!(dec_nom.sto_engaged, false);
    assert_eq!(dec_nom.damping_scalar, 1.0);

    // 2. Collision torque overload (95Nm > 85Nm)
    let dec_torque = guard.evaluate_nociceptive_threshold(45.0, 95.0, 2.0);
    assert_eq!(dec_torque.status, ReflexStatus::CollisionTorqueTrip);
    assert_eq!(dec_torque.sto_engaged, true);
    assert_eq!(dec_torque.damping_scalar, 1.35);

    // 3. Phase current surge (200A > 180A)
    let dec_curr = guard.evaluate_nociceptive_threshold(200.0, 20.0, 2.0);
    assert_eq!(dec_curr.status, ReflexStatus::OverCurrentTrip);
    assert_eq!(dec_curr.pwm_inhibit, true);

    // 4. Tilt instability (40 deg > 35 deg)
    let dec_tilt = guard.evaluate_nociceptive_threshold(45.0, 20.0, 40.0);
    assert_eq!(dec_tilt.status, ReflexStatus::PostureInstabilityTrip);
}

#[test]
fn test_gate2_foc_clarke_park_svpwm() {
    let foc = FocEngine::new(48.0);
    let currents = PhaseCurrents { ia: 10.0, ib: -5.0, ic: -5.0 };
    let ab = foc.clarke_transform(currents);
    assert_eq!(ab.alpha, 10.0);

    let dq = foc.park_transform(ab, 0.0, 1.0);
    assert_eq!(dq.d, 10.0);
    assert_eq!(dq.q, 0.0);

    let svpwm = foc.calculate_svpwm(AlphaBeta { alpha: 12.0, beta: 5.0 });
    assert!(svpwm.duty_u > 0.0 && svpwm.duty_u <= 1.0);
    assert!(svpwm.duty_v > 0.0 && svpwm.duty_v <= 1.0);
    assert!(svpwm.duty_w > 0.0 && svpwm.duty_w <= 1.0);
}

#[test]
fn test_gate3_zdr_2pass_zero_residual() {
    let mut guard = SpinalGuard::new(SpinalReflexLimits::default());
    let clean = guard.execute_2pass_zdr_wipe();
    assert!(clean, "ZDR wipe failed to zero memory!");
}
