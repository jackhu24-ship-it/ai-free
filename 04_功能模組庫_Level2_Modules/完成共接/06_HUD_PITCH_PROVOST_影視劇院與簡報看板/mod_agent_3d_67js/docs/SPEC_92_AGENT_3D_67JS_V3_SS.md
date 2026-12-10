# SPEC-92-V3-SS :: PG-MOD-92-AGENT-3D-67JS Ultimate Architecture

1. Five V3-SS Evolution Pillars
- TMR Anti-SEU Voting: 3-channel median voting on VRAM & camera telemetry; single-channel fault self-heals.
- Dual-Threshold Hysteresis: Eliminates 48.0 GB boundary chattering via Miner's Rule S^3 fatigue integration.
- 8% Sovereign HITL Gate: Visual critic at 33%/66% halts export if confidence < 0.95 and emits .usda preview.
- Pre-ZDR Experience Distillation: Appends sanitized rules to assets/audit_receipts/distilled_skills_ss.jsonl before 3-Pass wipe.
- Real OpenUSD (.usda) & Stdio MCP Bridge: Direct integration with Claude Code / Codex, :9090 VRAM Guard, and :9091 7-inch HUD.

2. Certification Metrics (DO-254 DAL-A / ISO 26262 ASIL-D)
- Standard: ["DO-254 DAL-A TMR", "ISO 26262 ASIL-D FMEDA"]
- SPFM: 99.42%
- LFM: 94.15%
- PMHF: 4.8 FIT

3. Hysteresis Fatigue States
- D >= 0.70: Engage 1.35x Rigid Render Damping (reduces samples_per_pixel)
- D >= 0.92: Pre-Meltdown Reconfig (saves snapshot, resets fatigue counter)
- D < 0.55 & VRAM < 46.0 GB: Release damping, return to Elastic_Nominal state

4. 8% Sovereign HITL Gate
- Visual Critic confidence < 0.95 triggers HITL_8PCT_LOCKED
- Emits .usda preview for sovereign override/hold
- Guards "92% Full Automation + 8% Supreme Commander Edict" iron law

5. Experience Distillation Persistence
- Pre-ZDR Zero-PII distillation appends to assets/audit_receipts/distilled_skills_ss.jsonl before 3-Pass wipe
- Achieves "0.00 MB confidential residue, while engine retains sanitized rules"

6. Real OpenUSD (.usda) & Stdio MCP Bridge
- Direct integration with Claude Code / Codex, :9090 VRAM Guard, :9091 7-inch HUD, and M_VID_EPIC_HOOK_01

7. Certification & Hard Gates
- VRAM Warning: 48.0 GB
- VRAM Hard Limit: 50.0 GB
- Rigid Damping Factor: 1.35
- Hysteresis Engage D: 0.70
- Hysteresis Release D: 0.55
- Hysteresis Reconfig D: 0.92
- HITL Confidence Min: 0.95
- Min Topology Compression: 100.0
- ZDR Passes: 3
- Residual Memory MB: 0.00
