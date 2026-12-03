# -*- coding: ascii -*-
"""
Reserved Hardware-in-the-Loop adapter for PG-MOD-84-VNA-PHY-ORACLE.

SIL_MOCK     : offline synthetic sweep source (fully working, no hardware).
HIL_PHYSICAL : RESERVED INTERFACE ONLY. No real instrument driver is shipped
               and no live instrument connectivity is claimed in v1.0. A real
               NanoVNA / SCPI VNA driver can implement `InstrumentSource`.

Pure ASCII. No external dependencies.
"""
from __future__ import annotations

import math
from typing import Dict, List, Optional, Protocol, runtime_checkable

SIL_MOCK = "SIL_MOCK"
HIL_PHYSICAL = "HIL_PHYSICAL"


@runtime_checkable
class InstrumentSource(Protocol):
    """Contract a real VNA driver must satisfy to plug into HIL_PHYSICAL."""

    def read_sweep(self) -> List[Dict[str, float]]:
        """Return strictly monotonic samples with freq_hz, s11_re, s11_im[, s21_*]."""
        ...


def synthetic_s11(r_ohm: float, x_ohm: float, z0_ohm: float = 50.0) -> tuple[float, float]:
    """Exact S11 = (Z - Z0) / (Z + Z0)."""
    num_re, num_im = r_ohm - z0_ohm, x_ohm
    den_re, den_im = r_ohm + z0_ohm, x_ohm
    den_sq = den_re * den_re + den_im * den_im
    return ((num_re * den_re + num_im * den_im) / den_sq,
            (num_im * den_re - num_re * den_im) / den_sq)


def synthetic_shunt_s21(r_ohm: float, x_ohm: float, z0_ohm: float = 50.0) -> tuple[float, float]:
    """Exact two-port shunt-to-ground S21 = 2Z / (2Z + Z0) for shunt-thru."""
    num_re, num_im = 2.0 * r_ohm, 2.0 * x_ohm
    den_re, den_im = 2.0 * r_ohm + z0_ohm, 2.0 * x_ohm
    den_sq = den_re * den_re + den_im * den_im
    return ((num_re * den_re + num_im * den_im) / den_sq,
            (num_im * den_re - num_re * den_im) / den_sq)


def mock_sweep(kind: str = "inductor", points: int = 21,
               f_start_hz: float = 1e5, f_stop_hz: float = 1e8) -> List[Dict[str, float]]:
    """Synthetic monotonic sweep for SIL_MOCK mode."""
    out: List[Dict[str, float]] = []
    for i in range(points):
        f = f_start_hz * (f_stop_hz / f_start_hz) ** (i / max(points - 1, 1))
        if kind == "inductor":
            r, x = 0.5, 2.0 * math.pi * f * 8.5e-6
        elif kind == "capacitor":
            r, x = 0.01, -1.0 / (2.0 * math.pi * f * 1e-7)
        else:
            r, x = 50.0, 0.0
        s11 = synthetic_s11(r, x)
        s21 = synthetic_shunt_s21(r, x)
        out.append({"freq_hz": f, "s11_re": s11[0], "s11_im": s11[1],
                    "s21_re": s21[0], "s21_im": s21[1]})
    return out


def resolve_source(mode: str, instrument: Optional[InstrumentSource] = None) -> str:
    """Honest mode resolution. HIL_PHYSICAL without a real driver is rejected."""
    if mode == HIL_PHYSICAL:
        if instrument is None or not isinstance(instrument, InstrumentSource):
            raise RuntimeError(
                "HIL_PHYSICAL reserved: no real instrument driver provided; "
                "use SIL_MOCK or implement InstrumentSource."
            )
        return HIL_PHYSICAL
    return SIL_MOCK
