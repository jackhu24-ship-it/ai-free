# SPEC · MOD_CROSS_DOMAIN_SYNTHESIS_ENGINE

## Table 1 :: Lifecycle and defense matrix

| Stage | Gate | Failure mode | Defense |
| :-- | :-- | :-- | :-- |
| Phase 1 Ingress | Schema and finite check | Corrupt or NaN payload | Reject before allocation |
| Phase 2 Vote | TMR / rule consensus | Divergent result | Hold for commander gate |
| Phase 3 Compute | VRAM < 50.0 GB, 1.35x damping | Overflow or oscillation | Damped convergence |
| Phase 4 Governance | 3-Pass ZDR = 0.00 MB | Residual buffers | 0xAA -> 0x55 -> 0x00 + WORM |

## Gates
- `latency_us`: `1.85`
- `vram_gb`: `50.0`
- `damping`: `1.35`
- `zdr_passes`: `3`
