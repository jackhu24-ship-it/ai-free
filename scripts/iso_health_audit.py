#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM GRID :: 映像檔健康度稽核與修復基準存證引擎 (ISO Health Audit & Repair Baseline)
================================================================================
為什麼要有這支：
  映像檔（ISO/IMG/BIN）會因雲端同步中斷、壞軌、复制中斷而靜默損壞，
  而且損壞往往是「局部幾個 sector 而已」，肉眼完全看不出來。
  沒有「當初完好時的基準值」，事後就算發現壞了也不知道哪一段壞、無法比對修復。

本引擎做三件事：
  1. 結構稽核：解析 ISO9660 PVD 與整棵目錄樹，驗證每個檔案 extent 的邊界是否落在檔案內。
  2. 讀取稽核：全量（--full）或抽樣（預設）讀取，統計實際可讀位元組比例。
  3. 基準存證：把 SHA-256、頭尾錨點雜湊、大小、mtime、結構統計寫入 ledger JSON。
     同一個檔案每次稽核都會留下歷史紀錄，日後損壞可與「最早基準」逐項比對。

健康度評分（0~100）：
  結構 40 分  ：PVD 可讀 + 根目錄可解析 + 全部 extent 邊界合法
  讀取 50 分  ：實際讀到位元組 / 應讀位元組 × 50
  標籤 10 分  ：光碟標籤（Volume Label）存在
  判定：>=99.5 EXCELLENT｜>=99 GOOD｜>=95 DEGRADED｜<95 RISK

用法
  python scripts/iso_health_audit.py                          # 抽樣稽核（快）
  python scripts/iso_health_audit.py --full                   # 全量稽核（慢，產生完整 SHA-256 基準）
  python scripts/iso_health_audit.py --root "D:\\某資料夾" --full
  python scripts/iso_health_audit.py --report                 # 只印出既有 ledger 摘要
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import struct
import sys
import time
from pathlib import Path

SECTOR = 2048
IMAGE_EXTS = {".iso", ".img", ".bin", ".nrg", ".mdf", ".vhd", ".vhdx", ".dmg"}
DEFAULT_ROOT = Path(os.environ.get("PG_IMAGE_ROOT", r"G:\我的雲端硬碟\20261104-軟體"))
LEDGER_NAME = "iso_health_ledger.json"
REPORT_NAME = "映像檔健康度報告.md"
SAMPLE_HEAD = 8 * 1024 * 1024
SAMPLE_TAIL = 8 * 1024 * 1024
SAMPLE_BLOCKS = 4
SAMPLE_BLOCK_SIZE = 1024 * 1024


def iso_scan(handle, size):
    """解析 ISO9660：回傳 volume label、目錄樹統計、邊界錯誤清單。"""
    out = {"volume": "", "system": "", "files": 0, "dirs": 0,
           "bytes_listed": 0, "errors": [], "ok": False}
    try:
        handle.seek(16 * SECTOR)
        pvd = handle.read(SECTOR)
        if len(pvd) < SECTOR or pvd[1:6] != b"CD001":
            out["errors"].append("找不到 ISO9660 主卷描述符 (PVD)")
            return out
        out["system"] = pvd[8:40].decode("ascii", "replace").strip()
        out["volume"] = pvd[40:72].decode("ascii", "replace").strip()
        rec = pvd[156:190]
        root_lba = struct.unpack("<I", rec[2:6])[0]
        root_len = struct.unpack("<I", rec[10:14])[0]
        if root_lba * SECTOR + root_len > size:
            out["errors"].append("根目錄 extent 超出檔案邊界")
            return out

        visited = set()
        stack = [(root_lba, root_len)]
        while stack:
            lba, length = stack.pop()
            if (lba, length) in visited:
                continue
            visited.add((lba, length))
            if len(visited) > 20000:
                out["errors"].append("目錄數量異常 (>20000)，疑似結構毀損")
                break
            try:
                handle.seek(lba * SECTOR)
                data = handle.read(length)
            except Exception as e:  # noqa: BLE001
                out["errors"].append(f"目錄讀取失敗 lba={lba}: {e}")
                continue
            if len(data) < length:
                out["errors"].append(f"目錄讀取不足 lba={lba} 期望{length} 實得{len(data)}")
            pos = 0
            while pos < len(data):
                ln = data[pos]
                if ln == 0:
                    pos = (pos // SECTOR + 1) * SECTOR
                    continue
                rec = data[pos:pos + ln]
                if len(rec) < 34:
                    out["errors"].append(f"目錄記錄破損 lba={lba} pos={pos}")
                    break
                name_len = rec[32]
                name = rec[33:33 + name_len].decode("ascii", "replace").split(";")[0]
                flags = rec[25]
                ext_lba = struct.unpack("<I", rec[2:6])[0]
                ext_len = struct.unpack("<I", rec[10:14])[0]
                if name not in ("\x00", "\x01"):
                    if flags & 0x02:
                        out["dirs"] += 1
                        if len(visited) < 20000:
                            stack.append((ext_lba, ext_len))
                    else:
                        out["files"] += 1
                        out["bytes_listed"] += ext_len
                    if ext_lba * SECTOR + ext_len > size:
                        out["errors"].append(
                            f"extent 越界: {name} lba={ext_lba} len={ext_len}")
                        if len(out["errors"]) > 30:
                            out["errors"].append("... 錯誤過多，已截斷")
                            return out
                pos += ln
        out["ok"] = not out["errors"]
    except Exception as e:  # noqa: BLE001
        out["errors"].append(f"ISO 解析例外: {e}")
    return out


def _progress(label, done, total, t0):
    pct = 100.0 * done / total if total else 100.0
    speed = done / 1048576 / max(time.perf_counter() - t0, 1e-6)
    sys.stdout.write(f"\r    {label} {pct:6.2f}%  {done/1073741824:6.2f}GB  {speed:6.1f} MB/s   ")
    sys.stdout.flush()


def read_audit(handle, size, full):
    """回傳 (實讀, 應讀, sha256, 錯誤清單, 頭錨, 尾錨)。

    注意：分母永遠是「本次實際要求讀取的位元組數」。
    全量模式 = 檔案大小；抽樣模式 = 頭+尾+中段的取樣總長。
    用檔案大小當抽樣的分母會讓健康度永遠只有約 50%，那是計分假象，不是壞軌。
    """
    errors = []
    got = 0
    want = 0
    h = hashlib.sha256()
    t0 = time.perf_counter()

    if full:
        chunk = 8 * 1024 * 1024
        want = size
        handle.seek(0)
        while True:
            try:
                b = handle.read(chunk)
            except Exception as e:  # noqa: BLE001
                errors.append(f"讀取失敗 offset={got}: {e}")
                break
            if not b:
                break
            h.update(b)
            got += len(b)
            _progress("READ", got, size, t0)
        sys.stdout.write("\n")
        head_anchor = tail_anchor = None
    else:
        def grab(offset, length):
            nonlocal got, want
            want += length
            try:
                handle.seek(offset)
                b = handle.read(length)
            except Exception as e:  # noqa: BLE001
                errors.append(f"抽樣讀取失敗 offset={offset}: {e}")
                return b""
            got += len(b)
            if len(b) < length:
                errors.append(f"抽樣讀取不足 offset={offset} 期望{length} 實得{len(b)}")
            return b

        head = grab(0, min(SAMPLE_HEAD, size))
        tail_off = max(size - SAMPLE_TAIL, 0)
        tail = grab(tail_off, min(SAMPLE_TAIL, size - tail_off)) if size > SAMPLE_HEAD else b""
        if size > SAMPLE_HEAD + SAMPLE_TAIL:
            step = (size - SAMPLE_HEAD - SAMPLE_TAIL) // (SAMPLE_BLOCKS + 1)
            for i in range(1, SAMPLE_BLOCKS + 1):
                grab(SAMPLE_HEAD + i * step, SAMPLE_BLOCK_SIZE)
        head_anchor = hashlib.sha256(head).hexdigest() if head else None
        tail_anchor = hashlib.sha256(tail).hexdigest() if tail else None

    return got, max(want, 1), h.hexdigest() if full else None, errors, head_anchor, tail_anchor


def judge(score):
    if score >= 99.5:
        return "EXCELLENT"
    if score >= 99.0:
        return "GOOD"
    if score >= 95.0:
        return "DEGRADED"
    return "RISK"


def audit_file(path: Path, full: bool):
    st = path.stat()
    size = st.st_size
    item = {
        "path": str(path),
        "size": size,
        "size_gb": round(size / 1073741824, 3),
        "mtime": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(st.st_mtime)),
        "checked_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "mode": "full" if full else "sample",
    }
    struct_info = {"volume": "", "files": 0, "dirs": 0, "errors": [], "ok": False}
    got = 0
    sha = None
    head_a = tail_a = None
    read_errors = []

    try:
        with open(path, "rb") as f:
            if path.suffix.lower() == ".iso":
                struct_info = iso_scan(f, size)
            got, expect, sha, read_errors, head_a, tail_a = read_audit(f, size, full)
    except Exception as e:  # noqa: BLE001
        read_errors = [f"開檔失敗: {e}"]
        expect = size

    read_ratio = (got / expect) if expect else 0.0
    s_struct = 40.0 if struct_info["ok"] else 0.0
    s_read = 50.0 * read_ratio
    s_label = 10.0 if struct_info.get("volume") else (10.0 if path.suffix.lower() != ".iso" else 0.0)
    score = round(s_struct + s_read + s_label, 2)

    item.update({
        "volume": struct_info.get("volume", ""),
        "files": struct_info.get("files", 0),
        "dirs": struct_info.get("dirs", 0),
        "structure_ok": struct_info["ok"],
        "structure_errors": struct_info["errors"][:20],
        "bytes_read": got,
        "read_ratio": round(read_ratio, 6),
        "read_errors": read_errors[:10],
        "sha256": sha,
        "head_sha256": head_a,
        "tail_sha256": tail_a,
        "score": score,
        "verdict": judge(score),
    })
    return item


def load_ledger(path: Path):
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"version": 1, "created": time.strftime("%Y-%m-%d %H:%M:%S"), "files": {}}


def save_ledger(path: Path, ledger):
    path.write_text(json.dumps(ledger, ensure_ascii=False, indent=2), encoding="utf-8")


def write_report(root: Path, ledger, out: Path):
    rows = []
    for key, ent in sorted(ledger["files"].items()):
        last = ent["history"][-1]
        first = ent["history"][0]
        rows.append((key, last, first, len(ent["history"])))
    lines = [
        "# 映像檔健康度報告（自動產生，勿手改）",
        "",
        f"- 稽核根目錄：`{root}`",
        f"- 產生時間：{time.strftime('%Y-%m-%d %H:%M:%S')}",
        f"- 帳本：`{LEDGER_NAME}`（保存每次歷史，可回溯最早基準）",
        "",
        "| 檔案 | 大小 | 健康度 | 判定 | 模式 | 結構 | 讀取率 | SHA-256（基準） | 稽核次數 |",
        "| :-- | --: | --: | :-- | :-- | :-- | --: | :-- | --: |",
    ]
    for key, last, first, n in rows:
        sha = (last.get("sha256") or "")[:16] + ("…" if last.get("sha256") else "抽樣未計算")
        lines.append(
            f"| `{key}` | {last['size_gb']} GB | **{last['score']}%** | {last['verdict']} | "
            f"{last.get('mode', '-')} | {'OK' if last['structure_ok'] else 'FAIL'} | "
            f"{last['read_ratio']*100:.2f}% | `{sha}` | {n} |")
    lines.append("")
    lines.append("> 判定標準：>=99.5 EXCELLENT｜>=99 GOOD｜>=95 DEGRADED｜<95 RISK")
    lines.append("> 修復用法：日後懷疑損壞時，重跑 `--full`，與帳本最早基準的 SHA-256 比對，即可定位是否被改動。")
    lines.append("> **重要**：`sample` 只證明「取樣點可讀」，不等於全檔無壞軌；要當成修復基準，務必至少跑一次 `--full`。")
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="ISO health audit with repair baseline")
    ap.add_argument("--root", default=str(DEFAULT_ROOT))
    ap.add_argument("--full", action="store_true", help="全量讀取並計算完整 SHA-256（慢）")
    ap.add_argument("--report", action="store_true", help="只由既有帳本輸出報告")
    ap.add_argument("--new-only", action="store_true", help="只稽核帳本裡沒見過的新檔（哥放新軟體時用）")
    ap.add_argument("--ledger", default=None, help="帳本路徑（預設放在根目錄）")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    root = Path(args.root)
    if not root.is_dir():
        print(f"[!] 根目錄不存在：{root}")
        return 2
    ledger_path = Path(args.ledger) if args.ledger else root / LEDGER_NAME
    ledger = load_ledger(ledger_path)

    if args.report:
        write_report(root, ledger, root / REPORT_NAME)
        print(f"[OK] 報告已更新：{root / REPORT_NAME}")
        return 0

    targets = [p for p in sorted(root.rglob("*"))
               if p.is_file() and p.suffix.lower() in IMAGE_EXTS]
    if args.new_only:
        seen = set(ledger.get("files", {}).keys())
        targets = [p for p in targets if str(p.relative_to(root)) not in seen]
        if not targets:
            print("[OK] 沒有新增映像檔，帳本已全部涵蓋。")
            return 0
        print(f"[*] 偵測到 {len(targets)} 個新映像檔：")
        for p in targets:
            print(f"    + {p.relative_to(root)}")
    if not targets:
        print("[!] 目錄內沒有映像檔")
        return 1

    results = []
    t_all = time.perf_counter()
    for i, p in enumerate(targets, 1):
        key = str(p.relative_to(root))
        print(f"\n[{i}/{len(targets)}] {key}  ({p.stat().st_size/1073741824:.2f} GB)")
        t0 = time.perf_counter()
        item = audit_file(p, args.full)
        dt = time.perf_counter() - t0
        print(f"    -> 健康度 {item['score']}%  {item['verdict']}  "
              f"結構 {'OK' if item['structure_ok'] else 'FAIL'}  "
              f"讀取 {item['read_ratio']*100:.2f}%  耗時 {dt:.1f}s")
        if item["structure_errors"]:
            for e in item["structure_errors"][:5]:
                print(f"       結構錯誤: {e}")
        if item["read_errors"]:
            for e in item["read_errors"][:5]:
                print(f"       讀取錯誤: {e}")
        ent = ledger["files"].setdefault(key, {"baseline": None, "history": []})
        if ent["baseline"] is None:
            ent["baseline"] = item
        ent["history"].append(item)
        results.append(item)

    ledger["updated"] = time.strftime("%Y-%m-%d %H:%M:%S")
    save_ledger(ledger_path, ledger)
    write_report(root, ledger, root / REPORT_NAME)

    print("\n" + "=" * 74)
    print(f" {'檔案':<40}{'健康度':>8}{'判定':>12}")
    print(" " + "-" * 72)
    for it in results:
        print(f" {Path(it['path']).name:<40}{it['score']:>7}%{it['verdict']:>12}")
    print("=" * 74)
    print(f" 總耗時 {time.perf_counter()-t_all:.1f}s")
    print(f" 帳本：{ledger_path}")
    print(f" 報告：{root / REPORT_NAME}")
    if args.json:
        print(json.dumps(results, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
