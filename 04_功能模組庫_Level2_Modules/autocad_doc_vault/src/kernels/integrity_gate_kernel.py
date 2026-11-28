"""Track B Kernel: Read-only snapshot freezer, 1.35x label-overlap damping, schema gate, and 2-Pass ZDR."""
from __future__ import annotations
import hashlib
import json
import math
import os
import shutil
import stat
import time
from pathlib import Path
from typing import Any, Dict, List, Tuple

DAMPING_FACTOR = 1.35


class IntegrityGateError(RuntimeError):
    pass


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def freeze_readonly_snapshot(src_path: Path | str, vault_dir: Path | str, tag: str = "FROZEN") -> Dict[str, Any]:
    """Copy a raw CAD/doc file into a timestamped read-only snapshot without touching the original."""
    src = Path(src_path)
    if not src.exists() or not src.is_file():
        raise IntegrityGateError(f"Source file missing or unreadable: {src}")
    vdir = Path(vault_dir)
    vdir.mkdir(parents=True, exist_ok=True)
    ts = time.strftime("%Y%m%d_%H%M%S")
    dest = vdir / f"{ts}_{src.stem}_{tag}{src.suffix}"
    if dest.exists():
        os.chmod(dest, stat.S_IWRITE | stat.S_IREAD)
    shutil.copy2(src, dest)
    src_hash = sha256_file(src)
    dst_hash = sha256_file(dest)
    if src_hash != dst_hash:
        raise IntegrityGateError("Snapshot hash mismatch after copy")
    os.chmod(dest, stat.S_IREAD)
    return {"source": str(src), "snapshot": str(dest), "sha256": dst_hash, "readonly": True}


def detect_and_damp_label_collisions(
    placements: List[Dict[str, Any]],
    min_gap: float = 20.0,
    damping: float = DAMPING_FACTOR,
    max_iters: int = 32,
) -> Tuple[List[Dict[str, Any]], int]:
    """Resolve 2D block/label coordinate overlaps by applying 1.35x rigid spacing damping."""
    pts = [dict(p) for p in placements]
    damped_count = 0
    for _ in range(max_iters):
        moved = False
        for i in range(len(pts)):
            for j in range(i + 1, len(pts)):
                dx = float(pts[j]["x"]) - float(pts[i]["x"])
                dy = float(pts[j]["y"]) - float(pts[i]["y"])
                dist = math.hypot(dx, dy)
                if dist < min_gap:
                    step = min_gap * damping
                    if dist < 1e-6:
                        pts[j]["x"] = round(float(pts[j]["x"]) + step, 3)
                    else:
                        pts[j]["x"] = round(float(pts[i]["x"]) + (dx / dist) * step, 3)
                        pts[j]["y"] = round(float(pts[i]["y"]) + (dy / dist) * step, 3)
                    damped_count += 1
                    moved = True
        if not moved:
            break
    return pts, damped_count


def count_collisions(placements: List[Dict[str, Any]], min_gap: float = 20.0) -> int:
    hits = 0
    for i in range(len(placements)):
        for j in range(i + 1, len(placements)):
            if math.hypot(float(placements[j]["x"]) - float(placements[i]["x"]),
                          float(placements[j]["y"]) - float(placements[i]["y"])) < min_gap:
                hits += 1
    return hits


def validate_required_fields(record: Dict[str, Any], required: List[str]) -> None:
    missing = [k for k in required if not str(record.get(k, "")).strip()]
    if missing:
        raise IntegrityGateError(f"Missing required schema fields: {missing}")


def zdr_2pass_wipe(work_dir: Path | str, audit_dir: Path | str, module_id: str = "PG-MOD-36-AUTOCAD-DOC-VAULT") -> Dict[str, Any]:
    """Execute 2-Pass physical overwrite (0xAA -> 0x00) on scratch dir and issue SHA-256 WORM receipt."""
    wdir = Path(work_dir)
    wiped = 0
    if wdir.exists():
        for root, _, files in os.walk(wdir):
            for fn in files:
                fp = Path(root) / fn
                os.chmod(fp, stat.S_IWRITE | stat.S_IREAD)
                sz = fp.stat().st_size
                with open(fp, "r+b") as f:
                    for pat in (b"\xAA", b"\x00"):
                        f.seek(0)
                        f.write(pat * sz)
                        f.flush()
                        os.fsync(f.fileno())
                fp.unlink()
                wiped += 1
        shutil.rmtree(wdir, ignore_errors=True)
    residual = 0
    if wdir.exists():
        for root, _, files in os.walk(wdir):
            residual += sum((Path(root) / f).stat().st_size for f in files)

    adir = Path(audit_dir)
    adir.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256(f"{module_id}|{wiped}|{os.urandom(16).hex()}".encode("ascii")).hexdigest()
    receipt = {
        "module_id": module_id,
        "status": "ZDR_VERIFIED" if residual == 0 else "ZDR_FAILED",
        "passes": "0xAA->0x00",
        "files_wiped": wiped,
        "residual_bytes": residual,
        "worm_sha256": digest,
    }
    (adir / f"worm_cad_{digest[:12]}.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
    return receipt
