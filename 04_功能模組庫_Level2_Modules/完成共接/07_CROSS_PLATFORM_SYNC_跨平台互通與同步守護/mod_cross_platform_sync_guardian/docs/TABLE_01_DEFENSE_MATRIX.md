# TABLE 01 :: Defense Matrix (PG-MOD-105)

| # | Threat | Defense | Verdict |
|---|--------|---------|---------|
| 1 | Both platforms edit mother concurrently | `active_lock.json` TTL 1800s; second checkout exits 2 | BLOCK |
| 2 | Whole-file handoff overwrite erases sections | checkin union-merges only missing `###` sections; journal append-only | BLOCK |
| 3 | Silent drift mother vs antigravity worktree | seal SHA-256 (5 files) + `--verify` whitelist drift audit | DETECT |
| 4 | G: DriveFS unreadable mid-session | probe read before any write; `[FAILSAFE]` exit 3, zero writes | FAIL-SAFE |
| 5 | Stale lock deadlocks the other platform | TTL expiry (1800 s) auto-releases | RECOVER |
| 6 | Receipt forgery across platforms | each side writes only its own receipt file; wakeup reads counterpart's | ISOLATE |
| 7 | Kernel copies diverge (src vs scripts/) | byte-identical deployment copy, SHA verified at install | DETECT |
| 8 | Cost/network dependency | stdlib only, $0, no network | NONE |
