---
name: mod-muse-cloud-hand
description: PHANToM Grid PG-MOD-107-MUSE-CLOUD-HAND (mod_muse_cloud_hand) — Meta Muse 雲端離線外手與安全卡控模組：Tier 2 雲端背景執行手，承接 24H 定時網頁巡檢（靜默規則）、跨站比價、信箱行事曆初篩草稿、Spaces 狀態看板；本地 Rust Tier 1A 二次覆核金額/日期/HTTPS 連結並 zeroize 清零。觸發語：Muse雲端外手、雲端外手、Muse巡檢、Muse比價、離線外手、mod_muse_cloud_hand、PG-MOD-107。
---

# PG-MOD-107-MUSE-CLOUD-HAND (`mod_muse_cloud_hand`)

> **Tier**: `SS-TIER` | **Domain**: `ORCHESTRATOR` (Drawer 01)
> **Module Path**: `04_功能模組庫_Level2_Modules/完成共接/01_ORCHESTRATOR_中樞調度與多代理協同/mod_muse_cloud_hand/`
> **統帥短呼叫語（Zero-Burden）**：`Muse外手`、`雲端外手巡檢`、`Muse幫我盯`、`Muse比價草稿`

## Core Capabilities

1. **Four-phase dispatch pipeline (Python)**:
   - Phase 1 Ingress: privacy opt-out + `ALWAYS_ASK` lock + nonce + forbidden-egress scan
     (local drive paths / private keys / `sk-` tokens / blanket-allow) + mandatory stop token + 8192-byte prompt cap
   - Phase 2 Staging: weekly-coefficient guard (local heuristic, trip at 0.80 for non-silent tasks)
   - Phase 3 Compute: `MANUAL_HANDOFF`/`SIMULATED` executor only — no public Muse-agent API exists;
     render a ticket for human paste into Muse, ingest the returned structured draft
   - Phase 4 Governance: injection circuit-break, silence rule, per-item URL/price filter, buffer zeroize
2. **Tier 1A Rust second verification** (`rust_tier1a/`): dispatch validation, fail-closed
   whole-ticket abort on bad price / non-HTTPS / non-finite / non-refundable, `zeroize` scratch wipe.
   Sandbox-verified 2026-12-11: `cargo +stable-x86_64-pc-windows-gnullvm test` 5/5 PASS (Rule 257: never build on G:).
3. **Routing**: Rust hard compute -> Tier 1A; local sensitive/chat/vision -> Ollama;
   real-browser background patrol -> Tier 2 Muse drafts; sanitized cross-review -> Tier 3 free cloud;
   paid cloud Tier 4 only as commander-approved last resort.

4. **球球 swarm membership (Python)**:
   - `src/agent_member.py`: `MuseAgentMember` （球球， agent_id `mod_muse_cloud_hand.qiuqiu`, Tier 2) + `AgentRoster`
   - `dispatch()` async path; `prepare_ticket()` -> human runs in Muse -> `ingest_returned_draft()` governance path
   - Card: `config/agent_card.yaml`; roster factory: `AgentRoster.with_qiuqiu()`

## Verification Commands
```bash
cd 04_功能模組庫_Level2_Modules/完成共接/01_ORCHESTRATOR_中樞調度與多代理協同/mod_muse_cloud_hand
python tests/test_closure.py
python tests/run_test_task.py
```
Rust (NVMe sandbox copy only): `cargo +stable-x86_64-pc-windows-gnullvm test -- --nocapture` inside a sandbox copy of `rust_tier1a/`.
