# TABLE 01 :: PoE V3-SS Resource Allocation & Defense Matrix

| Phase | Component | Hard Gate | Damping / Recovery |
|---|---|---|---|
| Phase 1 Ingress | poe_topology_arbitrator.py | 25kOhm [23.75..26.25], <=100m cable, VLAN isolated | Reject passive short/open; 85..100m -> 100Mbps |
| Phase 2 Staging | poe_budget_rules.yaml | Budget <= 120.0W (warn >= 96.0W), VRAM < 50.0 GB | 1.35x low-priority port power shedding |
| Phase 3 Compute | deterministic_zdr_kernel.py | TMR 2-of-3 vote, D < 0.92, conf >= 0.95 | SEU heal; Hysteresis 1.35x damp; HITL_8PCT_LOCKED |
| Phase 4 Governance | runner.py + usd_exporter.py | 0.00 MB residue, Zero-IP/MAC JSONL, WORM SHA-256 | Pre-ZDR scrub + 3-Pass 0xAA->0x55->0x00 |
