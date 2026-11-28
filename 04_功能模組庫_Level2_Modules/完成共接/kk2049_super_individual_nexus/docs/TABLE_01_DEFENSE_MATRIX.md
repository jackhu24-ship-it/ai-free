# TABLE 01 :: PG-MOD-58-KK2049-SUPER-INDIVIDUAL Defense & Architecture Matrix

| Gate ID | Architecture Tier | Trigger / Fault Condition | Deterministic Defense Action | Damping / Cost | Residual Memory |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **GATE-01** | Tier 1: Planning & Reflexion | Intermediate API failure or constraint conflict | Trigger Reflexion self-correction & replan fallback path | `1.35x` Damping | `0.00 MB` (2-Pass ZDR) |
| **GATE-02** | Tier 1: Action & HITL Guardrail | High-risk action (fund transfer / DB drop / contract) | Pause execution at 8% HITL Gate for Commander approval | `100%` Intercept | `0.00 MB` (2-Pass ZDR) |
| **GATE-03** | Tier 2: Multi-Agent Topologies | Hierarchical, Pipeline, or Bot-to-Bot disagreement | Enforce quorum arbitration & isolate faulted worker | `0%` Split-Brain | `0.00 MB` (2-Pass ZDR) |
| **GATE-04** | Tier 3: DAG Bounding & Hybrid | Infinite loop (`loop_count >= 5`) or VRAM `>= 50GB` | Trip deterministic DAG circuit breaker & local SLM fallback | `<= 1.85 us` | `0.00 MB` (2-Pass ZDR) |
| **GATE-05** | Tier 1+3: Memory & TAO Trace | Cycle closure with PII in raw context | Stage sanitized TAO lesson into long-term vault then wipe `0xAA->0x00` | `$0` Local SLM | `0.00 MB` (2-Pass ZDR) |
