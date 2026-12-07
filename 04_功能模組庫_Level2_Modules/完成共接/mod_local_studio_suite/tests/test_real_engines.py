# -*- coding: utf-8 -*-
"""Gate 3: real-engine smoke (TTS audio out / LLM tokens / remote probe)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.adapters.tts_adapter import list_voices, synthesize          # noqa: E402
from src.adapters.llm_adapter import complete, probe_chain             # noqa: E402
from src.adapters.remote_adapter import probe_tcp                      # noqa: E402


def main() -> int:
    fails = []
    out_dir = ROOT / "assets" / "output"
    out_dir.mkdir(parents=True, exist_ok=True)

    # A. TTS -> real wav
    voices = list_voices()
    print("[GATE3-A] installed voices:", [v["name"] for v in voices])
    zh = next((v["name"] for v in voices if v["culture"].startswith("zh")), None)
    tts = synthesize("PHANToM Grid 本地工作站實測，語音引擎已接通。", out_dir / "gate3_zh.wav", voice=zh)
    print("[GATE3-A] %s -> %s bytes / %.2fs" % (tts["backend"], tts["bytes"], tts["duration_s"]))
    if tts["bytes"] < 20000 or tts["duration_s"] < 0.8:
        fails.append("tts audio too small/short")

    # B. LLM -> real tokens
    chain = probe_chain()
    print("[GATE3-B] endpoint chain:", [(c["name"], c["reachable"]) for c in chain["probed"]])
    if not chain["chosen"]:
        fails.append("no live LLM endpoint")
    else:
        res = complete("用繁體中文回一句話：確認本地推論通道正常。", max_tokens=48)
        print("[GATE3-B] %s/%s tokens=%s %.0f ms :: %s"
              % (res["endpoint"], res["model"], res["tokens"], res["latency_ms"], res["text"][:60]))
        if not res["text"] or not res["tokens"]:
            fails.append("llm returned empty")

    # C. Remote -> TCP probe (no peer expected on this box; must not crash)
    probe = probe_tcp("127.0.0.1", 52888)
    print("[GATE3-C] crossdesk probe:", probe)
    if "reachable" not in probe:
        fails.append("remote probe malformed")

    if fails:
        print("[GATE 3 FAIL] " + " | ".join(fails))
        return 1
    print("[GATE 3 PASS] real TTS audio + real LLM tokens + remote probe handled.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
