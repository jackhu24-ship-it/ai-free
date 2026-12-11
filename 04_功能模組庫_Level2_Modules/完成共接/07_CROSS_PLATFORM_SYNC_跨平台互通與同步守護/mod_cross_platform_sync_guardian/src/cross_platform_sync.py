#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PHANToM Grid PG-MOD-105 :: Cross-Platform Sync Guardian.

One stdlib-only kernel called by BOTH platforms (OpenCode + Antigravity):
  --wakeup    read the counterpart's last receipt, verify seal, report verdict
  --checkout  declare occupancy (blocks the other platform while fresh)
  --checkin   union-merge handoff sections, re-seal, write own receipt
  --verify    seal + mother-vs-worktree drift audit over Pawn-Sync whitelist
  --init      create store (config/cross_sync) and first seal

Fail-safe: if the mother repo (G:) is unreadable, print FAILSAFE and exit 3
without writing anything (learned from the 2026-12-11 DriveFS outage).
"""
import argparse
import hashlib
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_MOTHER = Path(r"G:\我的雲端硬碟\260803_opencode")
DEFAULT_WORKTREE = Path(
    r"C:\Users\user\.gemini\antigravity\worktrees\260803_opencode\lets_get_started"
)
SEAL_FILES = [
    "AGENTS.md",
    "handoff.md",
    "config/comprehensive_module_matrix.yaml",
    "config/global_module_activation.yaml",
    "config/intent_alias_router.yaml",
]
LOCK_TTL_SEC = 1800
PLATFORMS = ("opencode", "antigravity")


def now_iso() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def sha256_file(p: Path):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_json(p: Path):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return None


def write_json(p: Path, obj) -> None:
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, p)


def journal(store: Path, event: dict) -> None:
    with open(store / "journal.jsonl", "a", encoding="utf-8") as fh:
        fh.write(json.dumps(event, ensure_ascii=False) + "\n")


def compute_seal(mother: Path) -> dict:
    files = {}
    for rel in SEAL_FILES:
        p = mother / rel
        files[rel] = sha256_file(p) if p.is_file() else None
    return {"generated_at": now_iso(), "files": files}


def lock_fresh(lock) -> bool:
    if not lock:
        return False
    ts = lock.get("heartbeat_at") or lock.get("acquired_at")
    try:
        return (time.time() - datetime.fromisoformat(ts).timestamp()) < LOCK_TTL_SEC
    except Exception:
        return False


class Ctx:
    def __init__(self, args):
        self.mother = Path(args.mother)
        self.worktree = Path(args.worktree)
        self.store = Path(args.store) if args.store else self.mother / "config" / "cross_sync"
        self.platform = args.platform

    def ensure_store(self, create=False):
        if create:
            self.store.mkdir(parents=True, exist_ok=True)
            j = self.store / "journal.jsonl"
            if not j.exists():
                j.write_text("", encoding="utf-8")
        return self.store.is_dir()

    def receipt_path(self, platform):
        return self.store / f"receipt_{platform}.json"

    def counterpart(self):
        return "antigravity" if self.platform == "opencode" else "opencode"

    def seal_status(self):
        stored = load_json(self.store / "seal.json")
        if not stored:
            return "NO_SEAL", [], stored
        cur = compute_seal(self.mother)
        drift = [r for r in SEAL_FILES if cur["files"][r] != stored.get("files", {}).get(r)]
        return ("OK" if not drift else "DRIFT"), drift, stored


def cmd_init(ctx: Ctx) -> int:
    ctx.ensure_store(create=True)
    seal = compute_seal(ctx.mother)
    write_json(ctx.store / "seal.json", seal)
    journal(ctx.store, {"ts": now_iso(), "event": "init", "platform": ctx.platform,
                        "seal_files": len(seal["files"])})
    print(f"[INIT] store={ctx.store} seal_files={len(seal['files'])}")
    return 0


def cmd_wakeup(ctx: Ctx) -> int:
    if not ctx.ensure_store():
        print("[WAKEUP] store missing -> auto-init")
        cmd_init(ctx)
    other = ctx.counterpart()
    cp = load_json(ctx.receipt_path(other))
    status, drift, _ = ctx.seal_status()
    lock = load_json(ctx.store / "active_lock.json")
    held = lock if lock_fresh(lock) else None
    verdict = "HALT_LOCK_HELD" if held and held.get("platform") != ctx.platform else "PASS"
    if status == "DRIFT":
        verdict = "DRIFT_DETECTED"
    lines = [
        f"[WAKEUP:{ctx.platform}] verdict={verdict} seal={status}",
        f"  counterpart={other} last_receipt={json.dumps(cp, ensure_ascii=False) if cp else 'NONE'}",
        f"  seal_drift_files={drift}",
        f"  active_lock={json.dumps(held, ensure_ascii=False) if held else 'NONE'}",
    ]
    print("\n".join(lines))
    own = load_json(ctx.receipt_path(ctx.platform)) or {}
    own.update({"platform": ctx.platform, "last_wakeup_at": now_iso(),
                "verdict": verdict, "seal_status": status,
                "counterpart_last_seen": (cp or {}).get("last_checkin_at")})
    write_json(ctx.receipt_path(ctx.platform), own)
    journal(ctx.store, {"ts": now_iso(), "event": "wakeup", "platform": ctx.platform,
                        "verdict": verdict, "seal_status": status})
    return 0


def cmd_checkout(ctx: Ctx) -> int:
    ctx.ensure_store(create=True)
    lock = load_json(ctx.store / "active_lock.json")
    if lock_fresh(lock) and lock.get("platform") != ctx.platform:
        print(f"[CHECKOUT] HELD by {lock.get('platform')} since {lock.get('acquired_at')}")
        journal(ctx.store, {"ts": now_iso(), "event": "checkout_denied",
                            "platform": ctx.platform, "held_by": lock.get("platform")})
        return 2
    now = now_iso()
    write_json(ctx.store / "active_lock.json",
               {"platform": ctx.platform, "acquired_at": now, "heartbeat_at": now,
                "ttl_sec": LOCK_TTL_SEC, "scope": "all"})
    journal(ctx.store, {"ts": now_iso(), "event": "checkout", "platform": ctx.platform})
    print(f"[CHECKOUT] {ctx.platform} holds the mother repo (ttl {LOCK_TTL_SEC}s)")
    return 0


def union_merge_handoff(mother: Path, worktree: Path) -> int:
    """Prepend ### sections present in worktree handoff but absent in mother."""
    mp, wp = mother / "handoff.md", worktree / "handoff.md"
    if not wp.is_file() or not mp.is_file():
        return 0
    mtext = mp.read_text(encoding="utf-8", errors="replace")
    wtext = wp.read_text(encoding="utf-8", errors="replace")

    def sections(txt):
        out, cur = [], None
        for line in txt.splitlines(keepends=True):
            if line.startswith("### "):
                cur = [line]
                out.append(cur)
            elif cur is not None:
                cur.append(line)
        return out

    new = [s for s in sections(wtext)
           if s and s[0].strip() not in mtext]
    if not new:
        return 0
    lines = mtext.splitlines(keepends=True)
    anchor = next((i for i, l in enumerate(lines)
                   if l.startswith("## ") and "Ground Truth" in l), 0)
    insert_at = anchor + 1
    block = "".join("".join(s) + "\n" for s in new)
    lines.insert(insert_at, "\n" + block)
    mp.write_text("".join(lines), encoding="utf-8", newline="\n")
    return len(new)


def cmd_checkin(ctx: Ctx) -> int:
    ctx.ensure_store(create=True)
    lock = load_json(ctx.store / "active_lock.json")
    merged = 0
    if ctx.platform == "antigravity":
        merged = union_merge_handoff(ctx.mother, ctx.worktree)
    seal = compute_seal(ctx.mother)
    write_json(ctx.store / "seal.json", seal)
    own = load_json(ctx.receipt_path(ctx.platform)) or {}
    own.update({"platform": ctx.platform, "last_checkin_at": now_iso(),
                "merged_handoff_sections": merged,
                "seal_generated_at": seal["generated_at"]})
    write_json(ctx.receipt_path(ctx.platform), own)
    journal(ctx.store, {"ts": now_iso(), "event": "checkin", "platform": ctx.platform,
                        "merged_handoff_sections": merged})
    if lock and lock.get("platform") == ctx.platform:
        (ctx.store / "active_lock.json").unlink(missing_ok=True)
    print(f"[CHECKIN] {ctx.platform} merged_handoff_sections={merged} seal_updated=True")
    return 0


def cmd_verify(ctx: Ctx) -> int:
    ctx.ensure_store(create=True)
    status, drift, _ = ctx.seal_status()
    wl = load_json(ctx.mother / "config" / "pawn_sync_whitelist.json") or {}
    allow = wl.get("allow") or []
    deny_dirs = set(wl.get("deny_dirs") or [])
    deny_suf = tuple(wl.get("deny_suffixes") or [])

    limit = getattr(ctx, "verify_limit", 0) or 0

    errors = []

    def collect(base: Path):
        out = {}
        for rel in allow:
            if limit and len(out) >= limit:
                break
            p = base / rel
            if p.is_file():
                try:
                    out[rel] = sha256_file(p)
                except OSError:
                    errors.append(str(p))
            elif p.is_dir():
                for dp, dns, fns in os.walk(p):
                    dns[:] = [d for d in dns if d not in deny_dirs]
                    for fn in fns:
                        if fn.endswith(deny_suf):
                            continue
                        fp = Path(dp) / fn
                        try:
                            out[str(fp.relative_to(base))] = sha256_file(fp)
                        except OSError:
                            errors.append(str(fp))  # unreadable entry: skip, never crash
                            continue
                        if limit and len(out) >= limit:
                            break
                    if limit and len(out) >= limit:
                        break
        return out

    mfiles = collect(ctx.mother)
    wfiles = collect(ctx.worktree) if ctx.worktree.is_dir() else {}
    differ = sorted(k for k in mfiles.keys() & wfiles.keys()
                    if mfiles[k] != wfiles[k])
    only_m = sorted(mfiles.keys() - wfiles.keys())
    only_w = sorted(wfiles.keys() - mfiles.keys())
    report = {"ts": now_iso(), "platform": ctx.platform, "seal_status": status,
              "seal_drift_files": drift,
              "counts": {"mother_files": len(mfiles), "worktree_files": len(wfiles),
                         "differ": len(differ), "only_mother": len(only_m),
                         "only_worktree": len(only_w)},
              "differ_sample": differ[:20], "only_mother_sample": only_m[:20],
              "only_worktree_sample": only_w[:20],
              "partial": bool(limit), "unreadable_skipped": len(errors),
              "unreadable_sample": errors[:10]}
    write_json(ctx.store / "last_verify.json", report)
    print(f"[VERIFY] seal={status} drift={drift} counts={json.dumps(report['counts'])}")
    print(f"  differ_sample={report['differ_sample']}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="PG-MOD-105 Cross-Platform Sync Guardian")
    ap.add_argument("mode", choices=["init", "wakeup", "checkout", "checkin", "verify"])
    ap.add_argument("--platform", choices=list(PLATFORMS), default="opencode")
    ap.add_argument("--mother", default=str(DEFAULT_MOTHER))
    ap.add_argument("--worktree", default=str(DEFAULT_WORKTREE))
    ap.add_argument("--store", default=None)
    ap.add_argument("--verify-limit", type=int, default=0,
                    help="cap files hashed per side in verify (0 = all)")
    args = ap.parse_args(argv)
    ctx = Ctx(args)
    ctx.verify_limit = args.verify_limit
    try:
        if not (ctx.mother / "AGENTS.md").is_file():
            raise OSError(f"mother unreadable: {ctx.mother}")
        # probe readability of the seal anchor (fail-safe on DriveFS outage)
        sha256_file(ctx.mother / "AGENTS.md")
    except OSError as exc:
        print(f"[FAILSAFE] mother repo unreadable, refusing to write: {exc}")
        return 3
    fn = {"init": cmd_init, "wakeup": cmd_wakeup, "checkout": cmd_checkout,
          "checkin": cmd_checkin, "verify": cmd_verify}[args.mode]
    return fn(ctx)


if __name__ == "__main__":
    sys.exit(main())
