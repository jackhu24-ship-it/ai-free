#!/usr/bin/env python3
"""mcp_phantom_server.py — DOJO 2.0 MCP 伺服器（VS Code Copilot 工具）

設計原則（統帥定版）：
- 確認動作不在靜態 HTML 假按鈕，由 VS Code 內 MCP 工具真執行，結果在 VS Code 顯示 TRUE/FALSE。
- 本版只暴露唯讀/預覽工具（dry-run、清單、驗證），正式落地/清理不在 MCP 暴露，
  仍由雙平台在授權工作台執行（sync_phantom_land.py 環境守門不變）。
- 工具回傳 VERDICT: TRUE/FALSE 明確判語，供統帥截圖與 OpenCode 端獨立覆核對帳（雙認證）。
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SYNC = ROOT / "tools" / "sync_phantom_land.py"

MODEL_REGISTRY = [
    ("guest", "fcc-fast-32k", "green", "guest 本機輕量 qwen2.5:3b 衍生 32K"),
    ("guest", "NIM Ultra 550B", "green", "guest 雲端檔位（機敏內容禁選）"),
    ("guest", "fcc-coder-32k（寫碼提取）", "green", "guest 7b coder 寫碼"),
    ("guest", "fcc-coder-32k（agent 模式）", "orange", "結構化工具呼叫未過，待重審"),
    ("host-local", "qwen3-vl:2b", "red", "主機視覺模型，未入格實測"),
    ("host-local", "qwen2.5:3b（主機base）", "red", "guest 衍生版已綠，本體待直測"),
    ("host-local", "qwen3:8b", "red", "主機通用模型，待 FCC 迴路實測"),
    ("host-local", "qwen2.5-coder:7b（主機base）", "red", "與 guest coder 同基底，host 本體待 FCC 直測"),
    ("host-local", "nomic-embed-text:latest", "red", "嵌入模型（非對話），待接 YAML/RAG 讀取測試"),
    ("host-local", "phantom-coder-sola:v2", "red", "主機專用，未經 FCC 迴路實測"),
    ("host-local", "phantom-desktopops:latest", "red", "主機專用，未經 FCC 迴路實測"),
    ("host-local", "phantom-deepalgo:latest", "red", "主機專用，未經 FCC 迴路實測"),
    ("host-local", "phantom-reviewer:latest", "red", "主機專用，未經 FCC 迴路實測"),
    ("host-local", "phantom-coder:latest", "red", "主機專用，未經 FCC 迴路實測"),
    ("host-cloud", "glm-5.3-flash:cloud", "red", "主機雲端標籤，未經 FCC 實測"),
    ("host-cloud", "glm-5.3:cloud", "red", "主機雲端標籤，未經 FCC 實測"),
    ("host-cloud", "nemotron-3-ultra:cloud", "red", "主機雲端標籤，未經 FCC 實測"),
    ("host-cloud", "nemotron-3-super:cloud", "red", "主機雲端標籤，未經 FCC 實測"),
    ("host-cloud", "minimax-m2.7:cloud", "red", "主機雲端標籤，未經 FCC 實測"),
    ("host-cloud", "minimax-m3:cloud", "red", "主機雲端標籤，未經 FCC 實測"),
    ("host-cloud", "glm-5.2:cloud", "red", "主機雲端標籤，未經 FCC 實測"),
    ("host-cloud", "gpt-oss:20b-cloud", "red", "主機雲端標籤，未經 FCC 實測"),
    ("host-cloud", "kimi-k3:cloud", "red", "主機雲端標籤，未經 FCC 實測"),
    ("host-cloud", "deepseek-v4-flash:cloud", "red", "主機雲端標籤，未經 FCC 實測"),
    ("host-cloud", "gpt-oss:120b-cloud", "red", "主機雲端標籤，未經 FCC 實測"),
]
DOT = {"green": "🟢", "red": "🔴", "orange": "🟠"}


def run_cmd(cmd, timeout=120):
    try:
        r = subprocess.run(cmd, capture_output=True, timeout=timeout)
        out = (r.stdout or b"").decode("utf-8", errors="replace")
        err = (r.stderr or b"").decode("utf-8", errors="replace")
        return r.returncode, (out + ("\n[stderr]\n" + err if err.strip() else "")).strip()
    except Exception as e:  # noqa: BLE001
        return 1, f"執行失敗：{e}"


def tool_queue_dryrun(args):
    code, out = run_cmd([sys.executable, str(SYNC), "--root", str(ROOT), "--dry-run"])
    verdict = "TRUE" if code == 0 else "FALSE"
    return f"佇列落地預覽 (dry-run)：\n{out}\nVERDICT: {verdict} (exit={code})", code == 0


def tool_cleanbak_preview(args):
    code, out = run_cmd([sys.executable, str(SYNC), "--root", str(ROOT), "--clean-bak", "--dry-run"])
    verdict = "TRUE" if code == 0 else "FALSE"
    return f"清備份預覽 (未刪除)：\n{out}\nVERDICT: {verdict} (exit={code})", code == 0


def tool_model_list(args):
    lines = ["模型清單（全部上架，顏色＝審核狀態）：", ""]
    last_group = None
    for group, name, status, desc in MODEL_REGISTRY:
        if group != last_group:
            lines.append(f"[{group}]")
            last_group = group
        lines.append(f"{DOT[status]} {name} — {desc}")
    code, out = run_cmd(["ollama", "list"], timeout=20)
    lines.append("")
    if code == 0:
        lines.append("主機 ollama list 即時輸出（節錄）：")
        lines.extend(out.splitlines()[:30])
    else:
        lines.append(f"（ollama list 不可用：{out[:200]}）")
    lines.append("VERDICT: TRUE (清單已回傳，exit=0)")
    return "\n".join(lines), True


def tool_verify_dojo(args):
    checks = []
    def chk(label, ok):
        checks.append(f"{'OK' if ok else 'FAIL'} {label}")
        return ok
    allok = True
    claude = ROOT / "CLAUDE.md"
    allok &= chk("CLAUDE.md 存在", claude.is_file())
    if claude.is_file():
        t = claude.read_text(encoding="utf-8", errors="replace")
        allok &= chk("CLAUDE.md §6 回流記錄段", "## 6." in t and "RB" in t)
    queue = ROOT / "PHANTOM_QUEUE.md"
    allok &= chk("PHANTOM_QUEUE.md 存在且含落地目標表頭", queue.is_file() and "正式落地目標路徑" in queue.read_text(encoding="utf-8", errors="replace"))
    ws = ROOT / "phantom_visual.code-workspace"
    wsok = False
    if ws.is_file():
        try:
            d = json.loads(ws.read_text(encoding="utf-8"))
            wsok = len(d.get("folders", [])) == 2 and len(d.get("tasks", {}).get("tasks", [])) == 12
        except Exception:
            wsok = False
    allok &= chk("phantom_visual.code-workspace 有效（2資料夾/12任務）", wsok)
    fd = ROOT / "FCC_VISUAL_FOUR_DIAGRAMS.md"
    fdok = False
    if fd.is_file():
        t = fd.read_text(encoding="utf-8", errors="replace")
        fdok = all(k in t for k in ("圖一", "圖二", "圖三", "圖四", "表一"))
    allok &= chk("FCC_VISUAL_FOUR_DIAGRAMS.md 四圖一表齊全", fdok)
    allok &= chk("sync_phantom_land.py 存在", SYNC.is_file())
    verdict = "TRUE" if allok else "FALSE"
    return "DOJO 建置驗證：\n" + "\n".join(checks) + f"\nVERDICT: {verdict}", allok


TOOLS = {
    "phantom_queue_dryrun": ("執行佇列落地預覽 dry-run（不搬移），回傳 TRUE/FALSE", tool_queue_dryrun),
    "phantom_cleanbak_preview": ("預覽可清理 .bak 清單（不刪除）", tool_cleanbak_preview),
    "phantom_model_list": ("列出全部 LLM 模型選單與顏色審核狀態，含主機 ollama list 即時輸出", tool_model_list),
    "phantom_verify_dojo": ("驗證 DOJO 工作台建置完整性（CLAUDE §6/佇列/workspace/四圖一表）", tool_verify_dojo),
}


def handle(msg):
    method = msg.get("method", "")
    mid = msg.get("id")
    params = msg.get("params") or {}
    if method == "initialize":
        return {"jsonrpc": "2.0", "id": mid, "result": {
            "protocolVersion": "2024-11-05",
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "phantom-dojo", "version": "1.0.0"},
        }}
    if method == "ping":
        return {"jsonrpc": "2.0", "id": mid, "result": {}}
    if method == "tools/list":
        tools = []
        for name, (desc, _fn) in TOOLS.items():
            tools.append({"name": name, "description": desc,
                          "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False}})
        return {"jsonrpc": "2.0", "id": mid, "result": {"tools": tools}}
    if method == "tools/call":
        name = (params.get("name") or "")
        arguments = params.get("arguments") or {}
        if name not in TOOLS:
            return {"jsonrpc": "2.0", "id": mid, "result": {"content": [{"type": "text", "text": f"未知工具：{name}"}], "isError": True}}
        text, ok = TOOLS[name][1](arguments)
        return {"jsonrpc": "2.0", "id": mid, "result": {"content": [{"type": "text", "text": text}], "isError": not ok}}
    if mid is None:
        return None
    return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"method not found: {method}"}}


def main():
    print(f"[phantom-dojo MCP] started root={ROOT}", file=sys.stderr, flush=True)
    for raw in sys.stdin.buffer:
        line = raw.decode("utf-8", errors="replace").strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except Exception:
            continue
        resp = handle(msg)
        if resp is not None:
            sys.stdout.buffer.write((json.dumps(resp, ensure_ascii=False) + "\n").encode("utf-8"))
            sys.stdout.buffer.flush()


if __name__ == "__main__":
    main()
