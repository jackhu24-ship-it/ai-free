# -*- coding: ascii -*-
"""
Track B: Deterministic VNA Physical-Layer Impedance & SRF Oracle Microkernel.

Module ID : PG-MOD-84-VNA-PHY-ORACLE
Drawer    : mod_vna_phy_impedance

Pure ASCII | No external deps | Deterministic pure-Python complex math.
Hard gates : 1.35x rigid damping on SRF breach, physical passivity, zero allocation
on the hot path (fixed scalar outputs, no temporary containers retained).

Physics (all standard, verified in tests):
  One-port reflection : Z = Z0 * (1 + S11) / (1 - S11)
  Port Extension de-embedding (lossless fixture two-way delay + loss):
      S_de = S_raw * 10^(loss_db/20) * exp(+j * 4 * pi * f * tau)
  Two-port Shunt-Thru (shunt-to-ground, S21 normalized to through reference):
      Z = (Z0 / 2) * S21 / (1 - S21)      (for Z0 = 50 Ohm -> 25 * S21/(1-S21))
  Dual-topology auto-router: |Z|_est < 1 Ohm AND S21 present -> Shunt-Thru.
  SRF polarity inversion: inductor phase <= 0 deg -> capacitive; capacitor
  phase >= 0 deg -> inductive; triggers 1.35x rigid damping + red-line flag.
"""
from __future__ import annotations

import math
from typing import Dict, Optional, Tuple

MOD_ID = "PG-MOD-84-VNA-PHY-ORACLE"

Z0_OHM = 50.0
SHUNT_THRU_SWITCH_OHM = 1.0
GROUND_LOOP_FLOOR_OHM = 0.005          # 5 mOhm low-frequency plateau threshold
LOW_FREQ_GLOOP_HZ = 1_000_000.0
RIGID_DAMPING = 1.35
MAX_KERNEL_LATENCY_US = 1.85
SRF_EPS_DEG = 1e-9

# Device classes for SRF polarity arbitration.
DUT_INDUCTOR = "INDUCTOR"
DUT_CAPACITOR = "CAPACITOR"
DUT_CABLE = "CABLE"
DUT_GENERIC = "GENERIC"

# Measurement modes.
MODE_S11_REFLECT = "MODE_S11_REFLECT"
MODE_S21_SHUNT_THRU = "MODE_S21_SHUNT_THRU"


def _complex_div(a_re: float, a_im: float, b_re: float, b_im: float) -> Tuple[float, float]:
    """Pure-Python complex division (a / b); returns (re, im)."""
    den = b_re * b_re + b_im * b_im
    if den < 1e-300:
        return (1e308, 0.0)
    return ((a_re * b_re + a_im * b_im) / den, (a_im * b_re - a_re * b_im) / den)


class VNAPhyOracleKernel:
    """Zero-retained-allocation deterministic complex-impedance & SRF solver."""

    __slots__ = ("z0", "z0_half")

    def __init__(self, z0_ohm: float = Z0_OHM) -> None:
        self.z0 = float(z0_ohm)
        self.z0_half = self.z0 * 0.5

    def evaluate_point(
        self,
        freq_hz: float,
        s11_re: float,
        s11_im: float,
        s21_re: Optional[float] = None,
        s21_im: Optional[float] = None,
        fixture_delay_ps: float = 0.0,
        fixture_loss_db: float = 0.0,
        dut_type: str = DUT_GENERIC,
    ) -> Dict[str, object]:
        """Port Extension de-embed + S11/S21 dual-topology route + SRF check.

        Caller (Track A) performs ingress finiteness/passivity validation.
        Returns a fresh immutable-friendly dict of scalars; retains nothing.
        """
        # --- 1. Port Extension de-embedding (S_de = S_raw * g * exp(+j*4*pi*f*tau))
        if fixture_delay_ps > 0.0 or fixture_loss_db > 0.0:
            theta = 4.0 * math.pi * freq_hz * (fixture_delay_ps * 1e-12)
            gain = 10.0 ** (fixture_loss_db * 0.05) if fixture_loss_db > 0.0 else 1.0
            c = math.cos(theta)
            s = math.sin(theta)
            de_re = (s11_re * c - s11_im * s) * gain
            de_im = (s11_re * s + s11_im * c) * gain
        else:
            de_re = s11_re
            de_im = s11_im

        # --- 2. Primary one-port S11 impedance: Z = Z0 * (1 + S11) / (1 - S11)
        r_ohm, x_ohm = _complex_div(1.0 + de_re, de_im, 1.0 - de_re, -de_im)
        r_ohm *= self.z0
        x_ohm *= self.z0

        z_mag = math.hypot(r_ohm, x_ohm)
        mode = MODE_S11_REFLECT

        # --- 3. Dual-topology auto-router: switch to two-port Shunt-Thru when |Z| < 1 Ohm
        if z_mag < SHUNT_THRU_SWITCH_OHM and s21_re is not None and s21_im is not None:
            zr, zx = _complex_div(s21_re, s21_im, 1.0 - s21_re, -s21_im)
            r_ohm = self.z0_half * zr
            x_ohm = self.z0_half * zx
            z_mag = math.hypot(r_ohm, x_ohm)
            mode = MODE_S21_SHUNT_THRU

        phase_deg = math.degrees(math.atan2(x_ohm, r_ohm))

        # --- 4. SRF polarity inversion + 1.35x rigid damping arbitration
        srf_breached = False
        if dut_type == DUT_INDUCTOR and phase_deg <= SRF_EPS_DEG:
            srf_breached = True
        elif dut_type == DUT_CAPACITOR and phase_deg >= -SRF_EPS_DEG:
            srf_breached = True
        damping_factor = RIGID_DAMPING if srf_breached else 1.0

        # --- 5. Low-frequency ground-loop floor alert (Shunt-Thru)
        ground_loop_alert = (
            mode == MODE_S21_SHUNT_THRU
            and freq_hz <= LOW_FREQ_GLOOP_HZ
            and r_ohm >= GROUND_LOOP_FLOOR_OHM
            and abs(phase_deg) < 10.0
        )

        # Equivalent inductance / capacitance.
        omega = 2.0 * math.pi * freq_hz
        eff_l_h = (x_ohm / omega) if x_ohm > 0.0 else 0.0
        eff_c_f = (-1.0 / (omega * x_ohm)) if x_ohm < 0.0 else 0.0

        return {
            "mode": mode,
            "z_mag_ohm": round(z_mag, 9),
            "r_ohm": round(r_ohm, 9),
            "x_ohm": round(x_ohm, 9),
            "phase_deg": round(phase_deg, 6),
            "eff_inductance_h": eff_l_h,
            "eff_capacitance_f": eff_c_f,
            "srf_breached": srf_breached,
            "damping_factor": damping_factor,
            "ground_loop_alert": ground_loop_alert,
        }
