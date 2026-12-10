import numpy as np
from typing import Dict, Tuple, Any


class FusedCircuitSolvers:
    """Phase 3: Deterministic circuit solver operators."""

    @staticmethod
    def solve_node_voltages_dc(g_sub: np.ndarray, i_sub: np.ndarray) -> np.ndarray:
        """Node-Voltage Analysis via MNA."""
        cond_number = np.linalg.cond(g_sub)
        if cond_number > 1e15:
            raise np.linalg.LinAlgError("Singular matrix detected; floating circuit node.")
        v_nodes = np.linalg.solve(g_sub, i_sub)
        return v_nodes

    @staticmethod
    def solve_thevenin_equivalent(v_open_circuit: float, i_short_circuit: float) -> Tuple[float, float, float]:
        """Thevenin and Norton equivalent parameters with max power point."""
        if abs(i_short_circuit) < 1e-12:
            raise ZeroDivisionError("Open circuit current is zero; infinite Thevenin resistance.")
        r_th = v_open_circuit / i_short_circuit
        i_norton = i_short_circuit
        p_max = (v_open_circuit ** 2) / (4.0 * r_th)  # When R_load = R_th
        return v_open_circuit, r_th, p_max

    @staticmethod
    def solve_1st_order_transient(v_init: float, v_target: float, r: float, c: float, t_span: np.ndarray) -> np.ndarray:
        """1st order RC transient trajectory: v(t) = V_inf + (V_0 - V_inf) * exp(-t / tau)."""
        tau = r * c
        if tau <= 0:
            raise ValueError("Time constant tau must be positive.")
        v_curve = v_target + (v_init - v_target) * np.exp(-t_span / tau)
        return v_curve

    @staticmethod
    def solve_2nd_order_damping(r: float, l: float, c: float) -> Dict[str, Any]:
        """2nd order RLC oscillation damping classifier and characteristic frequency."""
        alpha = r / (2.0 * l)
        omega_0 = 1.0 / np.sqrt(l * c)
        diff = alpha - omega_0

        if abs(diff) < 1e-9:
            mode = "CRITICALLY_DAMPED"
            omega_d = 0.0
        elif alpha > omega_0:
            mode = "OVERDAMPED"
            omega_d = 0.0
        else:
            mode = "UNDERDAMPED"
            omega_d = np.sqrt(omega_0 ** 2 - alpha ** 2)

        return {
            "alpha": float(alpha),
            "omega_0": float(omega_0),
            "omega_d": float(omega_d),
            "damping_mode": mode
        }

    @staticmethod
    def solve_ac_rlc_phasor(v_rms: float, freq_hz: float, r: float, l: float, c: float) -> Dict[str, float]:
        """AC phasor impedance and power triangle computation."""
        omega = 2.0 * np.pi * freq_hz
        z_r = r
        z_l = 1j * omega * l
        z_c = -1j / (omega * c)
        z_total = z_r + z_l + z_c

        z_mag = abs(z_total)
        z_phase_rad = np.angle(z_total)

        i_rms = v_rms / z_mag
        p_real = (i_rms ** 2) * r
        q_reactive = (i_rms ** 2) * (omega * l - 1.0 / (omega * c))
        s_apparent = v_rms * i_rms
        power_factor = p_real / s_apparent if s_apparent > 0 else 1.0

        return {
            "impedance_magnitude": float(z_mag),
            "impedance_phase_deg": float(np.rad2deg(z_phase_rad)),
            "i_rms": float(i_rms),
            "p_real_w": float(p_real),
            "q_reactive_var": float(q_reactive),
            "s_apparent_va": float(s_apparent),
            "power_factor": float(power_factor)
        }

    @staticmethod
    def solve_laplace_poles(r: float, l: float, c: float) -> Tuple[complex, complex]:
        """Laplace s-domain characteristic equation pole resolver."""
        alpha = r / (2.0 * l)
        omega_0_sq = 1.0 / (l * c)
        discriminant = complex(alpha ** 2 - omega_0_sq, 0.0)
        sqrt_disc = np.sqrt(discriminant)
        s1 = -alpha + sqrt_disc
        s2 = -alpha - sqrt_disc
        return s1, s2
