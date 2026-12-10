import pytest
import numpy as np
from src.engine.boundary_guard import CircuitNetlistDescriptor, CircuitBoundaryViolation
from src.engine.fused_solvers import FusedCircuitSolvers
from src.pipeline.circuit_runner import CircuitAnalystRunner
from src.engine.governance_zdr import ZeroDataResidualGovernor


def test_video_example_dc_node_voltage_closure():
    """Verify lecture example: 20V/10ohm & 15V/5ohm parallel with 5ohm to ground (VA = 10V)."""
    # Node 0: Ground, Node 1: VA
    # G_11 = 1/10 + 1/5 + 1/5 = 0.1 + 0.2 + 0.2 = 0.5 S
    # I_inject = 20/10 + 15/5 = 2 + 3 = 5 A
    runner = CircuitAnalystRunner(max_nodes=4)
    g_mat = np.array([
        [1.0, 0.0],
        [0.0, 0.5]
    ], dtype=np.float64)
    i_vec = np.array([0.0, 5.0], dtype=np.float64)

    desc = CircuitNetlistDescriptor(
        num_nodes=2,
        conductance_matrix=g_mat,
        current_injections=i_vec,
        ground_node_idx=0
    )

    v_sol = runner.execute_dc_pipeline(desc)
    assert np.isclose(v_sol[1], 10.0, atol=1e-6)
    assert np.isclose(v_sol[0], 0.0, atol=1e-6)


def test_thevenin_maximum_power_closure():
    """Verify Thevenin reduction and max power point (Voc = 16.666V, Rth = 3.333ohm)."""
    voc = 50.0 / 3.0
    isc = 5.0
    v_th, r_th, p_max = FusedCircuitSolvers.solve_thevenin_equivalent(voc, isc)
    assert np.isclose(r_th, 3.333333, atol=1e-4)
    # P_max = V_th^2 / (4 * R_th) ~= (16.666^2) / (4 * 3.333) ~= 20.833 W
    assert np.isclose(p_max, 20.833333, atol=1e-3)


def test_transient_1st_order_rc_closure():
    """Verify 1st order RC transient curve at t = tau (63.2% charge)."""
    r = 1000.0   # 1k ohm
    c = 1.0e-6   # 1uF -> tau = 1ms
    t_span = np.array([0.0, 0.001, 0.005], dtype=np.float64)
    v_curve = FusedCircuitSolvers.solve_1st_order_transient(
        v_init=0.0, v_target=10.0, r=r, c=c, t_span=t_span
    )
    # At t = 0: v = 0.0
    assert np.isclose(v_curve[0], 0.0, atol=1e-6)
    # At t = tau: v = 10.0 * (1 - exp(-1)) ~= 6.3212 V
    assert np.isclose(v_curve[1], 10.0 * (1.0 - np.exp(-1.0)), atol=1e-4)
    # At t = 5*tau: v ~= 9.9326 V (> 99%)
    assert v_curve[2] > 9.9


def test_damping_modes_closure():
    """Verify RLC 2nd order damping 3-state classification."""
    l = 1.0
    c = 0.25  # omega_0 = 1 / sqrt(0.25) = 2.0 rad/s

    # R = 2.0 -> alpha = 2 / 2 = 1.0 < 2.0 (Underdamped)
    res_under = FusedCircuitSolvers.solve_2nd_order_damping(r=2.0, l=l, c=c)
    assert res_under["damping_mode"] == "UNDERDAMPED"
    assert np.isclose(res_under["omega_d"], np.sqrt(3.0), atol=1e-4)

    # R = 4.0 -> alpha = 4 / 2 = 2.0 == 2.0 (Critically damped)
    res_crit = FusedCircuitSolvers.solve_2nd_order_damping(r=4.0, l=l, c=c)
    assert res_crit["damping_mode"] == "CRITICALLY_DAMPED"

    # R = 10.0 -> alpha = 10 / 2 = 5.0 > 2.0 (Overdamped)
    res_over = FusedCircuitSolvers.solve_2nd_order_damping(r=10.0, l=l, c=c)
    assert res_over["damping_mode"] == "OVERDAMPED"


def test_ac_phasor_resonance_and_power_closure():
    """Verify AC series RLC impedance and resonant condition (PF = 1.0 at resonance)."""
    # L = 10mH, C = 10uF -> resonance f = 1 / (2*pi*sqrt(LC)) ~= 503.29 Hz
    l = 0.010
    c = 0.000010
    f_res = 1.0 / (2.0 * np.pi * np.sqrt(l * c))
    r = 50.0
    v_rms = 100.0

    res = FusedCircuitSolvers.solve_ac_rlc_phasor(v_rms=v_rms, freq_hz=f_res, r=r, l=l, c=c)
    assert np.isclose(res["power_factor"], 1.0, atol=1e-3)
    assert np.isclose(res["q_reactive_var"], 0.0, atol=1e-2)
    assert np.isclose(res["i_rms"], v_rms / r, atol=1e-3)


def test_laplace_poles_closure():
    """Verify Laplace domain poles for underdamped and overdamped circuits."""
    # Underdamped: alpha = 1, omega_0^2 = 4 -> poles = -1 +/- j*sqrt(3)
    s1, s2 = FusedCircuitSolvers.solve_laplace_poles(r=2.0, l=1.0, c=0.25)
    assert np.isclose(s1.real, -1.0, atol=1e-6)
    assert np.isclose(s2.real, -1.0, atol=1e-6)
    assert np.isclose(abs(s1.imag), np.sqrt(3.0), atol=1e-4)


def test_non_blocking_circuit_breaker_nan_injection():
    """Assert non-blocking circuit breaker intercepts NaN/Inf and avoids pipeline pollution."""
    runner = CircuitAnalystRunner(max_nodes=2)
    bad_g = np.array([[1.0, np.nan], [0.0, 1.0]], dtype=np.float64)
    bad_i = np.array([0.0, 1.0], dtype=np.float64)

    desc = CircuitNetlistDescriptor(num_nodes=2, conductance_matrix=bad_g, current_injections=bad_i)
    with pytest.raises(CircuitBoundaryViolation):
        runner.execute_dc_pipeline(desc)


def test_zdr_purge_deterministic_zero():
    """Verify 2-Pass ZDR purges memory buffer cleanly to 0.00."""
    buf = np.ones((16, 16), dtype=np.float64) * 42.0
    ZeroDataResidualGovernor.purge_scratchpad(buf)
    assert np.all(buf == 0.0)
