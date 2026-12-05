# -*- coding: utf-8 -*-
"""
PHANToM Grid :: MOD_ANALOG_FEEDBACK_STABILIZER_V2_SS
sensor_0_5v_conditioner.py -- 0..5V analog sensor / Arduino ADC conditioning.

Pipeline: raw -> clamp -> low-pass -> deadband -> AC coupling.
Honesty rules:
- Out-of-range is counted on the RAW value BEFORE clamping, so a 1025 ADC
  count (or 5.4 V) is reported, not silently swallowed.
- Saturation diagnostics distinguish ADC code overflow from voltage rail
  violation.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence


@dataclass
class ConditionReport:
    conditioned_volts: List[float]
    ac_coupled_delta_v: List[float]
    out_of_range_events: int
    adc_overflow_events: int
    rail_overflow_events: int
    baseline_v: float
    deadband_holds: int
    sample_count: int
    diagnostics: Dict[str, Any] = field(default_factory=dict)

    def as_dict(self) -> Dict[str, Any]:
        return {
            "conditioned_volts_0_5v": self.conditioned_volts,
            "ac_coupled_delta_v": self.ac_coupled_delta_v,
            "out_of_range_events": self.out_of_range_events,
            "adc_overflow_events": self.adc_overflow_events,
            "rail_overflow_events": self.rail_overflow_events,
            "baseline_v": self.baseline_v,
            "deadband_holds": self.deadband_holds,
            "sample_count": self.sample_count,
            "diagnostics": self.diagnostics,
        }


class Sensor0To5VConditioner:
    def __init__(
        self,
        v_min: float = 0.0,
        v_max: float = 5.0,
        adc_resolution_bits: int = 10,
        alpha: float = 0.25,
        deadband_v: float = 0.015,
    ) -> None:
        if not (0.0 < alpha <= 1.0):
            raise ValueError("alpha must be in (0, 1]")
        if not (0.0 < v_max - v_min):
            raise ValueError("v_max must exceed v_min")
        if not (8 <= adc_resolution_bits <= 24):
            raise ValueError("adc_resolution_bits must be between 8 and 24")
        if deadband_v < 0.0:
            raise ValueError("deadband_v must be >= 0")
        self.v_min = float(v_min)
        self.v_max = float(v_max)
        self.bits = int(adc_resolution_bits)
        self.adc_max = (1 << self.bits) - 1
        self.alpha = float(alpha)
        self.deadband_v = float(deadband_v)

    def adc_counts_to_volts(self, raw_counts: Sequence[int]) -> List[float]:
        """Pure conversion, no clamping. Values may fall outside [v_min, v_max]."""
        span = self.v_max - self.v_min
        return [round(self.v_min + (float(c) / self.adc_max) * span, 6) for c in raw_counts]

    def condition_stream(
        self,
        raw_values: Sequence[float],
        input_is_adc_counts: bool = False,
        baseline_v: Optional[float] = None,
    ) -> ConditionReport:
        if raw_values is None:
            raise ValueError("raw_values must not be None")

        adc_overflow = 0
        rail_overflow = 0
        volts: List[float] = []

        for raw in raw_values:
            if isinstance(raw, bool) or not isinstance(raw, (int, float)):
                raise ValueError(f"non-numeric sample: {raw!r}")
            if raw != raw or raw in (float("inf"), float("-inf")):
                raise ValueError(f"NaN/Inf sample: {raw!r}")

            if input_is_adc_counts:
                count = int(raw)
                if count < 0 or count > self.adc_max:
                    adc_overflow += 1
                volts.append(round(self.v_min + (count / self.adc_max) * (self.v_max - self.v_min), 6))
            else:
                value = float(raw)
                if value < self.v_min or value > self.v_max:
                    rail_overflow += 1
                volts.append(value)

        filtered: Optional[float] = None
        held: Optional[float] = None
        out: List[float] = []
        holds = 0
        for value in volts:
            clamped = max(self.v_min, min(self.v_max, value))
            filtered = clamped if filtered is None else (self.alpha * clamped + (1.0 - self.alpha) * filtered)
            if held is not None and abs(filtered - held) < self.deadband_v:
                final = held
                holds += 1
            else:
                final = filtered
                held = filtered
            out.append(round(final, 6))

        ref = baseline_v if baseline_v is not None else (out[0] if out else 0.0)
        ac = [round(v - ref, 6) for v in out]

        return ConditionReport(
            conditioned_volts=out,
            ac_coupled_delta_v=ac,
            out_of_range_events=adc_overflow + rail_overflow,
            adc_overflow_events=adc_overflow,
            rail_overflow_events=rail_overflow,
            baseline_v=round(float(ref), 6),
            deadband_holds=holds,
            sample_count=len(out),
            diagnostics={
                "adc_max_code": self.adc_max,
                "alpha": self.alpha,
                "deadband_v": self.deadband_v,
                "saturated": (adc_overflow + rail_overflow) > 0,
            },
        )

    # Convenience for the HIL bridge: feed a live serial reader callback.
    def condition_live(self, read_block) -> ConditionReport:
        block = read_block()
        if block is None:
            raise RuntimeError("live reader returned None; no data to condition")
        return self.condition_stream(block, input_is_adc_counts=True)


if __name__ == "__main__":
    cond = Sensor0To5VConditioner(alpha=0.3, deadband_v=0.01)
    demo = cond.condition_stream([512, 515, 509, 540, 513, 511, 1025], input_is_adc_counts=True, baseline_v=2.5)
    import json

    print(json.dumps(demo.as_dict(), indent=2, ensure_ascii=False))
