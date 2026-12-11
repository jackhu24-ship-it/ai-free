# SPEC :: PG-MOD-105 CROSS-PLATFORM SYNC GUARDIAN v1.0-SS

## 1. Problem
OpenCode edits the G: mother repo directly; Antigravity edits its own worktree copy.
Without a handshake protocol, each platform's session work is invisible to the other
and whole-file overwrites can silently erase the other side's handoff sections.

## 2. Contract (one kernel, two callers)
- Store: `config/cross_sync/` under the mother repo. Append-only `journal.jsonl`;
  `receipt_opencode.json` / `receipt_antigravity.json`; `active_lock.json`; `seal.json`.
- `wakeup`: print counterpart receipt + seal verdict + lock state; write own receipt. Exit 0.
- `checkout`: refuse (exit 2) if the other platform's lock is fresh (TTL 1800 s).
- `checkin`: antigravity union-merges missing `###` handoff sections into the mother
  (never overwrite); both sides re-seal (SHA-256 over 5 ledger files) and write receipts.
- `verify`: seal status + mother-vs-worktree drift over the Pawn-Sync whitelist
  (`config/pawn_sync_whitelist.json`), written to `last_verify.json`.
- Fail-safe: mother unreadable -> `[FAILSAFE]`, exit 3, zero writes.

## 3. Hard gates
- vram_limit_gb: 50.0 (nominal; stdlib CPU only)
- damping_factor: 1.35 (nominal)
- lock_ttl_sec: 1800
- zdr_passes: 3 (residual exactly 0.00 MB)
- paid_cloud: TRIPPED ($0) — no network, no third-party packages

## 4. Global wiring
- OpenCode: global `AGENTS.md` (C: config) + project `AGENTS.md` Rule pointer.
- Antigravity: `~/.gemini/AGENTS.md` pointer + `~/.gemini/config/hooks.json`
  group `phantom-cross-platform-sync` (SessionStart -> wakeup, PreInvocation -> wakeup).
- Both global AGENTS files carry the identical PG-MOD-105 section (append-synced;
  the SSOT binder's destructive symlink targets stay antigravity-side only).
