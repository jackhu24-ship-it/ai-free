# -*- coding: utf-8 -*-
"""
PHANToM Grid: Command Center to Gemini Brain Bridge
指揮所 ↔ Gemini 核心大腦共接通訊模組
功能：自動同步 docs/SYSTEM_STATUS_LATEST.md 狀態，直連 Gemini 平台
"""
import io
import os
import sys
import time
from pathlib import Path
from typing import Optional

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
        sys.stderr.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
    except Exception:
        pass

ROOT_DIR = Path(__file__).resolve().parent.parent
STATUS_PATH = ROOT_DIR / "docs" / "SYSTEM_STATUS_LATEST.md"


def get_brain_context() -> str:
    """自動讀取本地 docs/SYSTEM_STATUS_LATEST.md 作為大腦的 System Instruction"""
    if STATUS_PATH.exists():
        return STATUS_PATH.read_text(encoding="utf-8")
    return "PHANToM Grid 系統初始化就緒。"


def run_bridge_session(user_prompt: str, dry_run: bool = False, load_env: bool = True) -> Optional[str]:
    """啟動與 Gemini 核心大腦的雙向會話"""
    if dry_run:
        print(">> [Brain Bridge] (Dry-Run 離線模式) 模擬連通 Gemini 平台大腦中樞...", flush=True)
        mock_output = (
            f"TASK_SPEC (Offline Heuristic Simulation):\n"
            f"- Intent: {user_prompt}\n"
            f"- State: System Status Loaded ({len(get_brain_context())} chars)\n"
            f"- Constraints: det(R)=1.0, kappa<=0.08, VRAM<=50GB, ZDR residual=0.0\n"
            f"- Status: READY_FOR_DISPATCH"
        )
        print("\n" + "=" * 60, flush=True)
        print(">> [Gemini 大腦指令回傳 (Dry-Run)]:", flush=True)
        print("=" * 60, flush=True)
        print(mock_output, flush=True)
        print("=" * 60, flush=True)
        return mock_output

    try:
        from google import genai  # type: ignore
    except ImportError:
        print("[Bridge 報錯] 請先安裝官方 SDK: pip install google-genai", flush=True)
        return None

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key and load_env:
        env_file = ROOT_DIR / ".env"
        if env_file.exists():
            for line in env_file.read_text(encoding="utf-8", errors="replace").splitlines():
                if line.strip().startswith("GEMINI_API_KEY="):
                    api_key = line.split("=", 1)[1].strip().strip('"').strip("'")
                    break

    if not api_key:
        print("[Bridge 警告] 未偵測到 GEMINI_API_KEY 環境變數或 .env 金鑰，請先配置金鑰！", flush=True)
        print("提示：在 PowerShell 執行 [System.Environment]::SetEnvironmentVariable('GEMINI_API_KEY', '你的Key', 'User')", flush=True)
        return None

    client = genai.Client(api_key=api_key)
    system_memory = f"""
你是 PHANToM Grid 的頂層認知大腦 (Command Center)。
你與本地工程基地 (260803_opencode) 與三大辦公室完全共接。
以下是本地系統目前的最新戰況與模組竣工清單：
{get_brain_context()}

你的職責：
1. 強制維持四圖一表先行 (Spec-First) 與 Phase 1~4 治理邊界。
2. 根據指揮官指令，輸出標準 task_spec.yaml 或排程指令。
3. 嚴禁隨機抽卡與產生幻覺。
"""

    candidate_models = [
        os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite"),
        "gemini-3.5-flash",
        "gemini-3-flash-preview",
        "gemini-flash-latest",
    ]
    # 去重且保持順序
    models_to_try = []
    for m in candidate_models:
        if m and m not in models_to_try:
            models_to_try.append(m)

    last_error = None
    for model_target in models_to_try:
        print(f">> [Brain Bridge] 嘗試連通 Gemini 平台大腦中樞 (Model: {model_target})...", flush=True)
        for attempt in range(1, 3):
            try:
                response = client.models.generate_content(
                    model=model_target,
                    contents=user_prompt,
                    config={"system_instruction": system_memory},
                )
                output_text = str(response.text)
                print("\n" + "=" * 60, flush=True)
                print(f">> [Gemini 大腦指令回傳 ({model_target})]:", flush=True)
                print("=" * 60, flush=True)
                print(output_text, flush=True)
                print("=" * 60, flush=True)
                return output_text
            except Exception as e:
                err_str = str(e)
                last_error = e
                if "503" in err_str or "UNAVAILABLE" in err_str:
                    print(f"   [負載暫時飽和] {model_target} (嘗試 {attempt}/2)，等待 1.5 秒重試...", flush=True)
                    time.sleep(1.5)
                else:
                    print(f"   [模型切換] {model_target} 回傳: {e}，切換備用模型...", flush=True)
                    break

    print(f"[Bridge 錯誤] 全候選模型連線嘗試完畢，最終報錯: {last_error}", flush=True)
    return None


if __name__ == "__main__":
    prompt_arg = sys.argv[1] if len(sys.argv) > 1 else "回報當前 PHANToM Grid 系統狀態與準備就緒模組"
    is_dry = "--dry-run" in sys.argv
    if is_dry:
        prompt_arg = prompt_arg.replace("--dry-run", "").strip()
    run_bridge_session(prompt_arg, dry_run=is_dry)
