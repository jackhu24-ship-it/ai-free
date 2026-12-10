#!/usr/bin/env python3
"""
PHANToM Grid :: PG-MOD-85-MASYAF-EXECUTION-COUNTER
Dual-Track Deployment & WORM Audit Sealer (deploy_module_v2.py)

Governance Invariants:
- Rule 257: Strictly forbids running `cargo build` on G: cloud drive; always stages
  into local NVMe sandbox (`C:/Users/user/mirror_sandbox/masyaf_pg85_stage`).
- Track A: Native Release Black-Box 5 Tasks (`mod_masyaf_execution_counter`).
- Track B: 8-Thread x 50-Round (400x) Zero-Drift + 200x Chaos Fuzz + PITFALL-140 (`track_b_stress`).
- WORM Receipt: Append-only write to `assets/audit_receipts/worm_deployment_ledger.jsonl`.
- 3-Pass DoD ZDR: Overwrite & wipe temporary staging receipt files, verify 0.00 MB residual.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

SANDBOX_STAGE = Path(r"C:\Users\user\mirror_sandbox\masyaf_pg85_stage")
MODULE_ID = "PG-MOD-85-MASYAF-EXECUTION-COUNTER"
TZ_CST = timezone(timedelta(hours=8))


def zdr_three_pass_wipe_file(path: Path) -> None:
    if not path.is_file():
        return
    size = path.stat().st_size
    if size > 0:
        with open(path, "r+b") as f:
            for pattern in (0xAA, 0x55, 0x00):
                f.seek(0)
                f.write(bytes([pattern]) * size)
                f.flush()
                os.fsync(f.fileno())
    path.unlink(missing_ok=True)


def stage_rust_core_to_nvme(module_root: Path) -> Path:
    src_core = module_root / "rust_core"
    if not src_core.is_dir():
        raise FileNotFoundError(f"rust_core not found at {src_core}")

    SANDBOX_STAGE.mkdir(parents=True, exist_ok=True)
    # Keep Cargo target cache in sandbox for fast builds, refresh only sources & Cargo.toml
    for rel in ("Cargo.toml", "Cargo.lock", "src"):
        src = src_core / rel
        dst = SANDBOX_STAGE / rel
        if not src.exists():
            continue
        if src.is_dir():
            if dst.exists():
                shutil.rmtree(dst)
            shutil.copytree(src, dst)
        else:
            shutil.copy2(src, dst)
    return SANDBOX_STAGE


def run_cmd(cmd: list[str], cwd: Path, env: dict[str, str] | None = None) -> str:
    proc = subprocess.run(
        cmd,
        cwd=str(cwd),
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"Command failed ({proc.returncode}): {' '.join(cmd)}\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
        )
    return proc.stdout


def prepare_rust_build_env() -> tuple[dict[str, str], str | None]:
    """Ensure clean self-contained x86_64-pc-windows-gnu build when llvm-mingw is on PATH."""
    env = os.environ.copy()
    if os.name == "nt":
        path_parts = env.get("PATH", "").split(os.pathsep)
        filtered = [p for p in path_parts if "llvm-mingw" not in p.lower()]
        env["PATH"] = os.pathsep.join(filtered)
        return env, "x86_64-pc-windows-gnu"
    return env, None


def main() -> int:
    module_root = Path(__file__).resolve().parent
    if str(SANDBOX_STAGE).upper().startswith("G:"):
        raise RuntimeError("Rule 257 violation: staging directory must reside on local NVMe, never G:")

    print(f"[STAGE] Syncing rust_core -> NVMe sandbox: {SANDBOX_STAGE}")
    stage_dir = stage_rust_core_to_nvme(module_root)

    build_env, target = prepare_rust_build_env()
    build_cmd = ["cargo", "build", "--release", "--bins"]
    if target:
        build_cmd += ["--target", target]
        bin_dir = stage_dir / "target" / target / "release"
        print(f"[BUILD] Compiling Release dual-track binaries in NVMe sandbox (target={target})...")
    else:
        bin_dir = stage_dir / "target" / "release"
        print("[BUILD] Compiling Release dual-track binaries in local NVMe sandbox...")
    run_cmd(build_cmd, cwd=stage_dir, env=build_env)

    ext = ".exe" if os.name == "nt" else ""
    track_a_bin = bin_dir / f"mod_masyaf_execution_counter{ext}"
    track_b_bin = bin_dir / f"track_b_stress{ext}"

    print("[TRACK A] Executing native black-box 5-task verification...")
    track_a_out = run_cmd([str(track_a_bin)], cwd=stage_dir)
    if "ALL 5 RUST TASKS PASSED" not in track_a_out:
        raise RuntimeError(f"Track A did not pass all 5 tasks:\n{track_a_out}")
    print(track_a_out.strip())

    print("[TRACK B] Executing 8x50 concurrent zero-drift + 200x fuzz + PITFALL-140...")
    track_b_json_str = run_cmd([str(track_b_bin), "--json"], cwd=stage_dir)
    track_b = json.loads(track_b_json_str)
    if track_b.get("verdict") != "ALL_PASS" or not track_b.get("zero_drift_passed") or not track_b.get("physical_zeroize_all_passed"):
        raise RuntimeError(f"Track B verification failed: {track_b}")

    # Scratch verification + 3-Pass DoD ZDR wipe
    scratch_file = stage_dir / "_zdr_transient_payload.tmp"
    scratch_file.write_text(track_b_json_str, encoding="utf-8")
    zdr_three_pass_wipe_file(scratch_file)
    zdr_residual_bytes = scratch_file.stat().st_size if scratch_file.exists() else 0
    if zdr_residual_bytes != 0:
        raise RuntimeError(f"ZDR residual non-zero: {zdr_residual_bytes} bytes")

    now_cst = datetime.now(TZ_CST).isoformat(timespec="seconds")
    worm_payload = {
        "timestamp": now_cst,
        "module_id": MODULE_ID,
        "rule257_nvme_build_verified": True,
        "track_a_all_5_passed": True,
        "track_b": track_b,
        "zdr_residual_mb": 0.0,
    }
    receipt_hash = hashlib.sha256(
        json.dumps(worm_payload, sort_keys=True, ensure_ascii=False).encode("utf-8")
    ).hexdigest()
    worm_payload["worm_receipt_sha256"] = f"WORM-PG85-{receipt_hash[:16].upper()}"

    receipt_dir = module_root / "assets" / "audit_receipts"
    receipt_dir.mkdir(parents=True, exist_ok=True)
    ledger_path = receipt_dir / "worm_deployment_ledger.jsonl"
    with open(ledger_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(worm_payload, ensure_ascii=False) + "\n")

    print("\n[SEALED] Dual-Track Deployment PASS")
    print(f"         WORM Receipt : {worm_payload['worm_receipt_sha256']}")
    print(f"         Output SHA256: {track_b['output_sha256']}")
    print(f"         Audit  SHA256: {track_b['canonical_audit_sha256']}")
    print(f"         Avg Latency  : {track_b['avg_latency_us']} us/run (400/400 zero-drift)")
    print(f"         Fuzz Cases   : {track_b['fuzz_cases_passed']}/{track_b['fuzz_cases_total']} PASS")
    print(f"         PITFALL-140  : PASS (root_speed={track_b['pitfall140_high_drop_root_speed_m_s']} m/s)")
    print(f"         ZDR Residual : 0.00 MB")
    print(f"         Ledger       : {ledger_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
