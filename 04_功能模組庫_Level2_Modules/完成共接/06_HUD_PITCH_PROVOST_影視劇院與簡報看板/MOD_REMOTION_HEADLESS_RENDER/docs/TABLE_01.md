# TABLE 01 - RESOURCE AND DEFENSE MATRIX

Module: MOD_REMOTION_HEADLESS_RENDER

Domain: HUD_PITCH_PROVOST

| gate_id | gate_name | contract | enforced_in | observable_evidence | failure_type |
| --- | --- | --- | --- | --- | --- |
| G1 | Template freeze | SHA-256 over every template source file must equal seal digest | render_kernel.TemplateFreezer.verify | 64-hex digest in report.template.frozen_sha256 | TemplateTamperError |
| G2 | CSS async ban | No @keyframes / animation: / transition: / will-change: in template sources | render_kernel.TemplateFreezer.scan_css | report.template.css_violations == 0 | CSSAnimationBanError |
| G3 | Schedule schema | scenes must be a non-empty list of typed objects | render_kernel.ScheduleGate.parse | typed exception before any capture | ScheduleSchemaError |
| G4 | Path containment | template_name must not contain .. or path separators | render_kernel.ScheduleGate.parse | typed exception | ScheduleSchemaError |
| G5 | Time sanity | start_sec >= 0 and duration_sec > 0 | render_kernel.ScheduleGate.parse | typed exception | ScheduleSchemaError |
| G6 | Title safe arithmetic | 0.10 <= safe_y_norm <= 0.90 | render_kernel.ScheduleGate.parse | typed exception | SafeZoneViolationError |
| G7 | Title safe pixels | outer 10 percent band max luma <= 118 | runner._audit_title_safe | report.title_safe_audit[*].compliant | Remotion RenderError |
| G8 | Loudness ceiling | measured integrated LUFS <= -14.0 | ffmpeg_stitcher.measure_lufs + runner | report.loudness.measured_lufs | AudioLoudnessViolationError |
| G9 | Sovereign HITL | confidence >= 0.95 or human approval | render_kernel.ScheduleGate.parse | typed exception | SovereignHitlLockError |
| G10 | VRAM breaker | declared_vram_gb < 50.0 | render_kernel.check_vram | report.vram.limit_gb | VramCircuitBreakerError |
| G11 | Concurrency damping | 1.35x worker reduction on spike | render_kernel.damping_plan | report.damping.effective_workers | informational |
| G12 | TMR frame vote | 2-of-3 majority and 3-way split rejected | render_kernel.tmr_frame_vote | report.tmr.channels / vote | TMRConsensusFaultError |
| G13 | Frame integrity | captured == encoded == ffprobe nb_read_frames | runner.run | report.render.frames_captured vs frames_encoded | Remotion RenderError |
| G14 | Zero PII distill | no asset string or scene id in the skill record | render_kernel.distill_pre_zdr | report.distilled_skill.asset_strings_retained == 0 | RemotionGateError |
| G15 | 3-pass ZDR | 0xAA then 0x55 then 0x00 with byte scan residual 0 | zdr_audit.ZdrVault.wipe | report.zdr.residual_mb == 0.0 | ZdrError |
| G16 | Scratch purge | frame directory physically overwritten then removed | zdr_audit.overwrite_and_remove_dir | report.zdr_disk_bytes_overwritten > 0 | OS error |

Rendered from 01_Specs/table1_resource_defense_matrix.csv
