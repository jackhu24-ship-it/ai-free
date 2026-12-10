# -*- coding: utf-8 -*-
"""TTS adapter: Piper neural TTS (preferred) with Windows SAPI fallback.

Resolution order is explicit, not implicit:
  1. explicit argument   (piper_model / piper_exe)
  2. environment         PG95_PIPER_EXE / PG95_PIPER_MODEL
  3. config/engines.yaml (tts.piper_exe / tts.piper_model)
  4. built-in candidates (this workstation's install path)
  5. PATH                (shutil.which)

If no Piper is resolvable the adapter degrades to SAPI instead of failing,
so the lane always produces audio on a stock Windows box.
"""
import os
import re
import shutil
import subprocess
import wave
from pathlib import Path


class TTSError(RuntimeError):
    pass


DEFAULT_PIPER_EXE = r"C:\Users\user\tools\piper\piper\piper.exe"
DEFAULT_PIPER_MODEL = r"C:\Users\user\tools\piper\voices\zh_CN-huayan-medium.onnx"


def _module_root() -> Path:
    # src/adapters/tts_adapter.py -> module root
    return Path(__file__).resolve().parents[2]


def _config() -> dict:
    cfg_path = _module_root() / "config" / "engines.yaml"
    if not cfg_path.exists():
        return {}
    try:
        import yaml  # local import: config is optional
        data = yaml.safe_load(cfg_path.read_text(encoding="utf-8")) or {}
        return data.get("tts") or {}
    except Exception:
        return {}


def _powershell() -> str:
    exe = shutil.which("powershell") or shutil.which("pwsh")
    if not exe:
        raise TTSError("powershell not available for SAPI backend")
    return exe


def resolve_piper(piper_exe=None, piper_model=None):
    """Return (exe, model) or (None, None) when Piper is not installed."""
    cfg = _config()
    exe_candidates = [
        piper_exe,
        os.environ.get("PG95_PIPER_EXE"),
        cfg.get("piper_exe"),
        DEFAULT_PIPER_EXE,
        shutil.which("piper"),
    ]
    model_candidates = [
        piper_model,
        os.environ.get("PG95_PIPER_MODEL"),
        cfg.get("piper_model"),
        DEFAULT_PIPER_MODEL,
    ]
    exe = next((c for c in exe_candidates if c and Path(str(c)).exists()), None)
    model = next((c for c in model_candidates if c and Path(str(c)).exists()), None)
    if exe and model:
        return Path(str(exe)), Path(str(model))
    return None, None


def _wav_facts(path: Path) -> dict:
    with wave.open(str(path), "rb") as w:
        frames = w.getnframes()
        rate = w.getframerate() or 1
        return {
            "bytes": path.stat().st_size,
            "duration_s": round(frames / float(rate), 3),
            "sample_rate": rate,
            "channels": w.getnchannels(),
        }


def _parse_rtf(stderr: str):
    m = re.search(r"Real-time factor:\s*([0-9.]+)", stderr or "")
    return round(float(m.group(1)), 4) if m else None


def synthesize_piper(text: str, out_path: Path, model_path: Path, exe_path: Path = None) -> dict:
    exe = Path(str(exe_path)) if exe_path else resolve_piper()[0]
    if not exe or not Path(str(exe)).exists():
        raise TTSError("piper binary not found")
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    proc = subprocess.run(
        [str(exe), "--model", str(model_path), "--output_file", str(out_path)],
        input=str(text).encode("utf-8"), capture_output=True, timeout=300,
    )
    if proc.returncode != 0 or not out_path.exists() or out_path.stat().st_size == 0:
        detail = (proc.stderr or b"").decode("utf-8", "replace").strip()[:200]
        raise TTSError("piper failed rc=%s: %s" % (proc.returncode, detail))
    facts = _wav_facts(out_path)
    facts.update({
        "backend": "piper",
        "voice": Path(model_path).stem,
        "model": str(model_path),
        "path": str(out_path),
        "realtime_factor": _parse_rtf((proc.stderr or b"").decode("utf-8", "replace")),
    })
    return facts


def list_voices() -> list:
    voices = []
    exe, model = resolve_piper()
    if exe and model:
        voices.append({"name": model.stem, "culture": "zh-CN", "backend": "piper"})
    ps = ("Add-Type -AssemblyName System.Speech; "
          "(New-Object System.Speech.Synthesis.SpeechSynthesizer).GetInstalledVoices() | "
          "ForEach-Object { $_.VoiceInfo.Name + '|' + $_.VoiceInfo.Culture }")
    out = subprocess.run([_powershell(), "-NoProfile", "-Command", ps],
                         capture_output=True, text=True, timeout=30)
    for line in (out.stdout or "").splitlines():
        if "|" in line:
            name, culture = line.split("|", 1)
            voices.append({"name": name.strip(), "culture": culture.strip(), "backend": "sapi"})
    return voices


def synthesize_sapi(text: str, out_path: Path, voice: str = None) -> dict:
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    safe_text = str(text).replace("'", "''")[:2000]
    safe_out = str(out_path).replace("'", "''")
    voice_cmd = ("$s.SelectVoice('%s');" % voice.replace("'", "''")) if voice else ""
    ps = (
        "Add-Type -AssemblyName System.Speech; "
        "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
        + voice_cmd +
        "$s.SetOutputToWaveFile('%s'); $s.Speak('%s'); $s.Dispose()" % (safe_out, safe_text)
    )
    proc = subprocess.run([_powershell(), "-NoProfile", "-Command", ps],
                          capture_output=True, text=True, timeout=120)
    if not out_path.exists() or out_path.stat().st_size == 0:
        raise TTSError("SAPI produced no audio: %s" % ((proc.stderr or "").strip()[:200],))
    facts = _wav_facts(out_path)
    facts.update({"backend": "sapi", "voice": voice or "system-default", "path": str(out_path)})
    return facts


def synthesize(text: str, out_path: Path, voice: str = None,
               piper_model: Path = None, piper_exe: Path = None, prefer: str = None) -> dict:
    """Synthesize speech. Default order: piper -> sapi (see config/engines.yaml)."""
    cfg = _config()
    order = cfg.get("backend_order") or ["piper", "sapi"]
    if prefer:
        order = [prefer] + [b for b in order if b != prefer]
    errors = []
    for backend in order:
        try:
            if backend == "piper":
                exe, model = resolve_piper(piper_exe, piper_model)
                if not (exe and model):
                    errors.append("piper: not installed")
                    continue
                # A SAPI-only voice name means the caller asked for the OS voice.
                if voice and voice.lower().startswith("microsoft"):
                    errors.append("piper: caller pinned a SAPI voice")
                    continue
                return synthesize_piper(text, out_path, model, exe)
            if backend == "sapi":
                return synthesize_sapi(text, out_path, voice)
        except Exception as exc:
            errors.append("%s: %s" % (backend, str(exc)[:120]))
    raise TTSError("all TTS backends failed -> " + " | ".join(errors))
