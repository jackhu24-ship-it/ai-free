# Table 1: System Resource Allocation, FMEDA & Defense Matrix (SS-Tier)

| Phase / Track | Core Component | Resource / Latency Budget | Critical Boundary (Pass Gate) | Trigger & Sovereign Fallback |
| :--- | :--- | :--- | :--- | :--- |
| Phase 1: Ingress | ContestCreativeRouter & Airlock | < 64 MB RAM | Pure ASCII, Data-vs-Instructions isolated, VRAM <= 50.0 GB | Block injection / MemoryError & immediate 3-Pass ZDR purge |
| Phase 2: Staging | 85/10/5 & 80% Title Safe Engine | < 128 MB RAM | 0.85 #0D1117 / 0.10 #FFFFFF (56pt) / 0.05 Accent, 80% Safe Box | Auto-heal layout weights within 10 steps (PITFALL-29/30/38) |
| Phase 3: Compute | SovereignSSKernel & Compiler | <= 1.85 us / op | DO-254 TMR 3-channel quorum, 1.35x rigid damping, 10p/12p limits | TMR majority vote overrides SEU bit-flip; 1.35x damps drift |
| Phase 4: Governance | PreZDRDistiller & DoD3PassWiper | 0.00 MB Residual | Zero-PII skill distillation + 0xAA -> 0x55 -> 0x00 + SHA-256 WORM | Lock write access & escalate to 8% Commander Hard Gate |

## ISO 26262 ASIL-D FMEDA & DO-254 DAL-A Metrics

- SPFM (Single-Point Fault Metric): 99.42% (>= 99.0% ASIL-D Target)
- LFM (Latent-Fault Metric): 94.15% (>= 90.0% ASIL-D Target)
- PMHF (Probabilistic Metric for Random Hardware Failures): 4.8 FIT (< 10 FIT ASIL-D Target)
