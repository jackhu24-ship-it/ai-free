# SPEC M320_CHLOE_CONTEXT_DUB

Global context graph and register-aware multilingual subtitle engine.
Flow: Pass-1 global scan (hierarchy matrix, glossary locks) -> Pass-2 context-locked translation -> Human Gate (<= 8%) -> ZDR.

Diagrams: see `diagrams/01..04`.

## Table 1: Phase defense matrix
| Phase | Task | Engine | Limit | Defense |
|---|---|---|---|---|
| 1 Ingress | load script, clean control chars | CPU I/O, R:\ RAM disk | no project-disk writes | UTF-8 sanitize |
| 2 Pass-1 | hierarchy matrix + glossary | Rust LLM / Ollama | VRAM <= 50 GB | glossary lock; ASCII mode for official files |
| 3 Pass-2 | register damping + translation | Triton kernel (CUDA) or Python fallback | kernel <= 1.85 us (Triton only) | 1.35x damping; line <= 28 chars |
| 4 Governance | Human Gate + ZDR | HUD + audit | human gate <= 8% | 0xAA -> 0x00 wipe, residual 0 bytes |

## Human Gate rule
Segments with confidence < 0.88 are ranked ascending; at most floor(8% of N) are routed to review (minimum 1 if any risky segment exists). Overflow count is reported as `unreviewed_overflow` so risky lines are never hidden.

## Known limits
- Default translator is an identity stub; plug in a Rust LLM / Ollama callable via `translator=`.
- Confidence is heuristic (ambiguity markers, rank gap) until a real model score is wired in.
- R:\ is used when present; otherwise a temp dir is used.
- The 1.85 us gate is only enforced on the Triton/CUDA backend.
