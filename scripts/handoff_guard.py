"""PHANToM Grid :: Handoff Truth-Source Integrity Guard (PITFALL-111 / Rule 252)

Protects handoff.md (the single source of truth) from being silently
overwritten by a worktree / stale local copy, which erases unique status
sections and WORM crossing receipts (the 2026-11-26 split-brain incident).

Modes
-----
  --check         Compare local SSOT handoff vs mother-repo handoff.
  --merge         Union-merge two divergent handoffs (backup + zero-loss verify).
  --copy SRC DST  Section-loss-safe copy (refuses to erase H3 sections).
  --check-git     Refuse a handoff downgrade versus git HEAD (pre-commit gate).
  --check-constitution
                  Refuse an AGENTS.md that lost required rule markers
                  (PITFALL-115: stale whole-file overwrite erased Rule 252 (4)).

Exit codes
----------
  0 = healthy / success
  2 = split-brain detected, section-loss refused, or downgrade refused
  3 = operational error (missing file, git unavailable, conflict)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

H3_RE = re.compile(r"(?m)^### ")
H2_RE = re.compile(r"(?m)^## ")
KEY_RE = re.compile(r"\[([^\]]+)\]")
DATE_RE = re.compile(r"(\d{4}-\d{2}-\d{2})(?:[-_ ]?(\d{4}))?")
CLOCK_RE = re.compile(r"(\d{4})-(\d{2})-(\d{2})(?:[ T\-])?(\d{2}):?(\d{2})(?::?(\d{2}))?")
CROSSING_MARKERS = ("SOVEREIGN-CROSSING", "CROSSING", "Pawn Register")


@dataclass
class Block:
    key: str
    uid: str
    heading: str
    text: str
    start: int
    end: int
    stamp: str | None


def read_text(path: Path) -> str:
    with open(path, encoding="utf-8", newline="") as fh:
        return fh.read()


def write_text_atomic(path: Path, text: str) -> None:
    tmp = path.with_name(path.name + ".guard_tmp")
    with open(tmp, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)


def sha16(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16]


def parse_stamp(text: str) -> str | None:
    match = DATE_RE.search(text)
    if not match:
        return None
    day, minute = match.group(1), match.group(2)
    return f"{day}-{minute}" if minute else day


def make_uid(key: str, heading: str) -> str:
    """Unique block identity: bracket tag plus clock token from the heading.

    Receipts such as ``[SOVEREIGN-CROSSING] 2026-11-25 22:25:19`` share the
    same bracket tag, so the tag alone would collapse three WORM receipts into
    one (and let a union merge silently drop two). Appending the heading clock
    keeps every receipt distinct while staying stable across copies.
    """
    match = CLOCK_RE.search(heading)
    if not match:
        return key
    year, month, day, hour, minute, second = match.groups()
    return f"{key}@{year}{month}{day}T{hour}{minute}{second or '00'}"


def split_blocks(text: str) -> list[Block]:
    marks = list(H3_RE.finditer(text))
    h2_starts = [mark.start() for mark in H2_RE.finditer(text)]
    blocks: list[Block] = []
    for idx, mark in enumerate(marks):
        end = marks[idx + 1].start() if idx + 1 < len(marks) else len(text)
        for h2_start in h2_starts:
            if mark.start() < h2_start < end:
                end = h2_start
                break
        chunk = text[mark.start() : end]
        heading = chunk.split("\n", 1)[0].rstrip("\r")
        key_match = KEY_RE.search(heading)
        key = key_match.group(1) if key_match else heading[4:].strip()
        blocks.append(
            Block(
                key=key,
                uid=make_uid(key, heading),
                heading=heading,
                text=chunk,
                start=mark.start(),
                end=end,
                stamp=parse_stamp(key) or parse_stamp(heading),
            )
        )
    return blocks


def keyset(text: str) -> list[str]:
    return [blk.uid for blk in split_blocks(text)]


def is_crossing(block: Block) -> bool:
    return any(marker in block.key for marker in CROSSING_MARKERS)


def ground_truth_end(text: str, blocks: list[Block]) -> int:
    """End offset of section 1 (Ground Truth State), used as last insert point."""
    first_h2 = text.find("\n## ", text.find("\n### ") if "\n### " in text else 0)
    if first_h2 > 0:
        return first_h2 + 1
    return blocks[-1].end if blocks else len(text)


def newline_of(text: str) -> str:
    return "\r\n" if "\r\n" in text else "\n"


def version_stamp(text: str) -> str | None:
    """Read the seal line, e.g. 2026.11.25-2345-COMMANDER-..."""
    match = re.search(r"交接簽章版本[^\n]*?(\d{4})[.\-](\d{2})[.\-](\d{2})-(\d{4})", text[:4000])
    if match:
        year, month, day, minute = match.groups()
        return f"{year}-{month}-{day}-{minute}"
    return parse_stamp(text[:4000])


def newest_first(a: Path, b: Path) -> tuple[Path, Path]:
    """Return (base, other) where base is the newer handoff."""
    ta, tb = read_text(a), read_text(b)
    sa, sb = version_stamp(ta) or "", version_stamp(tb) or ""
    if sa != sb:
        return (a, b) if sa > sb else (b, a)
    ma, mb = a.stat().st_mtime, b.stat().st_mtime
    return (a, b) if ma >= mb else (b, a)


def compare(left: Path, right: Path) -> dict:
    tl, tr = read_text(left), read_text(right)
    kl, kr = keyset(tl), keyset(tr)
    only_left = [k for k in kl if k not in set(kr)]
    only_right = [k for k in kr if k not in set(kl)]
    differ = [k for k in set(kl) & set(kr) if block_map(tl)[k] != block_map(tr)[k]]
    return {
        "left": str(left),
        "right": str(right),
        "left_sections": len(kl),
        "right_sections": len(kr),
        "only_left": only_left,
        "only_right": only_right,
        "differ": differ,
        "split": bool(only_left or only_right or differ),
    }


def block_map(text: str) -> dict[str, str]:
    return {blk.uid: blk.text.replace("\r\n", "\n").rstrip() for blk in split_blocks(text)}


def merge_texts(base: str, other: str) -> str:
    """Union-merge: keep base, inject other-only sections in chronological slots."""
    base_blocks = split_blocks(base)
    other_blocks = split_blocks(other)
    base_keys = {blk.uid for blk in base_blocks}

    conflicts = [
        key
        for key in (base_keys & {blk.uid for blk in other_blocks})
        if block_map(base)[key] != block_map(other)[key]
    ]
    if conflicts:
        raise ValueError(
            "shared sections differ, manual merge required: " + ", ".join(sorted(conflicts)[:6])
        )

    inserts: list[tuple[int, str]] = []
    appendices: list[str] = []

    for blk in other_blocks:
        if blk.uid in base_keys:
            continue
        if is_crossing(blk):
            appendices.append(blk.text)
            continue
        slot = None
        if blk.stamp:
            for cand in base_blocks:
                if cand.stamp and cand.stamp < blk.stamp:
                    slot = cand.start
                    break
        if slot is None:
            slot = ground_truth_end(base, base_blocks)
        inserts.append((slot, blk.text))

    inserts.sort(key=lambda item: (item[0], other.index(item[1])))
    merged = base
    for slot, chunk in reversed(inserts):
        merged = merged[:slot] + chunk + merged[slot:]

    if appendices:
        nl = newline_of(merged)
        if not merged.endswith(nl):
            merged += nl
        for chunk in appendices:
            if not chunk.endswith(nl):
                chunk += nl
            merged += nl + chunk

    lost = (set(keyset(base)) | set(keyset(other))) - set(keyset(merged))
    if lost:
        raise ValueError("merge verification failed, lost sections: " + ", ".join(sorted(lost)[:6]))
    return merged


def backup_dir() -> Path:
    env_ssot = os.environ.get("PHANTOM_LOCAL_SSOT")
    candidates = [
        Path(env_ssot) if env_ssot else None,
        Path(os.environ.get("USERPROFILE", str(Path.home()))) / "phantom_ssot_local",
    ]
    for base in candidates:
        if base and base.exists():
            target = base / "audit_ledger"
            target.mkdir(parents=True, exist_ok=True)
            return target
    fallback = Path(time.strftime("%Y%m%d_%H%M%S_handoff_backups"))
    fallback.mkdir(parents=True, exist_ok=True)
    return fallback


def default_paths() -> tuple[Path, Path]:
    repo = Path(__file__).resolve().parent.parent
    mother = Path(os.environ.get("PHANTOM_MOTHER_REPO", str(repo))) / "handoff.md"
    ssot = os.environ.get("PHANTOM_LOCAL_SSOT")
    local_root = (
        Path(ssot)
        if ssot
        else Path(os.environ.get("USERPROFILE", str(Path.home()))) / "phantom_ssot_local"
    )
    return mother, local_root / "handoff.md"


def cmd_check(mother: Path, local: Path) -> int:
    for path in (mother, local):
        if not path.exists():
            print(f"[HANDOFF-GUARD][ERROR] missing: {path}")
            return 3
    report = compare(mother, local)
    print("[HANDOFF-GUARD] mother :", report["left"], f"({report['left_sections']} sections)")
    print("[HANDOFF-GUARD] local  :", report["right"], f"({report['right_sections']} sections)")
    if not report["split"]:
        print("[HANDOFF-GUARD][PASS] both handoffs are in sync (zero section loss).")
        return 0
    for label, key in (
        ("mother-only", "only_left"),
        ("local-only", "only_right"),
        ("differing", "differ"),
    ):
        for name in report[key]:
            print(f"[HANDOFF-GUARD][SPLIT] {label}: {name}")
    print(
        "[HANDOFF-GUARD][FAIL] split-brain detected. Run: python scripts/handoff_guard.py --merge"
    )
    return 2


def cmd_merge(mother: Path, local: Path) -> int:
    for path in (mother, local):
        if not path.exists():
            print(f"[HANDOFF-GUARD][ERROR] missing: {path}")
            return 3
    report = compare(mother, local)
    if not report["split"]:
        print("[HANDOFF-GUARD][PASS] nothing to merge, handoffs already identical in content.")
        return 0
    base_path, other_path = newest_first(mother, local)
    base_text, other_text = read_text(base_path), read_text(other_path)
    try:
        merged = merge_texts(base_text, other_text)
    except ValueError as exc:
        print(f"[HANDOFF-GUARD][CONFLICT] {exc}")
        return 3

    stamp = time.strftime("%Y%m%d_%H%M%S")
    backups = backup_dir()
    for path in (mother, local):
        shutil.copy2(path, backups / f"handoff_backup_{stamp}_{path.drive[0]}.md")

    for path in (mother, local):
        write_text_atomic(path, merged)

    if read_text(mother) != read_text(local):
        print("[HANDOFF-GUARD][ERROR] write verification failed (files differ after merge).")
        return 3
    print(
        "[HANDOFF-GUARD][MERGE-OK] sections: "
        f"{len(keyset(base_text))} + {len(keyset(other_text))} -> {len(keyset(merged))}"
    )
    print(f"[HANDOFF-GUARD][MERGE-OK] sha256: {sha16(mother)} | backups: {backups}")
    return 0


def cmd_copy(src: Path, dst: Path, force: bool) -> int:
    for path in (src, dst):
        if path == dst and not path.exists():
            continue
        if not path.exists():
            print(f"[HANDOFF-GUARD][ERROR] missing: {path}")
            return 3
    if not dst.exists():
        shutil.copy2(src, dst)
        print(f"[HANDOFF-GUARD][COPY-OK] created {dst} (sha256 {sha16(dst)})")
        return 0

    src_keys = set(keyset(read_text(src)))
    dst_keys = set(keyset(read_text(dst)))
    lost = sorted(dst_keys - src_keys)
    if lost and not force:
        print(f"[HANDOFF-GUARD][REFUSED] copy would erase {len(lost)} section(s):")
        for key in lost[:8]:
            print(f"  - {key}")
        print("[HANDOFF-GUARD] use --merge instead, or --force only after manual review.")
        return 2

    backup = backup_dir() / f"handoff_precopy_{time.strftime('%Y%m%d_%H%M%S')}.md"
    shutil.copy2(dst, backup)
    shutil.copy2(src, dst)
    print(f"[HANDOFF-GUARD][COPY-OK] {dst} updated, backup: {backup}")
    return 0


def cmd_check_git(repo: Path) -> int:
    handoff = repo / "handoff.md"
    if not handoff.exists():
        print(f"[HANDOFF-GUARD][ERROR] missing: {handoff}")
        return 3
    try:
        head = subprocess.run(
            ["git", "show", "HEAD:handoff.md"],
            cwd=repo,
            capture_output=True,
            check=True,
        ).stdout.decode("utf-8-sig")
    except (subprocess.CalledProcessError, FileNotFoundError):
        head = ""
    if not head:
        print("[HANDOFF-GUARD][PASS] no committed baseline yet.")
        return 0

    current = read_text(handoff)
    lost = [key for key in keyset(head) if key not in set(keyset(current))]
    allow_prune = os.environ.get("HANDOFF_GUARD_ALLOW_PRUNE") == "1"
    if lost and not allow_prune:
        print(f"[HANDOFF-GUARD][REFUSED] this commit erases {len(lost)} section(s) from git HEAD:")
        for key in lost[:8]:
            print(f"  - {key}")
        print(
            "[HANDOFF-GUARD] merge instead; set HANDOFF_GUARD_ALLOW_PRUNE=1 "
            "only for intentional pruning."
        )
        return 2
    print("[HANDOFF-GUARD][PASS] no section regression versus git HEAD.")
    return 0


def cmd_check_push_size(repo: Path) -> int:
    """Rule 290 / PITFALL-159: refuse a push whose ahead objects contain
    any blob >100MB (GitHub hard-rejects those; giants stay in the mother
    repo / git bundle instead of being uploaded)."""
    limit = 100 * 1024 * 1024

    def git(*argv: str, inp: str | None = None) -> subprocess.CompletedProcess | None:
        try:
            return subprocess.run(
                ["git", *argv], cwd=repo, input=inp, capture_output=True,
                text=True, encoding="utf-8", errors="replace",
            )
        except FileNotFoundError:
            return None

    upstream = git("rev-parse", "--verify", "-q", "refs/remotes/upstream-ple/master")
    args = ["rev-list", "--objects", "HEAD"]
    if upstream is not None and upstream.returncode == 0:
        args += ["--not", "refs/remotes/upstream-ple/master"]
    else:
        print("[PUSH-SIZE][WARN] upstream-ple/master not found; scanning all of HEAD.")
    listed = git(*args)
    if listed is None or listed.returncode != 0:
        print("[PUSH-SIZE][ERROR] git rev-list failed.")
        return 3
    paths: dict[str, str] = {}
    for line in listed.stdout.splitlines():
        parts = line.split(" ", 1)
        if parts and parts[0] not in paths:
            paths[parts[0]] = parts[1] if len(parts) > 1 else ""
    print(f"[PUSH-SIZE] ahead objects to scan: {len(paths)} (limit 100MB, Rule 290)")
    if not paths:
        print("[PUSH-SIZE][PASS] nothing to push.")
        return 0
    offenders: list[tuple[int, str]] = []
    oid_list = list(paths)
    for start in range(0, len(oid_list), 1000):
        chunk = oid_list[start : start + 1000]
        checked = git(
            "cat-file", "--batch-check=%(objectname) %(objectsize) %(objecttype)",
            inp="\n".join(chunk) + "\n",
        )
        if checked is None or checked.returncode != 0:
            checked = git(
                "cat-file", "--batch-check=%(objectname) %(objectsize) %(objecttype)",
                inp="\n".join(chunk) + "\n",
            )
        if checked is None or checked.returncode != 0:
            detail = "" if checked is None else (checked.stderr or "")[:400].strip()
            rc = None if checked is None else checked.returncode
            print(f"[PUSH-SIZE][ERROR] git cat-file failed (rc={rc}): {detail}")
            return 3
        for line in checked.stdout.splitlines():
            fields = line.split()
            if len(fields) >= 3 and fields[1].isdigit():
                size = int(fields[1])
                if size > limit:
                    offenders.append((size, fields[0]))
    if offenders:
        print(f"[PUSH-SIZE][REFUSED] {len(offenders)} blob(s) over 100MB must stay in the mother repo:")
        for size, oid in sorted(offenders, reverse=True):
            print(f"  - {size / 1048576:.1f}MiB {oid} {paths.get(oid, '')}")
        print("[PUSH-SIZE] stop the push; use a slimmed backup branch (Rule 290).")
        return 2
    print("[PUSH-SIZE][PASS] no blob over 100MB in the push set.")
    return 0


def check_unfinished_queue(repo: Path) -> list[str]:
    """Rule 289: the unfinished-queue block must sit on handoff page 1 and
    every pending phrase in the top sections must have a queue row."""
    handoff = repo / "handoff.md"
    if not handoff.exists():
        return [f"missing handoff: {handoff}"]
    lines = read_text(handoff).splitlines()
    q_idx = None
    for i, line in enumerate(lines[:80]):
        if "未完成交辦佇列" in line:
            q_idx = i
            break
    if q_idx is None:
        return ["unfinished queue heading not found in first 80 lines (Rule 289)"]
    end = q_idx + 1
    while end < len(lines) and not lines[end].startswith("### "):
        end += 1
    section = "\n".join(lines[q_idx:end])
    rows = [ln for ln in lines[q_idx:end] if re.match(r"\|\s*Q\d+\s*\|", ln.strip())]
    errors: list[str] = []
    if not rows and "佇列為空" not in section:
        errors.append("queue has no Q rows and no empty-queue marker (Rule 289)")
    token_map = {
        "第一件待辦": "MCP",
        "親自辦理": "NVIDIA",
        "收尾對帳": "verify",
        "待收尾": "verify",
        "待統帥裁示": "裁示",
        "待權限": "symlink",
    }
    scan = "\n".join(lines[end : end + 220])
    for phrase, token in token_map.items():
        if phrase in scan and token not in section:
            errors.append(
                f"pending phrase {phrase!r} in top sections has no queue token {token!r} (Rule 289)"
            )
    return errors


def cmd_check_constitution(repo: Path) -> int:
    """Refuse an AGENTS.md that lost constitution markers (PITFALL-115).

    A stale whole-file overwrite from another platform can silently erase a
    single rule clause. Section counts cannot catch that, so we pin a small
    registry of mandatory markers instead.
    """
    agents = repo / "AGENTS.md"
    registry = repo / "config" / "constitution_guard.json"
    if not agents.exists():
        print(f"[CONSTITUTION-GUARD][ERROR] missing: {agents}")
        return 3
    if not registry.exists():
        print(f"[CONSTITUTION-GUARD][ERROR] missing registry: {registry}")
        return 3
    try:
        data = json.loads(registry.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as exc:
        print(f"[CONSTITUTION-GUARD][ERROR] invalid registry JSON: {exc}")
        return 3
    markers = data.get("required_markers", [])
    if not markers:
        print("[CONSTITUTION-GUARD][ERROR] registry has no required_markers.")
        return 3
    text = read_text(agents)
    missing = [marker for marker in markers if marker not in text]
    if missing:
        print(
            f"[CONSTITUTION-GUARD][REFUSED] {len(missing)} required marker(s) "
            "missing from AGENTS.md:"
        )
        for marker in missing:
            print(f"  - {marker}")
        print(
            "[CONSTITUTION-GUARD] restore the rule text; never overwrite "
            "AGENTS.md with a stale whole-file copy."
        )
        return 2
    print(f"[CONSTITUTION-GUARD][PASS] all {len(markers)} constitutional markers present.")
    q_errors = check_unfinished_queue(repo)
    if q_errors:
        print(f"[UNFINISHED-QUEUE][REFUSED] {len(q_errors)} Rule 289 problem(s):")
        for err in q_errors:
            print(f"  - {err}")
        print("[UNFINISHED-QUEUE] restore/carry the queue rows; never drop unfinished items silently.")
        return 2
    print("[UNFINISHED-QUEUE][PASS] first-page unfinished queue present and consistent (Rule 289).")
    return 0


def ensure_parity(mother: Path | None = None, local: Path | None = None) -> str:
    """Used by cross_river_zdr_audit.py: auto-merge split brains before crossing."""
    mother = mother or default_paths()[0]
    local = local or default_paths()[1]
    if not mother.exists() or not local.exists():
        return "SKIPPED (handoff missing)"
    report = compare(mother, local)
    if not report["split"]:
        return "OK (already in sync)"
    if report["differ"]:
        return "MANUAL (shared sections differ: " + ", ".join(report["differ"][:3]) + ")"
    base_path, other_path = newest_first(mother, local)
    merged = merge_texts(read_text(base_path), read_text(other_path))
    stamp = time.strftime("%Y%m%d_%H%M%S")
    backups = backup_dir()
    for path in (mother, local):
        shutil.copy2(path, backups / f"handoff_backup_{stamp}_{path.drive[0]}.md")
        write_text_atomic(path, merged)
    return f"MERGED ({len(keyset(merged))} sections, sha256 {sha16(mother)})"


def main(argv: list[str] | None = None) -> int:
    mother, local = default_paths()
    parser = argparse.ArgumentParser(
        description="PHANToM Grid handoff integrity guard (PITFALL-111)"
    )
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="compare local SSOT and mother repo")
    mode.add_argument("--merge", action="store_true", help="union-merge divergent handoffs")
    mode.add_argument("--copy", nargs=2, metavar=("SRC", "DST"), help="section-loss-safe copy")
    mode.add_argument(
        "--check-git", action="store_true", help="refuse handoff downgrade vs git HEAD"
    )
    mode.add_argument(
        "--check-constitution",
        action="store_true",
        help="refuse AGENTS.md that lost required rule markers (PITFALL-115)",
    )
    mode.add_argument(
        "--check-push-size",
        action="store_true",
        help="refuse a push containing >100MB blobs (PITFALL-159 / Rule 290)",
    )
    parser.add_argument("--mother", type=Path, default=mother)
    parser.add_argument("--local", type=Path, default=local)
    parser.add_argument("--force", action="store_true", help="allow section loss on --copy")
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parent.parent)
    args = parser.parse_args(argv)

    if args.check:
        return cmd_check(args.mother, args.local)
    if args.merge:
        return cmd_merge(args.mother, args.local)
    if args.copy:
        return cmd_copy(Path(args.copy[0]), Path(args.copy[1]), args.force)
    if args.check_constitution:
        return cmd_check_constitution(args.repo)
    if args.check_push_size:
        return cmd_check_push_size(args.repo)
    return cmd_check_git(args.repo)


if __name__ == "__main__":
    sys.exit(main())
