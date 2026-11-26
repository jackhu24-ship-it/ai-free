"""
PHANToM Grid - Automotive Wire Gauge & Voltage Drop Calculator
Module: 00_Command_HQ/harness_tools/harness_voltage_drop_calculator.py
Compliance: ISO 6722 / SAE J1128 / JASO D611 (AVSS/AESS)
Architect: Supreme Sovereign Jack Hu (霸丸哥) & Commander Xiaomi
"""

import sys
from typing import Dict, Any

# Automotive Copper Wire Specifications (JASO D611 / ISO 6722 at 20°C)
# Area (mm²), Resistance (mΩ/m), Nominal Current Capacity (A)
WIRE_SPECS = {
    "0.3":  {"area_mm2": 0.35, "resistance_mohm_m": 52.7, "max_continuous_amp": 5.0,  "awg_approx": "22 AWG"},
    "0.5":  {"area_mm2": 0.50, "resistance_mohm_m": 36.7, "max_continuous_amp": 9.0,  "awg_approx": "20 AWG"},
    "0.85": {"area_mm2": 0.85, "resistance_mohm_m": 22.0, "max_continuous_amp": 13.0, "awg_approx": "18 AWG"},
    "1.25": {"area_mm2": 1.25, "resistance_mohm_m": 14.3, "max_continuous_amp": 19.0, "awg_approx": "16 AWG"},
    "2.0":  {"area_mm2": 2.00, "resistance_mohm_m": 8.89, "max_continuous_amp": 26.0, "awg_approx": "14 AWG"},
    "3.0":  {"area_mm2": 3.00, "resistance_mohm_m": 5.59, "max_continuous_amp": 38.0, "awg_approx": "12 AWG"},
    "5.0":  {"area_mm2": 5.00, "resistance_mohm_m": 3.24, "max_continuous_amp": 50.0, "awg_approx": "10 AWG"},
    "8.0":  {"area_mm2": 8.00, "resistance_mohm_m": 2.06, "max_continuous_amp": 65.0, "awg_approx": "8 AWG"},
}

def calculate_voltage_drop(current_a: float, length_m: float, system_voltage_v: float = 12.0, ambient_temp_c: float = 40.0) -> Dict[str, Any]:
    """
    Calculates voltage drop, temperature-compensated resistance, and compliance across all wire gauges.
    Automotive Criteria:
    - Critical Electronic/Sensor: Max drop <= 0.25V (or 2%)
    - Power/Actuator/Motor/Lighting: Max drop <= 0.50V (or 4%)
    """
    # Copper temperature coefficient: 0.00393 per °C
    temp_factor = 1.0 + 0.00393 * (ambient_temp_c - 20.0)
    
    evaluations = []
    recommended_gauge = None

    for size_str, spec in WIRE_SPECS.items():
        base_res_mohm = spec["resistance_mohm_m"] * length_m
        temp_res_ohm = (base_res_mohm * temp_factor) / 1000.0
        
        # Two-way roundtrip drop (Supply + Return ground)
        v_drop_v = 2.0 * current_a * temp_res_ohm
        v_drop_pct = (v_drop_v / system_voltage_v) * 100.0
        power_loss_w = (current_a ** 2) * (2.0 * temp_res_ohm)
        
        is_amp_safe = current_a <= spec["max_continuous_amp"]
        is_drop_safe = v_drop_v <= 0.50  # Automotive 0.5V boundary

        status = "PASS" if (is_amp_safe and is_drop_safe) else "FAIL"
        
        if status == "PASS" and recommended_gauge is None:
            recommended_gauge = size_str

        evaluations.append({
            "size": size_str,
            "awg": spec["awg_approx"],
            "v_drop_v": round(v_drop_v, 3),
            "v_drop_pct": round(v_drop_pct, 2),
            "power_loss_w": round(power_loss_w, 2),
            "max_amp": spec["max_continuous_amp"],
            "is_amp_safe": is_amp_safe,
            "is_drop_safe": is_drop_safe,
            "status": status
        })

    return {
        "input": {
            "current_a": current_a,
            "length_m": length_m,
            "system_voltage_v": system_voltage_v,
            "ambient_temp_c": ambient_temp_c
        },
        "recommended_gauge": recommended_gauge,
        "evaluations": evaluations
    }

def print_report(res: Dict[str, Any]):
    inp = res["input"]
    print("=" * 82)
    print("  🚗 PHANToM GRID :: 汽車線束線徑 AWG ✕ 電流負載 ✕ 壓降預算車規計算器")
    print(f"  ⚡ 負載電流: {inp['current_a']} A | 線長: {inp['length_m']} m | 系統電壓: {inp['system_voltage_v']} V | 環境溫度: {inp['ambient_temp_c']} °C")
    print("=" * 82)
    print(f"  {'線徑(mm²)':<10} {'近似 AWG':<10} {'壓降 (V)':<10} {'壓降 (%)':<10} {'線損 (W)':<10} {'容許電流':<10} {'判定':<8}")
    print("-" * 82)
    for row in res["evaluations"]:
        mark = "✅ PASS" if row["status"] == "PASS" else "❌ FAIL"
        recom = " ➔ [推薦]" if row["size"] == res["recommended_gauge"] else ""
        print(f"  {row['size']:<10} {row['awg']:<10} {row['v_drop_v']:<10.3f} {row['v_drop_pct']:<9.2f}% {row['power_loss_w']:<10.2f} {row['max_amp']:<8.1f}A {mark}{recom}")
    print("-" * 82)
    print(f"  🎯 車規最佳經濟推薦線徑：【{res['recommended_gauge']} mm² ({WIRE_SPECS[res['recommended_gauge']]['awg_approx']})】")
    print("  🔒 車規判定標竿：雙向迴路壓降 <= 0.50V (4%)，額定連續電流防過熱熔斷！")
    print("=" * 82)

if __name__ == "__main__":
    amp = float(sys.argv[1]) if len(sys.argv) > 1 else 15.0
    length = float(sys.argv[2]) if len(sys.argv) > 2 else 3.5
    res = calculate_voltage_drop(current_a=amp, length_m=length, system_voltage_v=12.0, ambient_temp_c=45.0)
    print_report(res)
