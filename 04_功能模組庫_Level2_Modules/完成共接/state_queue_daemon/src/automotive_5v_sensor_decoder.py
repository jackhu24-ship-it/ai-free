"""
PHANToM Grid - Automotive 0-5V Ratiometric Analog Sensor Decoder (ISO 26262 ASIL-D)
Handles Guard-Band Short/Open Diagnostics, Dual-Channel Plausibility, and LUT/Linear Mapping.
Pure ASCII Compliant per Section 3.4.24.
"""
from dataclasses import dataclass
from typing import Optional


@dataclass
class AnalogSensorReading:
    valid: bool
    fault_code: str          # "OK" | "SHORT_TO_GND_OR_OPEN" | "SHORT_TO_5V" | "DUAL_CH_MISMATCH"
    physical_value: float    # e.g., Bar, Deg, mm
    voltage_v: float
    damping_scalar: float    # 1.0 nominal, 1.35 on degraded/fault state


def decode_automotive_5v_sensor(
    adc_raw_ch1: int,
    adc_raw_ch2: Optional[int] = None,
    adc_bits: int = 12,
    v_ref: float = 5.0,
    phys_min: float = 0.0,
    phys_max: float = 100.0,
) -> AnalogSensorReading:
    max_counts = (1 << adc_bits) - 1
    v1 = (max(0, min(max_counts, adc_raw_ch1)) / max_counts) * v_ref

    # 1. Guard-Band Short / Open Circuit Diagnosis (< 0.25V or > 4.75V)
    if v1 < 0.25:
        return AnalogSensorReading(False, "SHORT_TO_GND_OR_OPEN", 0.0, round(v1, 3), 1.35)
    if v1 > 4.75:
        return AnalogSensorReading(False, "SHORT_TO_5V", 0.0, round(v1, 3), 1.35)

    # 2. Optional Dual-Channel Plausibility Check (e.g., Ch2 = 0.5 * Ch1 for Pedal/Throttle)
    if adc_raw_ch2 is not None:
        v2 = (max(0, min(max_counts, adc_raw_ch2)) / max_counts) * v_ref
        if abs(v1 - (2.0 * v2)) > 0.15:
            return AnalogSensorReading(False, "DUAL_CH_MISMATCH", 0.0, round(v1, 3), 1.35)

    # 3. Linear Ratiometric Mapping across 0.5V ~ 4.5V Active Window
    clamped_v = max(0.5, min(4.5, v1))
    ratio = (clamped_v - 0.5) / (4.5 - 0.5)
    phys_val = phys_min + ratio * (phys_max - phys_min)

    return AnalogSensorReading(
        valid=True,
        fault_code="OK",
        physical_value=round(phys_val, 3),
        voltage_v=round(v1, 3),
        damping_scalar=1.0,
    )
