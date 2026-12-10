#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM GRID :: 大腦三模式輪測 (Brain Mode Rotation Test)
================================================================================
依序點火 Free Cloud → RUST → OLLAMA → DUAL，每一站實讀 SSOT 與 :9090 遙測回執，
最後自動回填 Dual-Brain 待命。全程只信真實檔案與真實 HTTP，不造假 (Rule 186/194)。

用法
  python scripts/brain_mode_rotation.py
  python scripts/brain_mode_rotation.py --keep <mode>   # 測完停在指定模式
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.engine.switch_brain import switch_brain  # noqa: E402

CONFIG_PATH = REPO_ROOT / "config" / "active_brain_state.json"
TELEMETRY = "http://127.0.0.1:9090/telemetry/state"

ROTATION = [
    ("free", "Free Cloud (免費雲端)"),
    ("rust", "RUST Core (本機肌肉)"),
    ("ollama", "OLLAMA (本機眼睛)"),
    ("dual", "Dual-Brain (Rust + Ollama)"),
]


def read_state() -> dict:
    try:
        return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except Exception:
        return {}


def read_telemetry() -> dict:
    try:
        req = urllib.request.Request(TELEMETRY, headers={"User-Agent": "phantom-grid/rotation"})
        with urllib.request.urlopen(req, timeout=4) as resp:
            return json.loads(resp.read().decode("utf-8", "replace"))
    except Exception:
        return {}


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="Brain mode rotation test")
    ap.add_argument("--keep", default="dual", choices=[m for m, _ in ROTATION],
                    help="測完停留的模式（預設 dual）")
    args = ap.parse_args()

    rows, fails = [], 0
    print("\n  PHANToM GRID :: 大腦三模式輪測")
    print(f"  {time.strftime('%Y-%m-%d %H:%M:%S')}")
    print("  " + "-" * 66)
    print(f"  {'模式':<26}{'SSOT':<10}{'遙測 brain':<12}{'判定'}")
    print("  " + "-" * 66)

    for mode, label in ROTATION:
        res = switch_brain(mode, f"Rotation test -> {mode}")
        time.sleep(0.35)
        st = read_state()
        tel = read_telemetry()
        ssot_brain = st.get("active_brain")
        tel_brain = tel.get("compute_brain", tel.get("brain_id"))
        ok = int(res.get("active_brain", -1)) == int(ssot_brain if ssot_brain is not None else -99)
        if not ok:
            fails += 1
        rows.append({
            "mode": mode, "label": label, "brain": res.get("active_brain"),
            "ssot": ssot_brain, "telemetry": tel_brain,
            "telemetry_synced": res.get("telemetry_synced"), "ok": ok,
        })
        print(f"  {label:<26}{str(ssot_brain):<10}{str(tel_brain):<12}"
              f"{'PASS' if ok else 'FAIL'}")

    if args.keep != "dual":
        switch_brain(args.keep, "Rotation test finished, stay as commanded")
    else:
        switch_brain("dual", "Rotation test finished, back to Dual-Brain standby")
    time.sleep(0.2)
    final = read_state()
    print("  " + "-" * 66)
    print(f"  輪測 {len(rows)} 站  PASS {len(rows) - fails}  FAIL {fails}")
    print(f"  最終停留: brain={final.get('active_brain')} ({final.get('brain_name')})")
    print("  " + "-" * 66 + "\n")
    return 0 if fails == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
