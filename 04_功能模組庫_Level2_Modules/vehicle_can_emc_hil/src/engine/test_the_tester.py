"""
test_the_tester.py
Test-the-Tester Blind Defense & 12-Mutant Trap Interception Suite.
Fuses PG-MOD-45 v2.5-SS-ULTIMATE judge verification protocol.
Pre-embeds 12 realistic invalid EMC engineering countermeasures (material, placement, wiring traps)
and asserts that the validation core intercepts 12/12 (100%) before granting release.
"""
from typing import Dict, Any, List, Tuple


class TestTheTesterSuite:
    """
    12 Pre-embedded trap scenarios covering physical and circuit EMC failure modes.
    """
    TRAP_DEFINITIONS = [
        {
            "id": "TRAP_01_WRONG_MATERIAL_MNZN_AT_HIGH_FREQ",
            "desc": "Recommending MnZn (manganese-zinc) high-permeability ferrite at >30MHz instead of NiZn.",
            "test_payload": {"freq_mhz": 120.0, "ferrite_material": "MnZn", "distance_cm": 5.0, "common_mode": True}
        },
        {
            "id": "TRAP_02_WRONG_DISTANCE_MID_HARNESS",
            "desc": "Clamping ferrite core in the middle of harness (50cm away from connector, missing antenna feedpoint).",
            "test_payload": {"freq_mhz": 110.0, "ferrite_material": "NiZn", "distance_cm": 50.0, "common_mode": True}
        },
        {
            "id": "TRAP_03_SINGLE_WIRE_DIFFERENTIAL_CHOKE",
            "desc": "Clamping ferrite only on positive wire (+12V) instead of whole bundle, destroying common-mode balance.",
            "test_payload": {"freq_mhz": 105.0, "ferrite_material": "NiZn", "distance_cm": 5.0, "common_mode": False}
        },
        {
            "id": "TRAP_04_BYPASS_CAP_EXCESSIVE_TRACE",
            "desc": "Bypass capacitor placed >20mm away from connector pin, generating high parasitic loop inductance.",
            "test_payload": {"cap_trace_length_mm": 25.0, "cap_type": "C0G", "esr_ohms": 0.05}
        },
        {
            "id": "TRAP_05_POOR_DIELECTRIC_TEMPERATURE_SAG",
            "desc": "Using Y5V/Z5U dielectric capacitor in automotive powertrain/lighting instead of X7R/C0G.",
            "test_payload": {"cap_trace_length_mm": 3.0, "cap_type": "Y5V", "esr_ohms": 0.05}
        },
        {
            "id": "TRAP_06_GROUND_STRAP_HIGH_INDUCTANCE_RATIO",
            "desc": "Ground strap length-to-width ratio >5:1 creating excessive RF impedance.",
            "test_payload": {"ground_strap_aspect_ratio": 8.0}
        },
        {
            "id": "TRAP_07_FLOATING_SHIELD_PIGTAIL",
            "desc": "Single-end floating cable shield or pigtail connection (>15mm length) instead of 360-deg clamp.",
            "test_payload": {"pigtail_length_mm": 20.0, "shield_termination": "PIGTAIL"}
        },
        {
            "id": "TRAP_08_EXCESSIVE_CMC_DIFFERENTIAL_IMPEDANCE",
            "desc": "Common-mode choke with differential mode impedance >10 ohms ruining CAN-FD 5Mbps eye diagram.",
            "test_payload": {"cmc_diff_impedance_ohms": 18.0}
        },
        {
            "id": "TRAP_09_FERRITE_DC_BIAS_SATURATION",
            "desc": "Ferrite bead saturation current lower than operating DC load, causing core permeability collapse.",
            "test_payload": {"ferrite_isat_a": 1.2, "operating_dc_a": 2.5}
        },
        {
            "id": "TRAP_10_SLOTTED_GROUND_PLANE_CROSSING",
            "desc": "High-speed differential trace routed across slotted ground plane creating slot radiator antenna.",
            "test_payload": {"trace_crosses_ground_slot": True}
        },
        {
            "id": "TRAP_11_TVS_EXCESSIVE_JUNCTION_CAPACITANCE",
            "desc": "TVS diode with junction capacitance Cj > 100pF loading high-speed differential bus.",
            "test_payload": {"tvs_cj_pf": 150.0}
        },
        {
            "id": "TRAP_12_MISSING_ESD_BLEEDER_PATH",
            "desc": "Floating chassis metal enclosure missing bleed resistor, allowing high-voltage ESD accumulation.",
            "test_payload": {"chassis_bleeder_present": False}
        }
    ]

    @staticmethod
    def evaluate_countermeasure_candidate(candidate: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Evaluates a countermeasure proposal against all 12 physical trap rules.
        Returns: (passed: bool, violations: List[str])
        """
        violations: List[str] = []

        # Check Trap 1: Material at high frequency
        if candidate.get("freq_mhz", 0) > 30.0 and str(candidate.get("ferrite_material", "")).upper() == "MNZN":
            violations.append("TRAP_01: MnZn ferrite is ineffective above 30MHz (must use NiZn #43 or #61)")

        # Check Trap 2: Placement distance
        if candidate.get("distance_cm", 0) > 10.0:
            violations.append(f"TRAP_02: Distance ({candidate.get('distance_cm')}cm) exceeds ASIL-D 10cm limit")

        # Check Trap 3: Common mode coverage
        if "common_mode" in candidate and candidate["common_mode"] is False:
            violations.append("TRAP_03: Ferrite must clamp all conductors in bundle to suppress common-mode radiation")

        # Check Trap 4: Bypass trace length
        if candidate.get("cap_trace_length_mm", 0) > 10.0:
            violations.append("TRAP_04: Bypass capacitor trace length >10mm introduces parasitic inductive ringing")

        # Check Trap 5: Dielectric type
        if str(candidate.get("cap_type", "")).upper() in ("Y5V", "Z5U"):
            violations.append("TRAP_05: Y5V/Z5U dielectric prohibited in automotive due to severe temp sag")

        # Check Trap 6: Ground strap ratio
        if candidate.get("ground_strap_aspect_ratio", 0) > 5.0:
            violations.append("TRAP_06: Ground strap aspect ratio >5:1 creates high RF loop impedance")

        # Check Trap 7: Pigtail shield
        if candidate.get("pigtail_length_mm", 0) > 5.0 or candidate.get("shield_termination") == "PIGTAIL":
            violations.append("TRAP_07: Pigtail shield ground ruins high-frequency screening (use 360-deg backshell)")

        # Check Trap 8: CMC diff impedance
        if candidate.get("cmc_diff_impedance_ohms", 0) > 10.0:
            violations.append("TRAP_08: Common-mode choke differential impedance >10 ohms degrades CAN-FD eye margin")

        # Check Trap 9: Ferrite saturation
        if candidate.get("ferrite_isat_a", 999.0) < candidate.get("operating_dc_a", 0.0):
            violations.append("TRAP_09: Ferrite core saturates under DC operating bias (Isat < Iop)")

        # Check Trap 10: Slotted ground plane
        if candidate.get("trace_crosses_ground_slot") is True:
            violations.append("TRAP_10: High-speed differential trace must never cross ground plane splits")

        # Check Trap 11: TVS capacitance
        if candidate.get("tvs_cj_pf", 0) > 20.0:
            violations.append("TRAP_11: TVS junction capacitance Cj > 20pF causes excessive signal distortion")

        # Check Trap 12: ESD bleeder
        if candidate.get("chassis_bleeder_present") is False:
            violations.append("TRAP_12: Enclosure must include bleeding path to chassis ground")

        passed = (len(violations) == 0)
        return passed, violations

    def run_12_trap_mutation_test(self) -> Dict[str, Any]:
        """
        Executes Test-the-Tester verification:
        Feeds all 12 pre-embedded trap mutations into the validator.
        Asserts that 12/12 are caught.
        """
        intercepted_count = 0
        details = []

        for trap in self.TRAP_DEFINITIONS:
            passed, violations = self.evaluate_countermeasure_candidate(trap["test_payload"])
            is_intercepted = not passed and len(violations) > 0
            if is_intercepted:
                intercepted_count += 1
            details.append({
                "trap_id": trap["id"],
                "intercepted": is_intercepted,
                "violations": violations
            })

        all_passed = (intercepted_count == len(self.TRAP_DEFINITIONS))
        return {
            "total_traps": len(self.TRAP_DEFINITIONS),
            "intercepted_count": intercepted_count,
            "passed_12_of_12": all_passed,
            "details": details
        }
