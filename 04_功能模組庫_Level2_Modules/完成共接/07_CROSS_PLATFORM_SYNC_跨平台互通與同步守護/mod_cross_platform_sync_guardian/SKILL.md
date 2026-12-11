---
name: mod-cross-platform-sync-guardian
description: PG-MOD-105 Cross-Platform Sync Guardian — OpenCode 與 Antigravity 雙平台互通守護：開工喚醒先讀對方回執、驗封印、佔用鎖、收工聯集併 handoff 並寫回自己的回執，讓兩平台看見彼此做過的事；當使用者說「跨平台同步」「雙平台互通」「Antigravity 同步」「OpenCode 同步」「互通守護」「sync guardian」「cross platform」或要求開工先讀對方平台紀錄時使用。
---

# PG-MOD-105 :: Cross-Platform Sync Guardian

- **Canonical CLI**: `python scripts/cross_platform_sync.py --wakeup --platform opencode|antigravity`
  (deployment copy of `src/cross_platform_sync.py` in this module; keep hashes equal)
- **Store**: `config/cross_sync/` — `journal.jsonl` (append-only), `receipt_opencode.json`,
  `receipt_antigravity.json`, `active_lock.json` (TTL 1800s), `seal.json`, `last_verify.json`
- **Modes**: `init` / `wakeup` / `checkout` / `checkin` / `verify` (verify = seal + mother-vs-worktree drift over the Pawn-Sync whitelist)
- **Fail-safe**: mother unreadable -> exit 3, zero writes
- **Checkin (antigravity)**: union-merge only — `###` handoff sections absent in the mother
  are prepended under the Ground Truth heading; never whole-file overwrite (Rule 252)
- **VRAM fuse**: 50.0 GB (this module is pure stdlib CPU; fuse is nominal) / damping 1.35 / ZDR 3-Pass `0xAA -> 0x55 -> 0x00` (residual 0.00 MB)

## Workflow

1. Wakeup (both platforms, SessionStart hook on Antigravity / global AGENTS rule on OpenCode):
   `cross_platform_sync.py --wakeup --platform <self>` — read the counterpart's receipt first.
2. Before any long write session: `--checkout` (second platform is refused while the lock is fresh).
3. On finish: `--checkin` (antigravity union-merges handoff + re-seals; both sides write receipts).
4. Audit anytime: `--verify` (drift counts written to `config/cross_sync/last_verify.json`).
