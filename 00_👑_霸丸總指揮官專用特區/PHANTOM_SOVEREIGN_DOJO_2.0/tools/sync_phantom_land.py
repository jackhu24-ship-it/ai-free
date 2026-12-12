#!/usr/bin/env python3
"""sync_phantom_land.py — PHANTOM_QUEUE 審核落地同步（DOJO 2.0）

規則來源：CLAUDE.md §3~§5、§6 回流記錄；雙平台正式落地、Maker 禁自裁。
- 只處理佇列中 [x] 且未「已落地」的列
- 壓縮包不用解壓到模組庫即可預覽驗證（清單、逐檔 SHA、README 骨架、雙重撞名）
- 正式落地：解壓到暫存區 → SHA 複驗 → 搬移（重試3次）→ 回寫佇列與 CLAUDE.md → 移除來源 zip
- VS Code 環境守門：整合終端機內正式落地需 PHANTOM_ALLOW_VSCODE_LAND=1（統帥在場驗收時設定），
  否則拒絕並提示改由 AntiGravity/OpenCode 工作台執行交辦
"""
import argparse
import hashlib
import os
import re
import shutil
import sys
import time
import zipfile
from datetime import datetime
from pathlib import Path, PurePosixPath

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

NAME_RE = re.compile(r"^[a-z][a-z0-9]*(?:[_-][a-z0-9]+)*$")
DEFAULT_LIBRARY = Path(r"G:\我的雲端硬碟\260803_opencode\04_功能模組庫_Level2_Modules")


def now_str():
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 256), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def backup_file(p: Path) -> Path:
    bak = p.with_name(p.name + ".bak." + datetime.now().strftime("%Y%m%d-%H%M%S"))
    shutil.copy2(p, bak)
    return bak


def find_col(headers, keywords, default):
    for kw in keywords:
        for i, h in enumerate(headers):
            if kw in h:
                return i
    return default


def parse_queue(queue_path: Path, manual_target_col=None):
    lines = queue_path.read_text(encoding="utf-8").splitlines()
    header_idx = None
    headers = None
    for i, line in enumerate(lines):
        if line.strip().startswith("|") and "正式落地目標路徑" in line:
            header_idx = i
            headers = [c.strip() for c in line.strip().strip("|").split("|")]
            break
    if header_idx is None:
        raise ValueError("PHANTOM_QUEUE.md 找不到含「正式落地目標路徑」的表頭")
    cols = {
        "rb": find_col(headers, ["RB編號", "編號"], 0),
        "title": find_col(headers, ["標題"], 1),
        "source": find_col(headers, ["zip", "草稿", "回流"], 2),
        "target": manual_target_col if manual_target_col is not None else find_col(headers, ["正式落地目標路徑", "落地目標"], 3),
        "sha": find_col(headers, ["SHA"], 4),
        "status": find_col(headers, ["狀態"], 5),
        "time": find_col(headers, ["時間"], 6),
    }
    rows = []
    for ln in range(header_idx + 2, len(lines)):
        line = lines[ln]
        if not line.strip().startswith("|"):
            if rows:
                break
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) <= max(cols.values()):
            continue
        if set(cells[0]) <= {"-", " ", ":"}:
            continue
        rows.append({"line_no": ln, "cells": cells})
    return lines, cols, rows


def cell(row, idx):
    return row["cells"][idx] if idx < len(row["cells"]) else ""


def resolve_source(row, cols, root: Path) -> Path:
    src = cell(row, cols["source"]).strip("` ")
    p = Path(src)
    if p.is_absolute():
        return p
    cand = root / p
    if cand.exists():
        return cand
    if "/" not in src and "\\" not in src:
        for sub in ("_phantom_review/_external", "_phantom_review/_internal"):
            alt = root / sub / src
            if alt.exists():
                return alt
    return cand


def resolve_target(row, cols, library: Path) -> Path:
    tgt = cell(row, cols["target"]).strip("` ")
    p = Path(tgt)
    return p if p.is_absolute() else library / p


def validate_zip(zip_path: Path):
    errors = []
    entries = []
    if not zip_path.is_file():
        return entries, False, [f"來源壓縮包不存在：{zip_path}"]
    try:
        with zipfile.ZipFile(zip_path) as zf:
            for info in zf.infolist():
                if info.is_dir():
                    continue
                name = info.filename
                pure = PurePosixPath(name)
                if name.startswith("/") or ".." in pure.parts or re.match(r"^[a-zA-Z]:", name):
                    errors.append(f"危險路徑：{name}")
                    continue
                data = zf.read(name)
                entries.append({"name": name, "size": info.file_size, "sha": sha256_bytes(data)})
    except Exception as e:  # noqa: BLE001
        errors.append(f"壓縮包讀取失敗：{e}")
    has_readme = any(PurePosixPath(e["name"]).name.lower() == "readme.md" for e in entries)
    if not entries:
        errors.append("壓縮包無檔案項目")
    return entries, has_readme, errors


def require_land_permission(dry_run: bool) -> bool:
    if dry_run:
        return True
    if os.environ.get("VSCODE_PID") and os.environ.get("PHANTOM_ALLOW_VSCODE_LAND") != "1":
        print("[拒絕] 目前在 VS Code 工作台環境，正式落地/清理須由 AntiGravity 或 OpenCode 工作台執行交辦；")
        print("       若統帥本人在此終端機驗收並要同場落地，請先設定環境變數 PHANTOM_ALLOW_VSCODE_LAND=1")
        return False
    return True


def update_table_cell(lines, line_no, cols, new_status, new_time):
    cells = [c.strip() for c in lines[line_no].strip().strip("|").split("|")]
    cells[cols["status"]] = new_status
    cells[cols["time"]] = new_time
    lines[line_no] = "| " + " | ".join(cells) + " |"


def update_claude_record(root: Path, rb: str, status: str, tstr: str):
    claude = root / "CLAUDE.md"
    if not claude.is_file() or not rb:
        print(f"[警告] 找不到 CLAUDE.md 或 RB 編號，略過回流記錄同步：{rb}")
        return
    lines = claude.read_text(encoding="utf-8").splitlines()
    for i, line in enumerate(lines):
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells and cells[0] == rb:
            backup_file(claude)
            if len(cells) >= 5:
                cells[3] = status
                cells[4] = tstr
            lines[i] = "| " + " | ".join(cells) + " |"
            claude.write_text("\n".join(lines) + "\n", encoding="utf-8")
            print(f"[CLAUDE] {rb} 記錄已更新：{status}")
            return
    print(f"[警告] CLAUDE.md §6 找不到 {rb} 記錄列，僅更新佇列")


def land_row(row, cols, root, library, dry_run, init_skeleton, queue_targets):
    rb = cell(row, cols["rb"])
    status = cell(row, cols["status"])
    src = resolve_source(row, cols, root)
    tgt = resolve_target(row, cols, library)
    folder = tgt.name
    print(f"\n== {rb} {cell(row, cols['title'])} ==")
    print(f"  來源：{src}")
    print(f"  目標：{tgt}")
    if "[x]" not in status or "已落地" in status:
        print("  略過：狀態非 [x] 未落地")
        return True
    if not NAME_RE.match(folder):
        print(f"  [失敗] 模組名不合規：{folder}（須 ^[a-z][a-z0-9]*(?:[_-][a-z0-9]+)*$）")
        return False
    if queue_targets.count(folder) > 1:
        print(f"  [失敗] 撞名（佇列重複）：{folder}")
        return False
    if tgt.exists():
        print(f"  [失敗] 撞名（模組庫已存在）：{tgt}，須加後綴，不得覆蓋")
        return False
    entries, has_readme, errors = validate_zip(src)
    for e in entries:
        print(f"    - {e['name']} ({e['size']} B, sha {e['sha'][:10]}…)")
    if errors:
        for err in errors:
            print(f"  [失敗] {err}")
        return False
    if not has_readme and not init_skeleton:
        print("  [失敗] 缺 README.md 骨架（可用 --init-skeleton 補最小骨架）")
        return False
    if not has_readme and init_skeleton:
        print("  將補最小 README.md 骨架：README.md")
    if dry_run:
        print("  [dry-run] 預覽通過，未實際搬移")
        return True
    if not require_land_permission(dry_run=False):
        return False
    # 解壓到暫存區
    staging = root / "_phantom_review" / ".staging" / f"{rb}-{datetime.now().strftime('%H%M%S')}"
    staging.mkdir(parents=True, exist_ok=True)
    try:
        with zipfile.ZipFile(src) as zf:
            zf.extractall(staging)
        tops = {PurePosixPath(e["name"]).parts[0] for e in entries}
        if len(tops) == 1 and (staging / list(tops)[0]).is_dir():
            top = list(tops)[0]
            module_dir = staging / top
        else:
            top = None
            module_dir = staging
        if not has_readme and init_skeleton:
            (module_dir / "README.md").write_text(f"# {folder}\n\n（待補充模組說明）\n", encoding="utf-8")
        tgt.parent.mkdir(parents=True, exist_ok=True)
        ok = False
        for attempt in range(3):
            try:
                shutil.move(str(module_dir), str(tgt))
                ok = True
                break
            except OSError as e:
                print(f"  搬移重試 {attempt+1}/3 失敗：{e}")
                time.sleep(1 + attempt)
        if not ok:
            print("  [失敗] 搬移未完成，來源保留")
            return False
        # 落地後 SHA 複驗
        for e in entries:
            rel = e["name"][len(top) + 1:] if top else e["name"]
            landed = tgt / rel
            if not landed.is_file() or sha256_file(landed) != e["sha"]:
                print(f"  [失敗] 落地 SHA 不符：{rel}，來源保留以利查核")
                return False
        print("  [驗證] 落地檔案 SHA-256 全部一致")
        return ("LANDED", rb)
    finally:
        if staging.exists() and (not (staging / folder).exists() or True):
            shutil.rmtree(staging, ignore_errors=True)


def clean_bak(root: Path, dry_run: bool):
    cands = set(root.glob("*.bak*"))
    review = root / "_phantom_review"
    if review.exists():
        cands.update(review.rglob("*.bak*"))
    cands = sorted(p for p in cands if p.is_file())
    print(f"找到 .bak 備份檔 {len(cands)} 個：")
    for p in cands:
        print(f"  - {p}")
    if dry_run:
        print("[dry-run] 僅預覽，未刪除")
        return 0
    if not require_land_permission(dry_run=False):
        return 1
    for p in cands:
        p.unlink()
        print(f"  已刪除：{p}")
    return 0


def main():
    ap = argparse.ArgumentParser(description="PHANTOM_QUEUE 審核落地同步")
    ap.add_argument("--dry-run", action="store_true", help="只預覽驗證，不搬移不刪除")
    ap.add_argument("--init-skeleton", action="store_true", help="缺 README.md 時補最小骨架")
    ap.add_argument("--clean-bak", action="store_true", help="清理 .bak 備份檔")
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1], help="DOJO 根目錄")
    ap.add_argument("--library", type=Path, default=DEFAULT_LIBRARY, help="Level2 模組庫根目錄")
    ap.add_argument("--column", type=int, default=None, help="手動指定正式落地目標路徑欄位索引（0起）")
    args = ap.parse_args()
    root: Path = args.root
    if args.clean_bak:
        return clean_bak(root, args.dry_run)
    queue = root / "PHANTOM_QUEUE.md"
    if not queue.is_file():
        print(f"[錯誤] 找不到佇列清單：{queue}")
        return 2
    try:
        lines, cols, rows = parse_queue(queue, args.column)
    except ValueError as e:
        print(f"[錯誤] {e}")
        return 2
    print(f"佇列共 {len(rows)} 列，模組庫：{args.library}")
    queue_targets = []
    for r in rows:
        t = cell(r, cols["target"]).strip("` ")
        queue_targets.append(Path(t).name.rstrip("/\\"))
    fails = 0
    landed = []
    for row in rows:
        res = land_row(row, cols, root, args.library, args.dry_run, args.init_skeleton, queue_targets)
        if res is False:
            fails += 1
        elif isinstance(res, tuple) and res[0] == "LANDED":
            landed.append((row, res[1]))
    if landed:
        backup_file(queue)
        tstr = now_str()
        cur_lines = queue.read_text(encoding="utf-8").splitlines()
        for row, rb in landed:
            update_table_cell(cur_lines, row["line_no"], cols, "已落地", tstr)
            update_claude_record(root, rb, "已落地", tstr)
        queue.write_text("\n".join(cur_lines) + "\n", encoding="utf-8")
        for row, rb in landed:
            src = resolve_source(row, cols, root)
            if src.is_file():
                src.unlink()
                print(f"[完成] {rb} 已落地，暫存來源已移除：{src}")
    print(f"\n彙總：成功/略過 {len(rows)-fails} 列，失敗 {fails} 列" + (f"，本次落地 {len(landed)} 列" if landed else ""))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
