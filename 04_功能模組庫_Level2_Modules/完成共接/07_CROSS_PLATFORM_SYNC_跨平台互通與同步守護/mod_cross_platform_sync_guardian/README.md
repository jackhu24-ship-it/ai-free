# PG-MOD-105 :: Cross-Platform Sync Guardian

> **Module**: PG-MOD-105-CROSS-PLATFORM-SYNC-GUARDIAN (alias MOD_CROSS_PLATFORM_SYNC_GUARDIAN_SS)
> **Purpose**: OpenCode 與 Antigravity 在同一母艦上互通、防覆蓋、互查。兩平台開工先讀對方回執，收工寫回自己回執並聯集併 `handoff.md`，封印雜湊驗漂移。
> **Safety**: stdlib-only CPU CLI；50GB VRAM fuse (nominal)；1.35x damping (nominal)；3-Pass ZDR，殘留 0.00 MB；Paid Cloud $0。

## Files

- `src/cross_platform_sync.py` — master kernel (identical deployment copy at `scripts/cross_platform_sync.py`)
- `src/runner.py` — thin runner delegating to the kernel CLI
- `docs/SPEC_105_CROSS_PLATFORM_SYNC_GUARDIAN.md` — spec-first contract
- `docs/TABLE_01_DEFENSE_MATRIX.md` — defense matrix
- `diagrams/01~04` — topology / sequence / FSM / security boundary
- `tests/test_cross_sync.py` — stdlib unittest (tempdirs only)

## Usage

```powershell
python scripts/cross_platform_sync.py --init
python scripts/cross_platform_sync.py --wakeup   --platform opencode
python scripts/cross_platform_sync.py --checkout --platform opencode
python scripts/cross_platform_sync.py --checkin  --platform opencode
python scripts/cross_platform_sync.py --verify   --platform antigravity
```

Store lives in `config/cross_sync/`: append-only `journal.jsonl`, per-platform
receipts, `active_lock.json` (TTL 1800 s), `seal.json`, `last_verify.json`.
If the mother repo (G:) is unreadable the kernel prints `[FAILSAFE]` and exits 3
with zero writes.
