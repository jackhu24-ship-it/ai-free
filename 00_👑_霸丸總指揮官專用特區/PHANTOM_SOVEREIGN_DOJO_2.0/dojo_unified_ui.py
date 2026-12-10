# -*- coding: utf-8 -*-
"""
PHANToM Grid :: DOJO Unified Sovereign UI (Rust + Ollama + Free Cloud)
Antigravity-style clean workspace UI running 100% locally on http://127.0.0.1:9099.
Zero Antigravity/Paid-Cloud quota consumption; enforces Rule 274 Paid Cloud Hard Fuse.
"""
from __future__ import annotations

import json
import os
import subprocess
import time
import urllib.request
import uuid
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, List

HOST = "127.0.0.1"
PORT = 9099
WS_ROOT = Path(r"C:\Users\user\.gemini\antigravity\worktrees\260803_opencode\lets_get_started")
HANDOFF_PATH = WS_ROOT / "handoff.md"
FUSE_PATH = Path(r"C:\Users\user\phantom_ssot_local\paid_cloud_api_fuse.json")
CONV_STORE = Path(__file__).resolve().parent / "dojo_conversations.json"
OLLAMA_URL = "http://127.0.0.1:11434"


def _load_convs() -> List[Dict[str, Any]]:
    if CONV_STORE.exists():
        try:
            return json.loads(CONV_STORE.read_text(encoding="utf-8"))
        except Exception:
            pass
    default = [{
        "id": str(uuid.uuid4())[:8],
        "title": "喚醒 PHANToM GRID",
        "project": "lets_get_started",
        "updated_at": time.time(),
        "messages": [{
            "role": "assistant",
            "engine": "SYSTEM",
            "content": "⚡ **PHANToM DOJO 統一終端已就緒（0 雲端付費額度）**\n\n可直接在下方切換：\n- **本機 Ollama 大腦**（`qwen2.5:14b` / `qwen3:8b` / `phantom-coder-sola:v2` 等）\n- **⚡ Rust / Python 終端**（直接執行本機指令、壓測、編譯與腳本）\n- **🌐 Free Cloud**（本機 Ollama 免費 `:cloud` 模型）\n\n點擊左側 **「⚡ 喚醒 PHANToM GRID」** 即可載入最新 `handoff.md` 記憶！",
            "ts": time.strftime("%H:%M"),
        }],
    }]
    _save_convs(default)
    return default


def _save_convs(convs: List[Dict[str, Any]]) -> None:
    CONV_STORE.parent.mkdir(parents=True, exist_ok=True)
    CONV_STORE.write_text(json.dumps(convs, indent=2, ensure_ascii=False), encoding="utf-8")


def _get_ollama_models() -> Dict[str, List[str]]:
    local_models, cloud_models = [], []
    try:
        with urllib.request.urlopen(f"{OLLAMA_URL}/api/tags", timeout=2) as r:
            data = json.loads(r.read().decode("utf-8"))
            for m in data.get("models", []):
                name = m.get("name", "")
                if not name or "embed" in name.lower():
                    continue
                if ":cloud" in name.lower() or "-cloud" in name.lower():
                    cloud_models.append(name)
                else:
                    local_models.append(name)
    except Exception:
        pass
    return {"local": local_models, "free_cloud": cloud_models}


def _get_system_status() -> Dict[str, Any]:
    fuse_status = "TRIPPED"
    if FUSE_PATH.exists():
        try:
            fuse_status = json.loads(FUSE_PATH.read_text(encoding="utf-8-sig")).get("status", "TRIPPED")
        except Exception:
            fuse_status = "TRIPPED"
    rust_ver = "N/A"
    try:
        cp = subprocess.run(["rustc", "--version"], capture_output=True, text=True, timeout=3)
        if cp.returncode == 0:
            rust_ver = cp.stdout.strip().split()[1]
    except Exception:
        pass
    models = _get_ollama_models()
    return {
        "rust_version": rust_ver,
        "ollama_local_count": len(models["local"]),
        "ollama_free_cloud_count": len(models["free_cloud"]),
        "models": models,
        "paid_cloud_fuse": fuse_status,
        "workspace": str(WS_ROOT),
    }


def _read_handoff_head(max_chars: int = 3500) -> str:
    if HANDOFF_PATH.exists():
        txt = HANDOFF_PATH.read_text(encoding="utf-8-sig")
        return txt[:max_chars]
    return "handoff.md not found."


SETTINGS_STORE = Path(__file__).resolve().parent / "dojo_settings.json"
BLOCKED_TOKENS = ("remove-item", "rm ", "del ", "rmdir", "format ", "shutdown", "set-executionpolicy", "reg delete", "diskpart", "mkfs")


def _load_settings() -> Dict[str, Any]:
    base = {
        "orchestrator_model": "qwen2.5:14b",
        "executor_model": "qwen2.5:3b",
        "turbo": True,
        "usage": {"local_calls": 0, "free_cloud_calls": 0, "terminal_runs": 0, "orchestrated_runs": 0},
        "pinned": [],
    }
    if SETTINGS_STORE.exists():
        try:
            base.update(json.loads(SETTINGS_STORE.read_text(encoding="utf-8")))
        except Exception:
            pass
    return base


def _save_settings(s: Dict[str, Any]) -> None:
    SETTINGS_STORE.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")


def _bump_usage(key: str) -> None:
    s = _load_settings()
    s.setdefault("usage", {})[key] = int(s["usage"].get(key, 0)) + 1
    _save_settings(s)


def _is_command_safe(cmd: str) -> bool:
    low = cmd.lower()
    return not any(tok in low for tok in BLOCKED_TOKENS)


def _run_orchestrated(user_text: str, history: List[Dict[str, Any]]) -> str:
    """Antigravity-style Orchestrator -> Executor -> Review loop (all local Ollama, 0 paid quota)."""
    s = _load_settings()
    orch, execm = s["orchestrator_model"], s["executor_model"]

    plan_prompt = (
        "You are the ORCHESTRATOR. Break the task into a short plan and at most 3 safe read-only PowerShell commands. "
        'Reply ONLY valid JSON: {"plan":"...","commands":["..."]}. Task: ' + user_text
    )
    plan_raw = _call_ollama_chat(orch, [], plan_prompt)
    plan_text, commands = plan_raw, []
    try:
        start, end = plan_raw.find("{"), plan_raw.rfind("}")
        obj = json.loads(plan_raw[start:end + 1])
        plan_text = str(obj.get("plan", ""))
        commands = [str(c) for c in obj.get("commands", [])][:3]
    except Exception:
        pass

    parts = [f"**🧭 Orchestrator (`{orch}`) 計畫**\n{plan_text}"]
    exec_outputs = []
    for c in commands:
        if not _is_command_safe(c):
            parts.append(f"**⛔ Executor 攔截高危指令**：`{c}`")
            continue
        out = _run_local_terminal(c)
        exec_outputs.append(out)
        parts.append(f"**🔧 Executor (`{execm}`) 執行**\n{out}")
        _bump_usage("terminal_runs")

    review_prompt = "You are the ORCHESTRATOR reviewing execution results. Give a 3-line verdict in Traditional Chinese.\nTask: " + user_text + "\nResults:\n" + "\n".join(exec_outputs)[:3000]
    verdict = _call_ollama_chat(orch, [], review_prompt)
    parts.append(f"**✅ Orchestrator 審查結論**\n{verdict}")
    _bump_usage("orchestrated_runs")
    return "\n\n".join(parts)


def _run_local_terminal(cmd: str) -> str:
    try:
        cp = subprocess.run(
            ["powershell", "-NoProfile", "-Command", cmd],
            cwd=str(WS_ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=60,
        )
        out = (cp.stdout or "").strip()
        err = (cp.stderr or "").strip()
        body = out if out else ""
        if err:
            body = (body + "\n\n[STDERR]\n" + err).strip()
        if not body:
            body = f"(Command completed with exit code {cp.returncode}, no output)"
        return f"**[Rust / Local Terminal | exit={cp.returncode}]**\n```powershell\n{cmd}\n```\n```text\n{body[:6000]}\n```"
    except subprocess.TimeoutExpired:
        return "**[Local Terminal Timeout > 60s]** 請縮短單次執行時間或改背景執行。"
    except Exception as exc:
        return f"**[Local Terminal Error]** `{exc}`"


def _call_ollama_chat(model: str, history: List[Dict[str, Any]], user_text: str) -> str:
    sys_prompt = (
        "你是 PHANToM Grid 指揮官小米，目前運行於 100% 本機 DOJO 統一終端（Rust + Ollama + Free Cloud，0 付費雲端額度）。"
        "請用繁體中文、精簡工程風格回答最高統帥 Jack Hu（哥）的指令。"
    )
    if "喚醒" in user_text:
        sys_prompt += "\n\n以下是最新 handoff.md 摘要：\n" + _read_handoff_head(2600)

    msgs = [{"role": "system", "content": sys_prompt}]
    for m in history[-8:]:
        if m.get("role") in ("user", "assistant"):
            msgs.append({"role": m["role"], "content": str(m.get("content", ""))[:2000]})
    msgs.append({"role": "user", "content": user_text})

    payload = json.dumps({"model": model, "messages": msgs, "stream": False}).encode("utf-8")
    req = urllib.request.Request(
        f"{OLLAMA_URL}/api/chat",
        data=payload,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data.get("message", {}).get("content", "").strip() or "(Empty reply)"
    except Exception as exc:
        return f"⚠️ Ollama (`{model}`) 呼叫失敗：`{exc}`\n請確認本機 Ollama 服務已啟動（`127.0.0.1:11434`）。"


HTML_UI = r"""<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>PHANToM DOJO — Rust + Ollama + Free Cloud</title>
<style>
  :root {
    --bg: #ffffff;
    --sidebar: #f7f8fa;
    --border: #e5e7eb;
    --text: #111827;
    --muted: #6b7280;
    --accent: #2563eb;
    --accent-hover: #1d4ed8;
    --pill-bg: #f3f4f6;
    --code-bg: #f8fafc;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0; font-family: "Segoe UI", "Microsoft JhengHei", system-ui, sans-serif;
    background: var(--bg); color: var(--text); height: 100vh; display: flex; overflow: hidden;
  }
  /* Left Sidebar — Antigravity Style */
  .sidebar {
    width: 268px; background: var(--sidebar); border-right: 1px solid var(--border);
    display: flex; flex-direction: column; padding: 14px 10px; user-select: none;
  }
  .brand {
    display: flex; align-items: center; justify-content: space-between;
    padding: 4px 10px 14px; font-weight: 700; font-size: 15px; letter-spacing: 0.3px;
  }
  .brand span.logo { display: flex; align-items: center; gap: 8px; }
  .nav-btn {
    display: flex; align-items: center; gap: 9px; width: 100%; border: none; background: transparent;
    padding: 8px 10px; border-radius: 8px; font-size: 13.5px; color: var(--text);
    cursor: pointer; text-align: left; font-family: inherit;
  }
  .nav-btn:hover { background: #eceef2; }
  .nav-btn.primary { font-weight: 600; margin-bottom: 4px; }
  .section-lbl {
    font-size: 11.5px; color: var(--muted); font-weight: 600;
    padding: 14px 10px 6px; letter-spacing: 0.3px;
  }
  .conv-list { flex: 1; overflow-y: auto; display: flex; flex-direction: column; gap: 2px; }
  .conv-item {
    padding: 8px 10px; border-radius: 8px; cursor: pointer; display: flex; flex-direction: column; gap: 2px;
  }
  .conv-item:hover { background: #eceef2; }
  .conv-item.active { background: #e8eaef; font-weight: 600; }
  .conv-title { font-size: 13px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .conv-sub { font-size: 11px; color: var(--muted); }
  .sidebar-footer { border-top: 1px solid var(--border); padding-top: 10px; margin-top: 8px; }

  /* Right Main Workspace */
  .main { flex: 1; display: flex; flex-direction: column; min-width: 0; background: var(--bg); }
  .topbar {
    height: 50px; border-bottom: 1px solid var(--border); padding: 0 22px;
    display: flex; align-items: center; justify-content: space-between; font-size: 13.5px;
  }
  .breadcrumb { color: var(--muted); display: flex; align-items: center; gap: 6px; }
  .breadcrumb b { color: var(--text); font-weight: 600; }
  .status-pills { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
  .pill {
    font-size: 11.5px; padding: 3px 9px; border-radius: 999px; background: var(--pill-bg);
    color: #374151; font-weight: 600; display: inline-flex; align-items: center; gap: 5px;
  }
  .pill.green { background: #ecfdf5; color: #047857; }
  .pill.red { background: #fef2f2; color: #b91c1c; }
  .pill.blue { background: #eff6ff; color: #1d4ed8; }

  .chat-scroll {
    flex: 1; overflow-y: auto; padding: 26px 0 18px;
  }
  .chat-inner { max-width: 860px; margin: 0 auto; padding: 0 28px; display: flex; flex-direction: column; gap: 22px; }
  .msg { display: flex; flex-direction: column; gap: 6px; }
  .msg.user { align-items: flex-end; }
  .msg.user .bubble {
    background: #f3f4f6; color: var(--text); padding: 11px 16px; border-radius: 14px;
    max-width: 82%; font-size: 14.5px; line-height: 1.6; white-space: pre-wrap;
  }
  .msg.assistant .bubble {
    background: transparent; color: var(--text); font-size: 14.5px; line-height: 1.7;
    max-width: 100%;
  }
  .msg-meta { font-size: 11.5px; color: var(--muted); display: flex; align-items: center; gap: 8px; }
  .bubble pre {
    background: #0f172a; color: #e2e8f0; padding: 12px 14px; border-radius: 10px;
    overflow-x: auto; font-family: Consolas, "Cascadia Code", monospace; font-size: 12.5px; line-height: 1.5;
  }
  .bubble code {
    background: #f1f5f9; color: #0f172a; padding: 1px 5px; border-radius: 4px;
    font-family: Consolas, monospace; font-size: 13px;
  }
  .bubble pre code { background: transparent; color: inherit; padding: 0; }

  /* Bottom Antigravity-Style Composer */
  .composer-wrap { padding: 10px 28px 20px; }
  .composer {
    max-width: 860px; margin: 0 auto; border: 1px solid #d1d5db; border-radius: 16px;
    background: #fff; padding: 12px 14px 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.04);
    transition: border-color .15s;
  }
  .composer:focus-within { border-color: #93c5fd; box-shadow: 0 2px 14px rgba(37,99,235,0.09); }
  .composer textarea {
    width: 100%; border: none; outline: none; resize: none; font-family: inherit;
    font-size: 14.5px; line-height: 1.5; min-height: 44px; max-height: 180px; color: var(--text);
  }
  .composer-bar {
    display: flex; align-items: center; justify-content: space-between; margin-top: 8px; gap: 10px;
  }
  .bar-left { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
  .model-select {
    border: 1px solid transparent; background: var(--pill-bg); color: var(--text);
    padding: 5px 10px; border-radius: 8px; font-size: 12.5px; font-weight: 600;
    cursor: pointer; outline: none; font-family: inherit;
  }
  .model-select:hover { background: #e5e7eb; }
  .bar-right { display: flex; align-items: center; gap: 10px; }
  .mode-tag { font-size: 12px; color: #047857; font-weight: 600; display: inline-flex; align-items: center; gap: 4px; }
  .send-btn {
    width: 34px; height: 34px; border-radius: 50%; border: none; background: var(--accent);
    color: #fff; font-size: 16px; cursor: pointer; display: inline-flex; align-items: center; justify-content: center;
  }
  .send-btn:hover { background: var(--accent-hover); }
  .send-btn:disabled { background: #93c5fd; cursor: wait; }

  /* Modal */
  .modal-bg {
    position: fixed; inset: 0; background: rgba(15,23,42,0.35); display: none;
    align-items: center; justify-content: center; z-index: 50;
  }
  .modal-bg.open { display: flex; }
  .modal {
    background: #fff; border-radius: 14px; padding: 22px 24px; width: 480px; max-width: 92vw;
    box-shadow: 0 20px 50px rgba(0,0,0,0.18);
  }
  .modal h3 { margin: 0 0 12px; font-size: 16px; }
  .modal pre { background: #f8fafc; padding: 12px; border-radius: 8px; font-size: 12.5px; overflow-x: auto; }
</style>
</head>
<body>
  <aside class="sidebar">
    <div class="brand">
      <span class="logo">⚡ PHANToM DOJO</span>
      <span style="font-size:11px;color:#047857;background:#ecfdf5;padding:2px 7px;border-radius:99px;">0-Paid</span>
    </div>
    <button class="nav-btn primary" onclick="newConv()">＋ New Conversation</button>
    <button class="nav-btn" onclick="quickAction('automation')">⏱ Automations</button>
    <button class="nav-btn" onclick="quickAction('custom')">🧩 Customizations (Rules / Skills)</button>
    <div class="section-lbl">Pinned Conversations</div>
    <div id="pinList" class="conv-list" style="flex:none;max-height:120px;"></div>
    <button class="nav-btn" onclick="quickAction('wake')">⚡ 喚醒 PHANToM GRID</button>
    <button class="nav-btn" onclick="quickAction('mod53')">🧪 跑 PG-MOD-53 (25/25)</button>
    <button class="nav-btn" onclick="quickAction('rust')">🦀 檢查 Rust &amp; 121 共接</button>

    <div class="section-lbl">Projects · 260803_opencode</div>
    <div id="convList" class="conv-list"></div>

    <div class="sidebar-footer">
      <button class="nav-btn" onclick="openSettings()">⚙ Settings (Models &amp; Fuse)</button>
    </div>
  </aside>

  <main class="main">
    <header class="topbar">
      <div class="breadcrumb">lets_get_started / <b id="topTitle">喚醒 PHANToM GRID</b></div>
      <div class="status-pills" id="statusPills">
        <span class="pill blue">載入系統狀態中…</span>
      </div>
    </header>

    <section class="chat-scroll" id="chatScroll">
      <div class="chat-inner" id="chatInner"></div>
    </section>

    <div class="composer-wrap">
      <div class="composer">
        <textarea id="promptBox" placeholder="輸入指令、問題，或切換 ⚡ Rust / Terminal 直接執行本機工序… (Enter 送出, Shift+Enter 換行)"></textarea>
        <div class="composer-bar">
          <div class="bar-left">
            <select id="engineSelect" class="model-select"></select>
          </div>
          <div class="bar-right">
            <span class="mode-tag" id="modeTag">🛡️ Local Sandbox</span>
            <button id="sendBtn" class="send-btn" title="送出" onclick="sendMsg()">→</button>
          </div>
        </div>
      </div>
    </div>
  </main>

  <div class="modal-bg" id="settingsModal" onclick="if(event.target===this)this.classList.remove('open')">
    <div class="modal">
      <h3>⚙ Models · Orchestrator ⇄ Executor（Antigravity 架構逆向）</h3>
      <div style="display:grid;grid-template-columns:1fr;gap:10px;margin-bottom:12px;">
        <div><b>Orchestrator Model</b><div style="font-size:12px;color:#6b7280;">規劃工作、做設計決策、審查結果（建議大模型）</div>
          <select id="orchSel" class="model-select" style="width:100%;margin-top:4px;" onchange="saveModel()"></select></div>
        <div><b>Executor Model</b><div style="font-size:12px;color:#6b7280;">執行計畫：搜尋、編輯、建置、測試（建議小而快）</div>
          <select id="execSel" class="model-select" style="width:100%;margin-top:4px;" onchange="saveModel()"></select></div>
      </div>
      <div id="usageBox" style="font-size:13px;line-height:1.8;margin-bottom:10px;"></div>
      <pre id="settingsJson">Loading...</pre>
      <div style="text-align:right;margin-top:12px;">
        <button class="model-select" onclick="document.getElementById('settingsModal').classList.remove('open')">關閉</button>
      </div>
    </div>
  </div>

<script>
let convs = [];
let activeId = null;
let sysStatus = {};

function esc(s) {
  return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
}

function renderMd(txt) {
  let s = esc(txt);
  s = s.replace(/```(\w*)\n([\s\S]*?)```/g, (_, lang, code) => `<pre><code>${code}</code></pre>`);
  s = s.replace(/`([^`]+)`/g, '<code>$1</code>');
  s = s.replace(/\*\*([^*]+)\*\*/g, '<b>$1</b>');
  s = s.replace(/\n/g, '<br>');
  return s;
}

async function init() {
  const [stRes, cRes] = await Promise.all([fetch('/api/status'), fetch('/api/conversations')]);
  sysStatus = await stRes.json();
  convs = await cRes.json();
  try { pinned = (await (await fetch('/api/settings')).json()).pinned || []; } catch (e) { pinned = []; }
  activeId = convs[0]?.id || null;

  // Populate top pills
  document.getElementById('modeTag').textContent = '🛡️ Rule 274 · Paid Cloud: ' + sysStatus.paid_cloud_fuse;
  document.getElementById('statusPills').innerHTML = `
    <span class="pill blue">🦀 Rust ${esc(sysStatus.rust_version)}</span>
    <span class="pill green">🧠 Ollama 本機 ${sysStatus.ollama_local_count}</span>
    <span class="pill blue">🌐 Free Cloud ${sysStatus.ollama_free_cloud_count}</span>
    <span class="pill red">🔴 Paid Cloud: ${esc(sysStatus.paid_cloud_fuse)}</span>
  `;

  // Populate engine selector
  const sel = document.getElementById('engineSelect');
  sel.innerHTML = '';
  const addOpt = (val, label) => {
    const o = document.createElement('option');
    o.value = val; o.textContent = label; sel.appendChild(o);
  };
  addOpt('orchestrated::auto', '🧭 Orchestrator → Executor（本機規劃＋執行＋審查）');
  addOpt('terminal::local', '⚡ Rust / PowerShell 本機終端（直接跑指令）');
  const pref = ['qwen2.5:14b', 'qwen3:8b', 'phantom-coder-sola:v2', 'qwen2.5:3b', 'llama3.2-vision:latest'];
  const locals = [...new Set([...pref.filter(m => sysStatus.models.local.includes(m)), ...sysStatus.models.local])];
  for (const m of locals) addOpt('ollama::' + m, '🧠 Ollama 本機 · ' + m);
  for (const m of sysStatus.models.free_cloud) addOpt('freecloud::' + m, '🌐 Free Cloud · ' + m);

  renderSidebar();
  renderChat();
}

let pinned = [];
async function togglePin(id, ev) {
  ev.stopPropagation();
  const res = await fetch('/api/settings', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({toggle_pin: id})});
  pinned = (await res.json()).pinned || [];
  renderSidebar();
}

function renderSidebar() {
  const item = c => `
    <div class="conv-item ${c.id === activeId ? 'active' : ''}" onclick="selectConv('${c.id}')">
      <div class="conv-title">${pinned.includes(c.id) ? '📌 ' : ''}${esc(c.title)}
        <span style="float:right;font-size:11px;opacity:.6;" onclick="togglePin('${c.id}', event)">📌</span></div>
      <div class="conv-sub">↳ ${esc(c.project || 'lets_get_started')}</div>
    </div>`;
  document.getElementById('convList').innerHTML = convs.map(item).join('');
  document.getElementById('pinList').innerHTML = convs.filter(c => pinned.includes(c.id)).map(item).join('') || '<div class="conv-sub" style="padding:4px 10px;">（點 📌 釘選）</div>';
}

function renderChat() {
  const c = convs.find(x => x.id === activeId);
  if (!c) return;
  document.getElementById('topTitle').textContent = c.title;
  const inner = document.getElementById('chatInner');
  inner.innerHTML = c.messages.map(m => `
    <div class="msg ${m.role}">
      <div class="bubble">${m.role === 'user' ? esc(m.content) : renderMd(m.content)}</div>
      <div class="msg-meta">${esc(m.engine || m.role)} · ${esc(m.ts || '')}</div>
    </div>
  `).join('');
  const sc = document.getElementById('chatScroll');
  sc.scrollTop = sc.scrollHeight;
}

function selectConv(id) { activeId = id; renderSidebar(); renderChat(); }

async function newConv() {
  const res = await fetch('/api/new_conversation', { method: 'POST' });
  const data = await res.json();
  convs = data.conversations;
  activeId = data.active_id;
  renderSidebar(); renderChat();
}

async function openSettings() {
  const res = await fetch('/api/settings');
  const s = await res.json();
  const all = [...(s.status.models.local || []), ...(s.status.models.free_cloud || [])];
  for (const [id, cur] of [['orchSel', s.orchestrator_model], ['execSel', s.executor_model]]) {
    const el = document.getElementById(id);
    el.innerHTML = all.map(m => `<option ${m === cur ? 'selected' : ''}>${esc(m)}</option>`).join('');
  }
  const u = s.usage || {};
  document.getElementById('usageBox').innerHTML =
    `🧠 本機 Ollama 呼叫 <b>${u.local_calls || 0}</b>（0 額度） · 🌐 Free Cloud <b>${u.free_cloud_calls || 0}</b> · ⚡ 終端執行 <b>${u.terminal_runs || 0}</b> · 🧭 Orchestrated <b>${u.orchestrated_runs || 0}</b><br>` +
    `🔴 Paid Cloud 熔斷：<b>${esc(s.status.paid_cloud_fuse)}</b>`;
  document.getElementById('settingsJson').textContent = JSON.stringify(s.status, null, 2);
  document.getElementById('settingsModal').classList.add('open');
}

async function saveModel() {
  await fetch('/api/settings', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      orchestrator_model: document.getElementById('orchSel').value,
      executor_model: document.getElementById('execSel').value,
    }),
  });
}

function quickAction(kind) {
  const sel = document.getElementById('engineSelect');
  const box = document.getElementById('promptBox');
  if (kind === 'wake') {
    if (sel.options.length > 1) sel.selectedIndex = 1;
    box.value = '喚醒 PHANToM GRID，簡要回報最新 handoff.md 進度與待辦事項';
    sendMsg();
  } else if (kind === 'mod53') {
    sel.value = 'terminal::local';
    box.value = 'python "04_功能模組庫_Level2_Modules\\ppt_layout_sanitizer\\tests\\test_closure.py"';
    sendMsg();
  } else if (kind === 'automation') {
    sel.value = 'terminal::local';
    box.value = 'Get-ScheduledTask | Where-Object {$_.TaskName -like "*PHANTOM*"} | Select-Object TaskName,State | Format-Table -AutoSize; "(Automations: 可用 schedule 工具建立定時任務)"';
    sendMsg();
  } else if (kind === 'custom') {
    sel.value = 'terminal::local';
    box.value = 'Get-ChildItem "C:\\Users\\user\\.gemini\\config\\skills" -Directory | Measure-Object | ForEach-Object { "Global Skills: " + $_.Count }; Get-Item "C:\\Users\\user\\.gemini\\AGENTS.md" | Select-Object Name,Length';
    sendMsg();
  } else if (kind === 'rust') {
    sel.value = 'terminal::local';
    box.value = 'rustc --version; python -c "import yaml; d=yaml.safe_load(open(\'phantom_global_config.yaml\', encoding=\'utf-8-sig\')); print(\'Sovereign Arsenals:\', len(d[\'sovereign_arsenals\']), \'Fuse:\', d[\'invariants\'].get(\'paid_cloud_api_fuse\'))"';
    sendMsg();
  }
}

async function sendMsg() {
  const box = document.getElementById('promptBox');
  const btn = document.getElementById('sendBtn');
  const text = box.value.trim();
  if (!text || btn.disabled) return;
  const engine = document.getElementById('engineSelect').value;

  const c = convs.find(x => x.id === activeId);
  if (c) {
    c.messages.push({ role: 'user', engine: 'Jack Hu', content: text, ts: 'sending...' });
    renderChat();
  }
  box.value = '';
  btn.disabled = true;

  try {
    const res = await fetch('/api/send', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ conv_id: activeId, engine, text }),
    });
    const data = await res.json();
    convs = data.conversations;
    activeId = data.active_id;
    renderSidebar(); renderChat();
  } catch (e) {
    alert('發送失敗: ' + e);
  } finally {
    btn.disabled = false;
    box.focus();
  }
}

document.getElementById('promptBox').addEventListener('keydown', e => {
  if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendMsg(); }
});

init();
</script>
</body>
</html>
"""


class DojoUIHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt: str, *args: Any) -> None:
        return  # quiet console

    def _json(self, obj: Any, code: int = 200) -> None:
        raw = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self) -> None:
        if self.path == "/" or self.path.startswith("/?"):
            raw = HTML_UI.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
            return
        if self.path == "/api/status":
            self._json(_get_system_status())
            return
        if self.path == "/api/conversations":
            self._json(_load_convs())
            return
        if self.path == "/api/settings":
            self._json({**_load_settings(), "status": _get_system_status()})
            return
        self.send_error(404)

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", "0"))
        body = json.loads(self.rfile.read(length).decode("utf-8")) if length > 0 else {}

        if self.path == "/api/new_conversation":
            convs = _load_convs()
            cid = str(uuid.uuid4())[:8]
            convs.insert(0, {
                "id": cid,
                "title": "新工序對話",
                "project": "lets_get_started",
                "updated_at": time.time(),
                "messages": [],
            })
            _save_convs(convs)
            self._json({"active_id": cid, "conversations": convs})
            return

        if self.path == "/api/settings":
            s = _load_settings()
            for k in ("orchestrator_model", "executor_model", "turbo"):
                if k in body:
                    s[k] = body[k]
            if "toggle_pin" in body:
                pins = set(s.get("pinned", []))
                pins ^= {body["toggle_pin"]}
                s["pinned"] = sorted(pins)
            _save_settings(s)
            self._json({**s, "status": _get_system_status()})
            return

        if self.path == "/api/send":
            convs = _load_convs()
            cid = body.get("conv_id")
            engine = str(body.get("engine", "terminal::local"))
            text = str(body.get("text", "")).strip()
            conv = next((c for c in convs if c["id"] == cid), convs[0])

            now_hm = time.strftime("%H:%M")
            if len(conv["messages"]) <= 1 and conv["title"] in ("新工序對話", "喚醒 PHANToM GRID"):
                conv["title"] = text[:26]
            conv["messages"].append({"role": "user", "engine": "Jack Hu", "content": text, "ts": now_hm})

            if engine == "terminal::local":
                reply = _run_local_terminal(text)
                eng_lbl = "⚡ Rust/Local Terminal"
                _bump_usage("terminal_runs")
            elif engine == "orchestrated::auto":
                reply = _run_orchestrated(text, conv["messages"][:-1])
                eng_lbl = "🧭 Orchestrator → Executor (Local)"
            elif engine.startswith("ollama::") or engine.startswith("freecloud::"):
                model_name = engine.split("::", 1)[1]
                reply = _call_ollama_chat(model_name, conv["messages"][:-1], text)
                eng_lbl = ("🌐 Free Cloud · " if engine.startswith("freecloud::") else "🧠 Ollama · ") + model_name
                _bump_usage("free_cloud_calls" if engine.startswith("freecloud::") else "local_calls")
            else:
                reply = "Unknown engine."
                eng_lbl = engine

            conv["messages"].append({"role": "assistant", "engine": eng_lbl, "content": reply, "ts": time.strftime("%H:%M")})
            conv["updated_at"] = time.time()
            _save_convs(convs)
            self._json({"active_id": conv["id"], "conversations": convs})
            return

        self.send_error(404)


def main() -> None:
    srv = ThreadingHTTPServer((HOST, PORT), DojoUIHandler)
    url = f"http://{HOST}:{PORT}"
    print(f"[PHANTOM-DOJO-UI] Running on {url} (Rust + Ollama + Free Cloud | 0 Paid Cloud)")
    if "--no-browser" not in os.sys.argv:
        try:
            webbrowser.open(url)
        except Exception:
            pass
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
