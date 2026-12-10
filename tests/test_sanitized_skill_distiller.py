"""
Pytest Suite for Sanitized Skill Distiller & Stage 1 Evolution.
Validates:
1. Complete PII stripping and abstract heuristic distillation (WORM-MOD40-DISTILL-).
2. Rule accumulation and 2-Pass ZDR (0.00 MB residual).
3. UI preference ingestion from Port 9090.
Pure ASCII compliant. Line length <= 100 characters.
"""

from src.engine.sanitized_skill_distiller import HITLPreferenceStream, SanitizedSkillDistiller


def test_distill_experience_anonymity_and_storage():
    distiller = SanitizedSkillDistiller()

    raw_telemetry = {
        "vram_used_mb": 4200,
        "error_magnitude": 1.85,
        "customer_name": "SECRET_CORP",  # Sensitive - should be stripped
        "ip_address": "192.168.1.100",  # Sensitive - should be stripped
        "fault_signature": "TORQUE_OVERLOAD",
        "applied_damping": 1.35,
        "recovery_converged": True,
    }

    res = distiller.distill_before_zdr(raw_telemetry)

    assert res["status"] == "DISTILLED_AND_ZDR_PURGED"
    assert res["worm_receipt"].startswith("WORM-MOD40-DISTILL-")
    assert res["zdr_verified"] is True
    assert res["residual_mb"] == 0.00
    assert "customer_name" not in res["distilled_rule"]
    assert "ip_address" not in res["distilled_rule"]
    assert res["distilled_rule"]["applied_damping"] == 1.35
    assert res["total_learned_rules"] == 1


def test_distill_accumulation_and_zdr_wipe():
    distiller = SanitizedSkillDistiller()

    trace1 = {
        "fault_signature": "BUS_OFF_SPIKE",
        "residual_error": 2.0,
        "applied_damping": 1.30,
        "recovery_converged": True,
    }
    res1 = distiller.distill_before_zdr(trace1)
    assert res1["total_learned_rules"] == 1
    assert len(trace1) == 0  # Cleared by 2-Pass ZDR

    trace2 = {
        "fault_signature": "THERMAL_DRIFT",
        "residual_error": 1.5,
        "applied_damping": 1.35,
        "recovery_converged": True,
    }
    res2 = distiller.distill_before_zdr(trace2)
    assert res2["total_learned_rules"] == 2
    assert len(trace2) == 0  # Cleared by 2-Pass ZDR


def test_ui_preference_ingestion():
    distiller = SanitizedSkillDistiller()
    res = distiller.ingest_ui_preference_event(
        {
            "param_key": "vram_warn_threshold_gb",
            "new_value": 47.5,
        }
    )
    assert res["status"] == "PREFERENCE_ABSORBED"
    assert distiller.human_preferences["vram_warn_threshold_gb"] == 47.5

    stream = HITLPreferenceStream()
    s_res = stream.record_preference_event("control_preferences", "preferred_brain", 4)
    assert s_res["status"] == "PREFERENCE_RECORDED"
