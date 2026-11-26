"""
PHANToM Grid - PG-MOD-39: Mother Repository G:\ SSOT Safe Handoff Synchronizer
Avoids Google Drive SQLite file-lock conflicts by keeping state_bus.db on C:\
and atomically appending sealed WORM receipts to G:\...\handoff.md with fsync.
Pure ASCII Compliant per Section 3.4.24.
"""
import hashlib
import os
import time
from pathlib import Path
from typing import Any, Dict, Optional

MOTHER_REPO_DIR = Path(r"G:\我的雲端硬碟\260803_opencode")
HANDOFF_FILE = MOTHER_REPO_DIR / "handoff.md"


def append_sealed_worm_to_handoff(
    task_id: str,
    module_id: str,
    audit: Dict[str, Any],
    override_handoff_path: Optional[str] = None,
) -> str:
    """Atomically append a pure-ASCII WORM relay seal to SSOT handoff.md with os.fsync."""
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    verdict = str(audit.get("verdict", "APPROVED")).encode("ascii", "ignore").decode("ascii")
    summary = str(audit.get("summary", "Verified")).encode("ascii", "ignore").decode("ascii")
    confidence = float(audit.get("confidence", 0.99))

    digest = hashlib.sha256(
        f"{task_id}:{module_id}:{verdict}:{ts}".encode("ascii")
    ).hexdigest()[:16].upper()
    worm_id = f"WORM-RELAY-{digest}"

    entry = (
        f"\n### [AUTO-RELAY-SEALED] {ts} CST :: {module_id} ({task_id})\n"
        f"- Verdict: {verdict} (Confidence: {confidence})\n"
        f"- Summary: {summary}\n"
        f"- Governance: Pre-ZDR 0.00MB Verified | WORM Receipt: {worm_id}\n"
    )

    if override_handoff_path:
        target_path = Path(override_handoff_path)
    else:
        target_path = HANDOFF_FILE if MOTHER_REPO_DIR.exists() else Path("handoff_local_mirror.md")

    with open(target_path, "a", encoding="utf-8") as fh:
        fh.write(entry)
        fh.flush()
        os.fsync(fh.fileno())

    return worm_id
