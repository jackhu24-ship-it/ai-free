---
name: phantom-m320-chloe-context-dub
description: Run the PHANToM Grid M320 global-context subtitle engine. Pass-1 scans the whole script to build a speaker/listener hierarchy matrix and glossary locks; Pass-2 translates with 1.35x register damping; at most 8% of low-confidence lines go to the HUD Human Gate; a 2-Pass ZDR (0xAA -> 0x00) wipe closes the run. Use for "start global-context subtitles", translating demo scripts, or the 7-inch HUD M320 button.
---

# M320_CHLOE_CONTEXT_DUB

Module root: `G:\我的雲端硬碟\260803_opencode\04_功能模組庫_Level2_Modules\M320_CHLOE_CONTEXT_DUB\`

## Pre-flight rules
- No sentence is translated before Pass-1 completes (`ranks` + `glossary` locked first).
- Official Devpost / lablab.build output: `official_ascii_only=True` (non-ASCII is stripped; review the result, since stripping can leave gaps).
- Subtitle lines are wrapped at 28 characters.
- Work dir is `R:\phantom_temp\M320_<project>`; if `R:\` is absent the runner falls back to the system temp dir and reports it. Never write to the project tree.

## Steps
1. Ingress: `M320ChloeContextRunner._phase1_ingress`.
2. Pass-1: `_phase2_pass1_global(segs, ranks, glossary)`.
3. Pass-2: `_phase3_pass2_translate` (inject a Rust LLM / Ollama callable with `translator=`; the default is an identity stub). Segments with confidence < 0.88 are queued, capped at floor(8%) with a minimum of 1; any excess is reported as `unreviewed_overflow` and the HUD shows `AMBER_WARN`.
4. Governance: `_phase4_governance_zdr` wipes the work dir and writes a SHA-256 receipt to `assets/audit_receipts/`.

One call: `src/engine/hud_m320_route.py::run_one_click(...)`, or mount `build_router()` (POST `/api/m320/one-click-dub`).

## Verify
`python tests/test_closure.py` then `python tests/run_test_task.py`. The 1.85 us kernel gate is enforced only on the Triton/CUDA backend; the Python fallback is reported, not claimed.
