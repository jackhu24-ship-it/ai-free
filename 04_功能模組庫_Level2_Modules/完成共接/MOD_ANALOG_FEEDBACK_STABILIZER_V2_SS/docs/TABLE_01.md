# TABLE 01 - RESOURCE AND DEFENSE MATRIX

Module: MOD_ANALOG_FEEDBACK_STABILIZER_V2_SS

Domain: EDGE_PHYSICS

| gate_id | gate_name | contract | enforced_in | observable_evidence | failure_type |
| --- | --- | --- | --- | --- | --- |
| G1 | Ingress completeness | all six required keys present | analog_feedback_kernel.AnalogSpec.from_dict | typed exception before any solve | AnalogSpecError |
| G2 | Numeric purity | bool and str rejected for every field | src/zdr_audit.guard_finite | typed exception | AnalogSpecError |
| G3 | Finite guard | NaN and Inf rejected | src/zdr_audit.guard_finite | typed exception | AnalogSpecError |
| G4 | Unity gain root exists | bracket on /T(jw)/ contains a sign change | AnalogFeedbackStabilizerSS._unity_gain_frequency | typed exception | AnalogSpecError |
| G5 | Phase margin | PM >= required_pm_deg (default 45) | _analyse and critic checkpoints | result.phase_margin_deg | informational |
| G6 | Q-point headroom | min(v_bias |  vcc - v_bias) above the safe fraction of vcc | _analyse | result.q_point_margin_v and q_point_warning | informational |
| G7 | Clipping count | output samples outside 0..vcc are counted not clamped away | phase3_compute | result.clipping_events | informational |
| G8 | Damping escalation | 1.35x applied with a recorded reason list when a critic fails | critic checkpoints | result.damping_applied and damping_reasons | informational |
| G9 | HIL source required | HIL_PHYSICAL without measurement_source is refused | AnalogFeedbackStabilizerSS.run | typed exception | AnalogHilError |
| G10 | Sample requirement | SIL_MOCK without samples is refused | AnalogFeedbackStabilizerSS.run | typed exception | ValueError |
| G11 | VRAM fuse | declared usage < 50 GB | zdr_audit.VramProbe | report.vram.limit_gb | VramBreakerError |
| G12 | VRAM honesty | NVML absent implies measured false and used_gb null | zdr_audit.VramProbe | report.vram.measured | informational |
| G13 | Zero PII distill | no sample values or identifiers in the distilled rule | AnalogFeedbackStabilizerSS.pre_zdr_distill | distilled record fields only | informational |
| G14 | 3-pass ZDR | 0xAA then 0x55 then 0x00 with byte scan residual 0 | zdr_audit.ZdrVault.wipe | report.zdr.residual_mb == 0.0 | ZdrError |
| G15 | WORM receipt | distilled skill appended with timestamp | phase4_governance | skill log line count increases | informational |
| G16 | Monotonic physics | PM decreases as second pole moves down and Miller multiplier grows with open loop gain | 04_tests_and_verification | asserted in Gate 1 | informational |

Rendered from 01_Specs/table1_resource_defense_matrix.csv
