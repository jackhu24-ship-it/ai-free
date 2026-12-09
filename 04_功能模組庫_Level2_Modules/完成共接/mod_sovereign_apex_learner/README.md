# PG-MOD-103-SOVEREIGN-APEX-LEARNER (mod_sovereign_apex_learner)

Sovereign Apex Self-Evolving Learning and Zero-Residue Governance Core.
Tier: SS-TIER.

Four learning channels: external ingestion, gap self-bootstrap, idle counterfactuals, HITL co-learning.

Hard gates:

- Ingress latency <= 1.85 us and axiom whitelist enforcement.
- VRAM hard circuit breaker at 50.0 GB.
- 1.35x rigid damping and hysteresis pre-meltdown downshift with a 92/8 sovereign gate.
- Pre-ZDR zero-PII skill distillation and 3-Pass ZDR wipe (0xAA -> 0x55 -> 0x00, 0.00 MB residual) with a SHA-256 WORM receipt.

## Drawer topology

| Drawer | Purpose |
| :--- | :--- |
| `docs/` | Spec-first whitepaper and defense matrix |
| `diagrams/` | Four pure-ASCII Mermaid charts |
| `src/` | Track A runner plus Track B engines and kernels |
| `tests/` | Gate 1 whitebox closure and Gate 2 black-box chaos |
| `assets/` | Rule 65 1920x1080 cover and WORM audit vault |
| `config/` | Hard gates and RTM traceability |
| `act1_make_drawers.py` | Idempotent drawer anchor |
| `act2_write_specs.py` | SPEC regenerator |

## Verification

```bash
python tests/test_closure.py
python tests/run_test_task.py
```
