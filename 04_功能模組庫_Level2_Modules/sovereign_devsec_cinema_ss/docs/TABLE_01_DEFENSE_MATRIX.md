# TABLE 01 :: Full-Lifecycle Resource Allocation & Defense Matrix

| Phase | Core Module / Kernel | Resource & SLA Spec | Critical Failure / Attack Mode | Hard Gate Standard | Damping & Recovery Strategy |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Phase 1: Ingress | Ingress Sentinel & Data Isolator | Dispatch <= 1.85 us; Pure ASCII; <= 5 visual nodes | Prompt injection via logs/audio; CJK drift; node clutter | 100% Data-vs-Instructions isolation; nodes <= 5 | Immediate ERR_INJECTION_BLOCKED E-STOP & ZDR wipe |
| Phase 2: Staging | Forensics & Dual-Diff Arbiter | Commit-pinned lockfile; failing assertion; dual-diff | Unintended side effects; self-merge bypass | Dual-diff intent match; confidence >= 0.95 | confidence < 0.95 locked as HITL_APPROVAL_REQUIRED |
| Phase 3: Compute | TMR Voter & 60FPS Cinema Kernel | DO-254 DAL-A TMR; 1920x1080 60FPS; 80% Title Safe | SEU bit-flip; VRAM >= 50.0 GB; tiny 7-inch viewport font | SPFM 99.42%, LFM 94.15%, PMHF 4.8 FIT; VRAM < 50GB | TMR majority self-heal; 1.35x damping; >= 50GB E-STOP |
| Phase 4: Governance | Pre-ZDR Distiller & 3-Pass DoD Vault | Pre-ZDR rule distillation; 0xAA -> 0x55 -> 0x00 wipe | Confidential data residue in RAM; tampered audit logs | Transient memory residual == 0.00 MB; WORM SHA-256 | Strip PII to distilled_skills_ss.jsonl & zero buffer |
