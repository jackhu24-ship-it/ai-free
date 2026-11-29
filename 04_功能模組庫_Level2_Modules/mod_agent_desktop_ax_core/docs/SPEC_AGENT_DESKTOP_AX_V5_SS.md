# SPEC-V5-SS: SOVEREIGN ACCESSIBILITY DESKTOP AGENT CORE
Module ID: MOD_AGENT_DESKTOP_AX_CORE_V5_SS
Tier: SS-TIER (SIL-VERIFIED / ASIL-D READY)
Standard: ISO 26262 ASIL-D / DO-254 DAL-A / MIL-STD-810H / DoD 5220.22-M

## Table 01: Resource Allocation & Hard Defense Matrix
| Phase | Component | Budget / SLA | Failure Mode | Hard Gate | Recovery / Damping |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Phase 1 Ingress | PII Redactor & Injection Guard | <= 1.85 us / 0 MB | Prompt injection, PII leak, destructive click | Block injection & high-risk keywords | Reject + Distill rule |
| Phase 2 Staging | Static Slot & TMR Voter | <= 50.0 GB hard ceiling | SEU bit-flip or OOM overflow | 2-of-3 TMR majority; VRAM < 50.0 GB | 1.35x Damping / Hard Fuse |
| Phase 3 Compute | Rust Macro / Tiered Router / MCP | 0-Token Rust first; 8 parallel windows | UI drift or confidence < 0.95 | Tree Diff verified; confidence >= 0.95 | Self-heal / Paid Cloud / 8% HITL Lock |
| Phase 4 Governance | Pre-ZDR Distiller & 3-Pass ZDR | 0.00 MB residual | Residual memory / unclosed weakref | 0xAA->0x55->0x00 + weakref == 0 + WORM SHA-256 | Emit WAL state & HUD frame |
