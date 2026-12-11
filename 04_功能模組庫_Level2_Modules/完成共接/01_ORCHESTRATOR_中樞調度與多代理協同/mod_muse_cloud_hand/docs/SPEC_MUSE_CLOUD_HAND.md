# PG-MOD-107-MUSE-CLOUD-HAND — Spec-First Whitepaper (Four Charts + One Matrix)

Module: `mod_muse_cloud_hand` | Domain: `ORCHESTRATOR` | Drawer: `01_ORCHESTRATOR_中樞調度與多代理協同`
Path (corrected): `04_功能模組庫_Level2_Modules/完成共接/01_ORCHESTRATOR_中樞調度與多代理協同/mod_muse_cloud_hand/`

## 0. Corrections vs the received drafts (not copied wholesale)

| # | Draft claim / defect | Correction in this module |
| :--- | :--- | :--- |
| 1 | Path `04_功能模組庫_Level2_Modules/mod_muse_cloud_hand/` (root loose file) | Rule 285 + Rule 272 path: `.../完成共接/01_ORCHESTRATOR_.../mod_muse_cloud_hand/`; same fix for `rust_tier1a/` |
| 2 | Implied programmatic dispatch into Muse Secure VM (`vm_executor`) | No public Muse-agent dispatch API is claimed. Phase 3 = `MANUAL_HANDOFF` ticket rendering + returned-draft ingestion (`src/manual_handoff.py`); simulated executor is labelled simulated |
| 3 | VM spec "~2 vCPU / 8GB RAM" | Removed. Meta does not publish it in the sources checked; no invented hardware numbers |
| 4 | Weekly quota "0.04" presented as fact | Labelled local heuristic: caller estimates the ratio from the Muse app usage page. Free-tier amount is not officially published |
| 5 | Python imports `from src...` / `from tests...` with no packages or bootstrap | `src/__init__.py` + `tests/__init__.py` + sys.path bootstrap in both test scripts; suites run as plain scripts |
| 6 | Prompt length claimed in table but never enforced in code | Enforced: 8192-byte cap in Phase 1 |
| 7 | Rust draft never validates the dispatch request (only the response) | Added `validate_dispatch`: privacy opt-out, `ALWAYS_ASK`, nonce, stop token, forbidden egress |
| 8 | Rust draft first branch silently falls through for non-critical audit flags | Restructured fail-closed order: circuit status -> critical flags -> silence -> unexpected status -> human-confirm -> ZDR -> per-item checks |
| 9 | Python drops anomalous items one-by-one; Rust draft aborted whole ticket | Intentional defence-in-depth, now documented: Python = first filter, Rust = fail-closed whole-ticket abort |

Charts: see `diagrams/01_system_topology.mmd`, `02_sequence.mmd`, `03_fsm.mmd`, `04_security.mmd`.

## Chart 4 summary — security boundary

Trusted zone (local keys, Rust cores, module library) is physically separated from the
untrusted cloud/web zone by sanitizer + stop-token hard lock. Local private keys and
drive paths never enter Tier 2. Muse output (money/dates/links) is an intern draft
until local verification signs it.

## Table 1 — phase resources, trip conditions, fallbacks

| Phase | Executor | Core metric / quota | Trip condition | Automatic defence / fallback |
| :--- | :--- | :--- | :--- | :--- |
| 1 Ingress | Local Python/Rust gate | Prompt <= 8192 bytes; >=1 mandatory stop token; nonce >= 8 chars | Missing stop token, privacy not opted out, permission not `ALWAYS_ASK`, forbidden egress pattern | Reject before any cloud spend; zero cloud quota consumed |
| 2 Staging | Local + app usage page | Caller-estimated weekly ratio; warn >= 0.80 | Ratio >= 0.80 and task is not silent-mode | Block non-silent heavy exploration; keep silent patrols only |
| 3 Compute | Muse Secure VM (manual handoff) | Free-tier weekly allowance (amount unpublished by Meta) | Site block x2, timeout, page prompt-injection | No-change -> silent sleep; blocked site -> local manual handling; injection -> circuit open |
| 4 Governance | Local Rust/Python + ZDR | 100% of money/date/URL fields verified; ZDR residual 0 bytes in scratch | Injection flag, unexpected status, bad price/URL, weak-ref or buffer residue | Fail-closed abort, buffer zeroize, SHA-256 audit receipt |

## Task templates (hand-off phrasing, copy-ready)

- A. Silent patrol: "08:00 daily check [target URL/channel] prices and notices. If nothing
  changed, do not notify me (沒有變化就不要通知我). Only on change, send a before/after
  table with original URLs."
- B. Inbox triage draft: "Review only the last 7 days from [sender/keyword]; table every
  deadline/amount/to-do with the original mail link. Draft only — 不要寄出任何東西."
- C. Price compare: "Search [shop list] for [model], budget [amount], refundable sellers only;
  top-3 lowest with shipping and product links. Stop before checkout (結帳前停下來)."

## Honest status at sealing

- Python track: implemented and verified by `tests/test_closure.py` + `tests/run_test_task.py`.
- Rust track: **verified 2026-12-11** — sandbox copy built with the
  `stable-x86_64-pc-windows-gnullvm` toolchain (installed via rustup after GNU/MSVC
  host linkers proved absent); `cargo test` 5/5 PASS, `cargo run` demo PASS.
  Rule 257 kept throughout: no cargo execution on G:.
- Muse track: manual handoff only (no dispatch API). Commander account registered
  2026-12-11 (agent name 球球): training opt-out OFF, connector+web permissions
  ALWAYS_ASK, free plan 0% used (reset 2026-12-18), 1B bonus tokens redeemed.
  First real ticket (2026-12-11): daily 07:00 silent patrol of muse.ai created in
  球球's scheduler (next run 2026-12-12); baseline read was blocked, disclosed by
  球球 — notifications begin only after a successful baseline. See
  `docs/FIRST_TICKET_20261211.md` and `docs/REGISTRATION_CHECKLIST.md`.
