#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM GRID :: 救援搬運與逐檔校驗引擎 (Copy-Verify Rescue Engine)
================================================================================
為什麼不能只用複製貼上：
  Windows 複製只保證「位元組從 A 寫到 B」，不保證「B 解出來跟 A 一模一樣」。
  在「檔案系統已損毀 (fsutil 0x9)」的磁碟上搬資料，最怕的就是：
  讀到壞區塊時系統回傳 0 或直接吞掉，複製看起來成功，檔案卻早已不同。

本引擎的做法：
  1. 邊讀邊寫邊算 SHA-256（來源只讀一次，不浪費 USB 讀取壽命）。
  2. 寫完後重新讀取目的檔，算出第二個 SHA-256，逐一比對。
  3. 任一位置讀取失敗 → 立刻記錄「第幾個位元組爆掉」，不會假裝成功。
  4. 產出 JSON 報告，可作為日後修復與母庫入庫的憑證。

用法（僅標準庫，路徑全由參數傳入，無硬編碼 – Rule 205）
  python scripts/file_copy_verify.py --src "D:\\" --dst "C:\\_HIL救援_20261130"
  python scripts/file_copy_verify.py --src "D:\\" --dst "C:\\bak" --json
  python scripts/file_copy_verify.py --verify-only --src "D:\\" --dst "C:\\bak"

離開碼
  0 = 全部 OK    1 = 有檔案校驗失敗或有讀取錯誤
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import time
from pathlib import Path

CHUNK = 4 * 1024 * 1024
SKIP_DIRS = {"System Volume Information", "$RECYCLE.BIN", "RECYCLER",
             ".Trashes", ".Spotlight-V100", ".fseventsd"}
SKIP_FILES = {"desktop.ini", "Thumbs.db", "ehthumbs.db"}
RETRIES = 3


def _fmt(n: float) -> str:
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if abs(n) < 1024:
            return f"{n:.1f}{unit}"
        n /= 1024
    return f"{n:.1f}PB"


def hash_file(path: Path, retries: int = RETRIES):
    """回傳 (sha256, bytes_read, error)。失敗時 error 說明爆在哪個 offset。"""
    h = hashlib.sha256()
    total = 0
    last_err = ""
    for attempt in range(1, retries + 1):
        try:
            h = hashlib.sha256()
            total = 0
            with open(path, "rb") as f:
                while True:
                    b = f.read(CHUNK)
                    if not b:
                        break
                    h.update(b)
                    total += len(b)
            return h.hexdigest(), total, ""
        except Exception as e:  # noqa: BLE001
            last_err = f"offset={total} attempt={attempt}: {e}"
            time.sleep(0.4 * attempt)
    return "", total, last_err


def copy_verify(src: Path, dst: Path, retries: int = RETRIES):
    """邊讀邊寫邊算 hash，寫完再回讀目的檔比對。"""
    dst.parent.mkdir(parents=True, exist_ok=True)
    h = hashlib.sha256()
    total = 0
    t0 = time.perf_counter()
    last_err = ""

    for attempt in range(1, retries + 1):
        try:
            h = hashlib.sha256()
            total = 0
            with open(src, "rb") as fi, open(dst, "wb") as fo:
                while True:
                    b = fi.read(CHUNK)
                    if not b:
                        break
                    h.update(b)
                    fo.write(b)
                    total += len(b)
            break
        except Exception as e:  # noqa: BLE001
            last_err = f"offset={total} attempt={attempt}: {e}"
            if attempt == retries:
                return {"ok": False, "error": last_err, "bytes": total,
                        "src_sha256": "", "dst_sha256": "", "seconds": 0.0}
            time.sleep(0.5 * attempt)

    dt = time.perf_counter() - t0
    src_sha = h.hexdigest()
    dst_sha, dst_len, err = hash_file(dst)
    ok = (not err) and (src_sha == dst_sha) and (dst_len == total)
    return {"ok": ok, "error": err or ("" if ok else "SHA-256 不一致"),
            "bytes": total, "src_sha256": src_sha, "dst_sha256": dst_sha,
            "seconds": round(dt, 2),
            "mbps": round(total / 1048576 / max(dt, 1e-6), 1)}


def walk(src: Path):
    for root, dirs, files in os.walk(src):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in files:
            if name in SKIP_FILES:
                continue
            yield Path(root) / name


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="Copy + per-file SHA-256 verification")
    ap.add_argument("--src", required=True)
    ap.add_argument("--dst", required=True)
    ap.add_argument("--verify-only", action="store_true",
                    help="不搬移，只比對來源與目的檔的 hash")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--report", default=None, help="報告輸出路徑 (JSON)")
    args = ap.parse_args()

    src_root = Path(args.src)
    dst_root = Path(args.dst)
    if not src_root.is_dir():
        print(f"[!] 來源不存在：{src_root}")
        return 2
    if not args.verify_only:
        dst_root.mkdir(parents=True, exist_ok=True)

    targets = list(walk(src_root))
    total_bytes = sum(p.stat().st_size for p in targets if p.exists())
    print(f"來源：{src_root}")
    print(f"目的：{dst_root}")
    print(f"檔案：{len(targets)} 個，共 {_fmt(total_bytes)}")
    print(f"模式：{'僅校驗' if args.verify_only else '搬運＋校驗'}")
    print("-" * 78)

    results = []
    done_bytes = 0
    t_all = time.perf_counter()

    for i, sp in enumerate(targets, 1):
        rel = sp.relative_to(src_root)
        dp = dst_root / rel
        size = sp.stat().st_size if sp.exists() else 0
        print(f"[{i}/{len(targets)}] {rel}  ({_fmt(size)})", flush=True)

        if args.verify_only:
            src_sha, src_len, s_err = hash_file(sp)
            dst_sha, dst_len, d_err = hash_file(dp) if dp.exists() else ("", 0, "目的檔不存在")
            ok = (not s_err) and (not d_err) and src_sha == dst_sha and src_len == dst_len
            rec = {"file": str(rel), "size": size, "ok": ok,
                   "bytes": src_len, "src_sha256": src_sha, "dst_sha256": dst_sha,
                   "error": s_err or d_err or ("" if ok else "SHA-256 不一致")}
            if not ok:
                print(f"    ✗ FAIL  {rec['error']}")
            else:
                print("    ✓ OK")
        else:
            rec = copy_verify(sp, dp)
            rec["file"] = str(rel)
            rec["size"] = size
            if rec["ok"]:
                print(f"    ✓ OK  {rec['mbps']} MB/s  sha={rec['src_sha256'][:16]}…")
            else:
                print(f"    ✗ FAIL  {rec['error']}")

        done_bytes += size
        pct = 100.0 * done_bytes / total_bytes if total_bytes else 100.0
        el = time.perf_counter() - t_all
        speed = done_bytes / 1048576 / max(el, 1e-6)
        print(f"    進度 {pct:5.1f}%  |  累計 {_fmt(done_bytes)}  |  {speed:.1f} MB/s", flush=True)
        results.append(rec)

    ok_n = sum(1 for r in results if r["ok"])
    bad = [r for r in results if not r["ok"]]
    dt = time.perf_counter() - t_all

    print("\n" + "=" * 78)
    print(f" 完成 {ok_n}/{len(results)}  |  耗時 {dt/60:.1f} 分鐘  |  "
          f"平均 {done_bytes/1048576/max(dt,1e-6):.1f} MB/s")
    if bad:
        print(" 失敗清單：")
        for r in bad:
            print(f"   ✗ {r['file']}  ->  {r['error']}")
    print("=" * 78)

    report = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "src": str(src_root), "dst": str(dst_root),
        "mode": "verify_only" if args.verify_only else "copy_verify",
        "files": len(results), "ok": ok_n, "failed": len(bad),
        "total_bytes": total_bytes, "seconds": round(dt, 1),
        "items": results,
    }
    if args.report:
        Path(args.report).write_text(
            json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f" 報告：{args.report}")
    if args.json:
        print(json.dumps(report, ensure_ascii=False))
    return 0 if not bad else 1


if __name__ == "__main__":
    raise SystemExit(main())
