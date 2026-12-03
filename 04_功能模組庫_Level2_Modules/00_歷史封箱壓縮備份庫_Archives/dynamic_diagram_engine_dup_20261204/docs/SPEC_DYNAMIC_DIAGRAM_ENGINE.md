# SPEC · PG-MOD-31-DYNAMIC-DIAGRAM

## Table 1 :: Lifecycle and defense matrix

| Stage | Gate | Failure mode | Defense |
| :-- | :-- | :-- | :-- |
| Phase 1 Ingress | Schema and finite check | Corrupt or NaN payload | Reject before allocation |
| Phase 2 Vote | TMR / rule consensus | Divergent result | Hold for commander gate |
| Phase 3 Compute | VRAM < 50.0 GB, 1.35x damping | Overflow or oscillation | Damped convergence |
| Phase 4 Governance | 3-Pass ZDR = 0.00 MB | Residual buffers | 0xAA -> 0x55 -> 0x00 + WORM |

## Gates
- `resolution`: `3840x2160 (4K Billboard) / Responsive Vector`
- `fps`: `60`
- `title_safe_ratio`: `0.8`
- `negative_space_ratio`: `0.35`
- `max_cognitive_nodes`: `5`
- `palette_restraint`: `85% Neutral / 10% Structure / 5% Accent`
- `zdr_wipe_passes`: `2`
