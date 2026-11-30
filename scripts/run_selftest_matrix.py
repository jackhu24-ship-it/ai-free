#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM GRID :: 全艦輪測總表 (Sovereign Self-Test Rotation Matrix)
================================================================================
一支指令跑完全部體檢，結果壓成一張「一目了然」的計數器總表。

設計原則
  1. 只看真實探針：HTTP 實打、檔案實讀、子進程實跑，絕不造假 (Rule 186 / 194)。
  2. 每個項目都吐出「關鍵計數」，哥不用讀 log，看數字就知道有沒有跑。
  3. 純標準庫，零外部依賴；路徑全部相對推導 (Rule 205)。
  4. 唯讀為主：唯一的寫入是本腳本自己的報告檔 config/selftest_matrix_report.json。

用法
  python scripts/run_selftest_matrix.py
  python scripts/run_selftest_matrix.py --fast      # 跳過雲端實打，只查本地
  python scripts/run_selftest_matrix.py --json      # 只吐 JSON

離開碼
  0 = 全數 PASS / WARN    1 = 有 FAIL
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
import unicodedata
import urllib.error
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CONFIG_DIR = REPO_ROOT / "config"
REPORT_PATH = CONFIG_DIR / "selftest_matrix_report.json"

GROQ_BASE = "https://api.groq.com/openai/v1"
GROQ_UA = "phantom-grid/selftest-1.0"
TELEMETRY_BASE = os.environ.get("PHANTOM_TELEMETRY_URL", "http://127.0.0.1:9090")
OLLAMA_BASE = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434").rstrip("/")
if not OLLAMA_BASE.startswith("http"):
    OLLAMA_BASE = "http://" + OLLAMA_BASE

SCAN_SUFFIXES = {".py", ".json", ".yaml", ".yml", ".ps1", ".bat", ".md"}
SCAN_SKIP_PARTS = {
    ".git", "node_modules", "site-packages", "__pycache__",
    "FULL_SKILLS_BACKUP", "mirror_sandbox", ".venv", "venv",
    # 歷史封存與第三方安裝包：凍結的過去，不是現役設定，掃它只會製造雜訊
    "安裝資料", "99_歷史封存與密碼庫", "99_本機SSOT收工冷備份_Local_Snapshot",
    "99_歷史歸檔與暫存庫",
}
# 同一行只要出現下列任一字樣，即視為「已宣告退役的敘述」，不列為現役殘留
RETIRE_MARKERS = ("退役", "已移除", "已停用", "永不回流", "RETIRED")
SCAN_SKIP_NAMES = {"selftest_matrix_report.json", "run_selftest_matrix.py"}


# --------------------------------------------------------------------------- #
# 輸出工具
# --------------------------------------------------------------------------- #
def _width(text: str) -> int:
    """東亞寬字元算 2 格，讓表格在中文下仍然對齊。"""
    total = 0
    for ch in text:
        total += 2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1
    return total


def _pad(text: str, width: int) -> str:
    return text + " " * max(0, width - _width(text))


def _c(text: str, color: str) -> str:
    if not sys.stdout.isatty() or os.environ.get("NO_COLOR"):
        return text
    return f"{color}{text}\033[0m"


GREEN, YELLOW, RED, DIM = "\033[92m", "\033[93m", "\033[91m", "\033[2m"


# --------------------------------------------------------------------------- #
# HTTP 工具（一律帶 UA，避開 Cloudflare 對 python-urllib 的誤殺）
# --------------------------------------------------------------------------- #
def http_call(url: str, headers: dict | None = None, data: bytes | None = None,
              timeout: float = 12.0) -> dict:
    hdrs = {"User-Agent": GROQ_UA, "Accept": "application/json"}
    if headers:
        hdrs.update(headers)
    if data is not None:
        hdrs.setdefault("Content-Type", "application/json")
    req = urllib.request.Request(url, data=data, headers=hdrs)
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
            ms = round((time.perf_counter() - t0) * 1000)
            try:
                body = json.loads(raw.decode("utf-8", "replace"))
            except Exception:
                body = None
            return {
                "ok": True, "status": resp.status, "ms": ms,
                "body": body, "headers": dict(resp.headers), "error": None,
            }
    except urllib.error.HTTPError as e:
        raw = e.read()
        ms = round((time.perf_counter() - t0) * 1000)
        try:
            body = json.loads(raw.decode("utf-8", "replace"))
        except Exception:
            body = None
        return {"ok": False, "status": e.code, "ms": ms, "body": body,
                "headers": dict(e.headers or {}), "error": f"HTTP {e.code}"}
    except Exception as e:  # noqa: BLE001
        ms = round((time.perf_counter() - t0) * 1000)
        return {"ok": False, "status": None, "ms": ms, "body": None,
                "headers": {}, "error": f"{type(e).__name__}: {e}"}


def read_json(path: Path) -> dict | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None


# --------------------------------------------------------------------------- #
# 檢測項目
# --------------------------------------------------------------------------- #
def check_groq_models() -> dict:
    key = os.getenv("GROQ_API_KEY", "").strip()
    if not key:
        return {"status": "FAIL", "counter": "GROQ_API_KEY=EMPTY",
                "detail": "環境變數未設金鑰"}
    r = http_call(f"{GROQ_BASE}/models", {"Authorization": f"Bearer {key}"}, timeout=15)
    if not r["ok"]:
        return {"status": "FAIL", "counter": f"HTTP {r['status']}",
                "detail": (r["error"] or "")[:120]}
    ids = [m.get("id", "") for m in (r["body"] or {}).get("data", [])]
    ctx = max([m.get("context_window", 0) for m in (r["body"] or {}).get("data", [])] or [0])
    return {"status": "PASS",
            "counter": f"models={len(ids)} max_ctx={ctx} {r['ms']}ms",
            "detail": ", ".join(i for i in ids if "gpt-oss" in i or "qwen" in i)[:110]}


def check_groq_chat() -> dict:
    key = os.getenv("GROQ_API_KEY", "").strip()
    if not key:
        return {"status": "SKIP", "counter": "no key", "detail": "無金鑰可測"}
    payload = json.dumps({
        "model": "openai/gpt-oss-120b",
        "messages": [{"role": "user", "content": "Reply with exactly: MATRIX-OK"}],
        "max_tokens": 512,
        "temperature": 0,
    }).encode()
    r = http_call(f"{GROQ_BASE}/chat/completions",
                  {"Authorization": f"Bearer {key}"}, data=payload, timeout=45)
    if not r["ok"]:
        return {"status": "WARN", "counter": f"HTTP {r['status']}", "detail": (r["error"] or "")[:120]}
    body = r["body"] or {}
    txt = ((body.get("choices") or [{}])[0].get("message", {}).get("content") or "").strip()
    usage = body.get("usage") or {}
    h = {k.lower(): v for k, v in r["headers"].items()}
    lim = h.get("x-ratelimit-limit-requests", "?")
    rem = h.get("x-ratelimit-remaining-requests", "?")
    reset = h.get("x-ratelimit-reset-requests", "?")
    ok = "MATRIX-OK" in txt
    return {"status": "PASS" if ok else "WARN",
            "counter": f"{r['ms']}ms tok={usage.get('total_tokens', '?')} "
                       f"req {rem}/{lim} reset={reset}",
            "detail": f"回覆={txt[:40]!r}"}


def check_router_residue() -> dict:
    """掃現役代碼／設定／文件裡的 openrouter 殘留（歷史封存與已標註退役者不計）。

    為什麼要分「現役」與「歷史」：
      歷史紀錄（handoff 舊段、99_* 封存、備份）記的是過去發生的事，改寫它等於
      竄改審計軌跡。真正該歸零的是「還會被執行到的程式碼、設定與現役規章」。
    """
    hits: list[str] = []
    scanned = 0
    retired_marks = 0
    self_path = Path(__file__).resolve()
    for path in REPO_ROOT.rglob("*"):
        try:
            if not path.is_file() or path.suffix.lower() not in SCAN_SUFFIXES:
                continue
            if path.name in SCAN_SKIP_NAMES or path.resolve() == self_path:
                continue
            rel_parts = path.relative_to(REPO_ROOT).parts
            if any(p in SCAN_SKIP_PARTS or p.startswith(".bak_") or p.startswith("99_")
                   for p in rel_parts):
                continue
            if ".bak_" in path.name:
                continue
            scanned += 1
            text = path.read_text(encoding="utf-8", errors="replace")
            if "openrouter" not in text.lower():
                continue
            active = 0
            for line in text.splitlines():
                low = line.lower()
                if "openrouter" not in low:
                    continue
                if any(m.lower() in low for m in RETIRE_MARKERS):
                    retired_marks += 1
                else:
                    active += 1
            if active:
                hits.append(f"{path.relative_to(REPO_ROOT)}({active})")
        except Exception:
            continue
    status = "PASS" if not hits else "FAIL"
    return {"status": status,
            "counter": f"openrouter_hits={len(hits)} scanned={scanned} "
                       f"retired_marks={retired_marks}",
            "detail": ("現役殘留: " + ", ".join(hits[:5])) if hits else
                      "現役零殘留（歷史封存與已標註退役者不計）"}


def check_router_chain() -> dict:
    cfg = read_json(REPO_ROOT / "00_System" / "model_router_config.json")
    if cfg is None:
        return {"status": "FAIL", "counter": "config missing", "detail": "讀不到 model_router_config.json"}
    endpoints = list((cfg.get("endpoints") or {}).keys())
    chain = (((cfg.get("four_dimensional_trigger_protocol") or {})
              .get("dimension_4_waterfall") or {}).get("chain")) or []
    agents = cfg.get("agents") or {}
    bad_agents = [n for n, a in agents.items()
                  if str(a.get("provider", "")).lower() == "openrouter"
                  or any(str(f.get("provider", "")).lower() == "openrouter"
                         for f in (a.get("fallbacks") or []))]
    chain_ok = chain[:1] == ["groq"] and "ollama" in chain
    ok = ("openrouter" not in [e.lower() for e in endpoints]) and not bad_agents and chain_ok
    return {"status": "PASS" if ok else "FAIL",
            "counter": f"endpoints={len(endpoints)} chain={'->'.join(chain or ['?'])} agents={len(agents)}",
            "detail": (f"壞 agent={bad_agents}" if bad_agents else "瀑布鏈完整")}


def check_opencode_binding() -> dict:
    g = read_json(Path.home() / ".config" / "opencode" / "opencode.json") or {}
    p = read_json(REPO_ROOT / "opencode.json") or {}
    auth = read_json(Path.home() / ".local" / "share" / "opencode" / "auth.json") or {}
    g_model, p_model = g.get("model", ""), p.get("model", "")
    g_prov = "groq" in (g.get("provider") or {})
    p_prov = "groq" in (p.get("provider") or {})
    auth_bad = "openrouter" in auth
    ok = (g_model.startswith("groq/") and p_model.startswith("groq/")
          and g_prov and p_prov and not auth_bad)
    return {"status": "PASS" if ok else "FAIL",
            "counter": f"global={g_model} project={p_model} auth={len(auth)}prov",
            "detail": (f"auth 仍含 openrouter" if auth_bad
                       else "全域與專案皆綁 QRE(Groq)")}


def check_env_purged() -> dict:
    def get(scope: str) -> str:
        try:
            out = subprocess.run(
                ["powershell", "-NoProfile", "-Command",
                 f'[Environment]::GetEnvironmentVariable("OPENROUTER_API_KEY","{scope}")'],
                capture_output=True, text=True, timeout=25)
            return (out.stdout or "").strip()
        except Exception:
            return ""
    user_val = get("User")
    machine_val = get("Machine")
    proc_val = os.getenv("OPENROUTER_API_KEY", "")
    persisted = bool(user_val or machine_val)
    if persisted:
        status = "FAIL"
        detail = "User/Machine 持久層仍有 OPENROUTER_API_KEY 殘留"
    elif proc_val:
        status = "WARN"
        detail = ("持久層已清空；本進程仍繼承舊環境變數（父進程啟動時就帶著），"
                  "重開 OpenCode 視窗即歸零")
    else:
        status = "PASS"
        detail = "三層環境變數皆已清空"
    return {"status": status,
            "counter": f"user={len(user_val)} machine={len(machine_val)} proc={len(proc_val)}",
            "detail": detail}


def check_brain_ssot() -> dict:
    st = read_json(CONFIG_DIR / "active_brain_state.json")
    if st is None:
        return {"status": "FAIL", "counter": "state missing", "detail": "讀不到 active_brain_state.json"}
    brain = st.get("active_brain")
    ok = brain in (0, 1, 2, 3, 4, 5)
    return {"status": "PASS" if ok else "FAIL",
            "counter": f"brain={brain} phase={st.get('phase')}",
            "detail": str(st.get("brain_name", ""))[:60]}


def check_paid_fuse() -> dict:
    f = read_json(CONFIG_DIR / "paid_cloud_api_fuse.json")
    if f is None:
        return {"status": "FAIL", "counter": "fuse missing", "detail": "讀不到熔斷器狀態"}
    tripped = str(f.get("status", f.get("paid_cloud_api_fuse", ""))).upper() == "TRIPPED"
    locked = f.get("paid_cloud_api_allowed") is False
    return {"status": "PASS" if (tripped and locked) else "FAIL",
            "counter": f"fuse={f.get('status')} allowed={f.get('paid_cloud_api_allowed')}",
            "detail": "商業 Token 物理斷電中 ($0.00)"}


def check_telemetry() -> dict:
    r = http_call(f"{TELEMETRY_BASE}/telemetry/state", timeout=5)
    if not r["ok"]:
        return {"status": "WARN", "counter": f"OFFLINE {r['ms']}ms",
                "detail": f"{TELEMETRY_BASE} 未點火（跑 task 05 點火）"}
    b = r["body"] or {}
    return {"status": "PASS",
            "counter": f"brain={b.get('compute_brain', b.get('brain_id', '?'))} "
                       f"phase={b.get('lifecycle_phase', '?')} vram={b.get('vram_used_mb', '?')}MB",
            "detail": f"{r['ms']}ms 真實回應"}


def check_ollama() -> dict:
    r = http_call(f"{OLLAMA_BASE}/api/tags", timeout=6)
    if not r["ok"]:
        return {"status": "WARN", "counter": "OFFLINE", "detail": f"{OLLAMA_BASE} 無回應"}
    models = [m.get("name", "") for m in (r["body"] or {}).get("models", [])]
    return {"status": "PASS" if models else "WARN",
            "counter": f"models={len(models)} {r['ms']}ms",
            "detail": ", ".join(models[:4])[:100] or "無模型"}


def check_handoff_bridge() -> dict:
    script = REPO_ROOT / "scripts" / "antigravity_handoff_bridge.py"
    if not script.exists():
        return {"status": "SKIP", "counter": "bridge missing", "detail": "橋樑腳本不存在"}
    try:
        out = subprocess.run([sys.executable, "-X", "utf8", str(script), "--check", "--json"],
                             capture_output=True, text=True, timeout=180, cwd=str(REPO_ROOT))
    except Exception as e:  # noqa: BLE001
        return {"status": "FAIL", "counter": "timeout", "detail": str(e)[:100]}
    blob = (out.stdout or "").strip()
    data = None
    if blob.startswith("{"):
        try:
            data = json.loads(blob)
        except Exception:
            data = None
    if data is None:
        ok = out.returncode == 0
        return {"status": "PASS" if ok else "FAIL",
                "counter": f"rc={out.returncode}",
                "detail": (out.stderr or out.stdout or "")[:100].replace("\n", " ")}
    # 盡量從回執裡撈可計數的欄位
    def count(key: str) -> int | None:
        v = data.get(key)
        return len(v) if isinstance(v, list) else (v if isinstance(v, int) else None)

    synced = count("synced") or count("in_sync") or 0
    drift = count("drift") or count("drifted") or 0
    ok = bool(data.get("ok", out.returncode == 0)) and drift == 0
    return {"status": "PASS" if ok else "FAIL",
            "counter": f"synced={synced} drift={drift}",
            "detail": "母庫與 Antigravity 位元一致" if ok else "存在漂移，需 --apply"}


CHECKS = [
    ("QRE 金鑰 / 模型清單", "qre.models", check_groq_models, True),
    ("QRE 對話實打（限流計數器）", "qre.chat", check_groq_chat, True),
    ("ROUTER 全庫殘留掃描", "router.residue", check_router_residue, False),
    ("ROUTER 瀑布鏈與 Agent 綁定", "router.chain", check_router_chain, False),
    ("OpenCode 模型綁定 QRE", "opencode.binding", check_opencode_binding, False),
    ("OPENROUTER 環境變數清除", "env.purged", check_env_purged, False),
    ("大腦 SSOT 狀態", "brain.ssot", check_brain_ssot, False),
    ("商業 Token 熔斷器", "fuse.paid", check_paid_fuse, False),
    ("7 吋遙測中樞 :9090", "telemetry", check_telemetry, False),
    ("本機 Ollama 眼睛", "ollama", check_ollama, False),
    ("Handoff / Antigravity 對接", "handoff.bridge", check_handoff_bridge, False),
]


# --------------------------------------------------------------------------- #
# 主流程
# --------------------------------------------------------------------------- #
def run(fast: bool = False) -> dict:
    rows, tally = [], {"PASS": 0, "WARN": 0, "FAIL": 0, "SKIP": 0}
    t_start = time.perf_counter()
    for idx, (label, key, fn, cloud) in enumerate(CHECKS, 1):
        if fast and cloud:
            res = {"status": "SKIP", "counter": "fast mode", "detail": "略過雲端實打"}
        else:
            try:
                res = fn()
            except Exception as e:  # noqa: BLE001
                res = {"status": "FAIL", "counter": "exception",
                       "detail": f"{type(e).__name__}: {e}"[:120]}
        tally[res["status"]] = tally.get(res["status"], 0) + 1
        rows.append({"no": idx, "label": label, "key": key, **res})
    elapsed = round((time.perf_counter() - t_start), 2)
    report = {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "elapsed_sec": elapsed,
        "tally": tally,
        "total": len(rows),
        "verdict": "GREEN" if tally["FAIL"] == 0 else "RED",
        "rows": rows,
    }
    try:
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2),
                               encoding="utf-8")
    except Exception:
        pass
    return report


def render(report: dict) -> None:
    rows = report["rows"]
    w_no = 2
    w_lbl = max(_width(r["label"]) for r in rows)
    w_res = 6
    w_cnt = max(_width(str(r["counter"])) for r in rows)
    line = ("+" + "-" * (w_no + 2) + "+" + "-" * (w_lbl + 2) + "+"
            + "-" * (w_res + 2) + "+" + "-" * (w_cnt + 2) + "+")

    print()
    print("  PHANToM GRID :: 全艦輪測總表  (Sovereign Self-Test Rotation Matrix)")
    print("  " + time.strftime("%Y-%m-%d %H:%M:%S") + "  用時 " + str(report["elapsed_sec"]) + "s")
    print(line)
    print("| " + _pad("#", w_no) + " | " + _pad("檢測項目", w_lbl) + " | "
          + _pad("結果", w_res) + " | " + _pad("關鍵計數", w_cnt) + " |")
    print(line)
    for r in rows:
        st = r["status"]
        color = {"PASS": GREEN, "FAIL": RED, "WARN": YELLOW}.get(st, DIM)
        print("| " + _pad(str(r["no"]), w_no) + " | " + _pad(r["label"], w_lbl) + " | "
              + _c(_pad(st, w_res), color) + " | " + _pad(str(r["counter"]), w_cnt) + " |")
        if r.get("detail"):
            print("| " + " " * w_no + " | " + _c(_pad(r["detail"][:70], w_lbl), DIM)
                  + " | " + " " * w_res + " | " + " " * w_cnt + " |")
    print(line)
    t = report["tally"]
    verdict = report["verdict"]
    v_color = GREEN if verdict == "GREEN" else RED
    print(f"  總計 {report['total']} 項  |  "
          + _c(f"PASS {t.get('PASS', 0)}", GREEN) + "  "
          + _c(f"WARN {t.get('WARN', 0)}", YELLOW) + "  "
          + _c(f"FAIL {t.get('FAIL', 0)}", RED) + "  "
          + _c(f"SKIP {t.get('SKIP', 0)}", DIM)
          + "  |  裁決 " + _c(verdict, v_color))
    print(f"  報告已落盤: {REPORT_PATH.relative_to(REPO_ROOT)}")
    print()


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="PHANToM Grid self-test rotation matrix")
    ap.add_argument("--fast", action="store_true", help="跳過雲端實打")
    ap.add_argument("--json", action="store_true", help="只輸出 JSON")
    args = ap.parse_args()

    report = run(fast=args.fast)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        render(report)
    return 0 if report["tally"]["FAIL"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
