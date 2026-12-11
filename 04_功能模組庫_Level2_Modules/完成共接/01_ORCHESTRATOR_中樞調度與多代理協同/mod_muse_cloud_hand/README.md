# PG-MOD-107-MUSE-CLOUD-HAND (mod_muse_cloud_hand)

Meta Muse Cloud Execution Hand — Tier 2 controlled external hand for PHANToM Grid.
Tier: SS-TIER | Version: v1.0-SS | Domain: ORCHESTRATOR (Drawer 01)

## Positioning (honest boundary)

Meta Muse (personal agent app, muse.ai / iOS / Android) runs in its own cloud
Secure VM. There is **no public API in this module** for dispatching tasks into
that VM. Phase 3 is therefore an explicit **MANUAL_HANDOFF / SIMULATED executor**:
this module validates, sanitizes, renders a dispatch ticket, and verifies the
returned draft locally. A human pastes the ticket into Muse and brings back the
structured result. Never claim autonomous API dispatch.

Cost routing (local policy, not Meta-published quotas):

| Tier | Node | Role |
| :--- | :--- | :--- |
| 1A | Local Rust | Heavy compute, module build, verification, ZDR wipe |
| 1B | Local Ollama | Daily chat, vision, sensitive local drafts |
| 2 | Meta Muse (free tier first) | 24h background web patrol, price compare, inbox triage drafts, Spaces boards |
| 3 | Free cloud LLM | Cross-model review on sanitized specs only |
| 4 | Paid cloud LLM | Last resort only, commander-approved |

## Hard gates

- Privacy opt-out required (`privacy_opt_out=True`); permission locked to `ALWAYS_ASK`.
- Every dispatch must contain a mandatory stop token (e.g. stop-before-checkout,
  send-nothing, silent-if-no-change).
- Forbidden egress: local drive paths, private keys, `sk-...` tokens, blanket-allow phrases.
- Prompt byte cap 8192 (local policy); weekly-coefficient guard at 0.80 is a local
  heuristic estimate read from the Muse app usage page, not an official Meta number.
- Muse output is an intern draft: money / dates / stock / URLs must pass local
  verification (Python Phase 4 first filter, Rust Tier 1A fail-closed second check)
  before any local write, send, or payment. Residual ZDR buffer must read zero.

## Drawer topology

| Drawer | Purpose |
| :--- | :--- |
| `docs/` | Spec-first whitepaper (four charts + one matrix), incl. corrections vs the received draft |
| `diagrams/` | Four pure-ASCII Mermaid charts |
| `spec/` | Module contract + routing policy (YAML) |
| `src/` | Four-phase runner, manual-handoff ticket bridge, dual-stream adapter, ZDR audit |
| `tests/` | Gate 1 closure tests + Gate 2 black-box task runner + task_spec.yaml |
| `rust_tier1a/` | Tier 1A Rust dispatch/verify bridge (source only; see its README for build status) |

## Swarm member: 球球 (QiuQiu)

The commander's registered Muse agent **球球** is enrolled as a Python swarm
member via `src/agent_member.py` (`MuseAgentMember` + `AgentRoster`), card in
`config/agent_card.yaml` (agent_id `mod_muse_cloud_hand.qiuqiu`, Tier 2).
Members dispatch through the roster; the real (manual-handoff) path is
`prepare_ticket()` -> human runs it inside 球球 -> `ingest_returned_draft()`
re-verifies locally before anything is trusted. No dispatch API is claimed.

## Verification

```bash
python tests/test_closure.py
python tests/run_test_task.py
```

Python suites are dependency-free (CPython 3.9+). The Rust bridge is verified in
the NVMe sandbox (`cargo +stable-x86_64-pc-windows-gnullvm test`, 5/5 PASS,
2026-12-11) and is never built on G: (Rule 257).
