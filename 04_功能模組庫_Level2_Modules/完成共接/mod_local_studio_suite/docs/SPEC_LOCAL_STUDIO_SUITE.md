# SPEC :: MOD_LOCAL_STUDIO_SUITE_V1_SS (PG-MOD-95)

Spec-First architecture whitepaper. Four diagrams (see ../diagrams) + one table
(./TABLE_01_DEFENSE_MATRIX.md).Pure ASCII on purpose (Rule: ASCII-safe specs).

## 1. Purpose
One deterministic entry point for three local-first engines:
  A. VoiceStudio  - 646-language offline TTS / voice clone (non-commercial weights by default)
  B. oMLX         - Apple Silicon MLX LLM server with SSD KV cache (Darwin only)
  C. CrossDesk    - browser WebRTC remote desktop, LAN-direct by default

## 2. Four-phase state machine
Phase 1 INGRESS  : whitelist engine name, license flag, host OS resolution, NaN/Inf sanitise.
Phase 2 STAGING  : fixed bytearray arena (zero-growth), VRAM watermark < 50.0 GB.
Phase 3 COMPUTE  : tri-engine dispatch, 33%/66% checkpoints, 1.35x damping on overload.
Phase 4 GOVERN.  : Pre-ZDR zero-PII distillation -> 3-Pass overwrite -> WORM SHA-256.

## 3. Safety invariants
INV-1  commercial_use=False OR commercial_license_verified=True  (VoiceStudio)
INV-2  oMLX executes only when host_os == Darwin, otherwise BYPASS_NON_MAC
INV-3  vram_gb < 50.0 always; violation raises VRAMMeltdownError
INV-4  load_ratio >= 0.66 implies damping_applied == 1.35
INV-5  post-run buffer is all zero and residual_memory_mb == 0.00
INV-6  micro-kernel P50 <= 1.85 us

## 4. Failure modes
License violation, non-Mac MLX load, public-internet remote exposure, VRAM blow-up.
Each maps to exactly one gate in TABLE_01_DEFENSE_MATRIX.md.

## 5. Real engine binding (v1.2 neural TTS)

Engines are adapters, not names. Every lane probes a real backend before it may say EXECUTED.

  TTS    src/adapters/tts_adapter.py
         backend_order = [piper, sapi]. Piper (rhasspy, MIT) runs fully offline; the shipped voice
         is zh_CN-huayan-medium.onnx (22.05 kHz mono, 60.3 MB) installed at
         C:\Users\user\tools\piper\voices\ and driven by C:\Users\user\tools\piper\piper\piper.exe.
         Resolution order: argument -> PG95_PIPER_EXE / PG95_PIPER_MODEL -> config/engines.yaml
         -> built-in path -> PATH. If Piper is absent the lane degrades to SAPI and still emits audio.
  LLM    src/adapters/llm_adapter.py
         endpoint_order = [omlx 127.0.0.1:8000/v1, ollama_fallback 127.0.0.1:11434/v1].
         oMLX remains a genuine probe. On non-Darwin the lane keeps the platform note and then
         continues to the OpenAI-compatible fallback while allow_fallback=True (default).
  REMOTE src/adapters/remote_adapter.py
         TCP direct-IP probe (default 52888) plus optional crossdesk-cli doctor --json.

Backend name, byte counts, token counts, sample rate and latency are written into the result dict,
so a caller can distinguish a real run from a stub without trusting a status string.

## 6. Verified live evidence (2026-12-07, Windows 11 x64)

  GATE 1 whitebox     : 10/10 PASS, kernel P50 0.20 us, residual 0.00 MB
  GATE 2 chaos 1000   : 1000/1000 contained, P50 19.60 us, residual 0.00 MB
  GATE 3 real engines : Piper WAV 174,240 bytes / 3.95 s (RTF about 0.06);
                        qwen2.5:3b 51 tokens / 513 ms through ollama_fallback;
                        CrossDesk TCP probe returned data, no crash
  E2E via runner      : Piper -> assets/output/demo_zh_piper.wav 235,168 bytes / 5.332 s;
                        licence violation still hard-blocked in real mode;
                        LLM lane applied 1.35x damping at load 0.70

Honest limits:
  L-1 oMLX is still BYPASS on Windows (no Apple Silicon). The lane proves routing, not MLX math.
  L-2 CrossDesk needs a peer host plus a 6-char password for a real session; this host has none.
  L-3 VoiceStudio weights are not bundled (upstream repo 404 on 2026-12-07). Piper is the shipped
      neural voice; the "646 languages" figure belongs to upstream OmniVoice and is not measured here.
  L-4 Gate latency measures routing + ZDR overhead, not synthesis throughput. Piper itself runs at
      RTF 0.06 (about 16x real time) on CPU; SAPI is slower than that on long text.
