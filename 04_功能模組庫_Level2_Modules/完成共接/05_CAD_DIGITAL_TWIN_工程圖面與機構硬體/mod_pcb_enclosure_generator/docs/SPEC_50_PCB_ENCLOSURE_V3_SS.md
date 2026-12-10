# SPEC-50 :: PCB ENCLOSURE & DUAL-TRACK STEP/STL GENERATOR (V3-SS)

## Table 1 :: Lifecycle allocation and FMEDA defense matrix

| Stage | Core module | Budget / gate | Failure mode | Hard defense |
| :-- | :-- | :-- | :-- | :-- |
| Phase 1 Ingress | `step_enclosure_v3_kernel.py` | Zero extra VRAM, finite check | Corrupt STEP, NaN dims | Reject with ValueError before allocation |
| Phase 2 TMR vote | `TMRGeometryVoter` | Confidence >= 0.95 | Non-manifold or hole drift | Median consensus, hold below 0.95 |
| Phase 3 Compute | `StepEnclosureV3Kernel` | VRAM < 50.0 GB, 1.35x damping | Slope tear, thin wall | Damping + wall floor 2.2 mm |
| Phase 4 Governance | `runner.py` | 3-Pass ZDR = 0.00 MB | Residual geometry in RAM | 0xAA -> 0x55 -> 0x00 + WORM SHA-256 |

## FMEDA targets
SPFM 99.42% / LFM 94.15% / PMHF 4.8 FIT.
