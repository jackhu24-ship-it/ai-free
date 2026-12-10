# MOD_LOCAL_STUDIO_SUITE_V1_SS (PG-MOD-95)

Local multimodal + remote-ops workstation suite = VoiceStudio x oMLX x CrossDesk.

## Wake-up phrasing (plain language)
- "local dubbing" / "voice clone" / "646 languages"        -> VoiceStudio
- "run a local LLM on my Mac" / "Apple MLX server"          -> oMLX (Darwin only)
- "connect to my office PC from the browser"                -> CrossDesk (LAN default)

## Hard gates
- Commercial voice output without a verified license flag -> hard block.
- oMLX on non-macOS                                        -> graceful bypass (no crash).
- VRAM >= 50.0 GB                                          -> circuit breaker.
- Congestion / load >= 0.66                                -> 1.35x damping throttle.
- Every run ends with 3-Pass DoD ZDR (0xAA -> 0x55 -> 0x00) -> 0.00 MB residual + WORM receipt.

## Layout
docs/ (spec + defense matrix) | diagrams/ (4 mermaid) | config/ | src/engine (4-phase runner)
src/kernels (tri-engine dispatcher + micro kernel) | tests/ (Gate1 whitebox, Gate2 chaos) | assets/

## Real engines (verified 2026-12-07)

| Lane | Adapter | Verified output |
| :--- | :--- | :--- |
| TTS (default) | `src/adapters/tts_adapter.py` -> **Piper** `zh_CN-huayan-medium` | WAV 235,168 bytes / 5.332 s, RTF 0.06, fully offline |
| TTS (fallback) | same adapter -> Windows SAPI | WAV 174,240 bytes / 3.95 s, `Microsoft Hanhan Desktop` |
| LLM | `src/adapters/llm_adapter.py` (oMLX -> Ollama) | `qwen2.5:3b`, 51 tokens, 513 ms |
| Remote | `src/adapters/remote_adapter.py` (TCP 52888) | probe returned `reachable=false` as data, no crash |

Piper install: `C:\Users\user\tools\piper\piper\piper.exe` + `C:\Users\user\tools\piper\voices\zh_CN-huayan-medium.onnx`
(override with `PG95_PIPER_EXE` / `PG95_PIPER_MODEL`). Missing Piper -> automatic SAPI fallback.
Run for real: `set PG95_MODE=real` then `python tests/run_test_task.py`.

## Honest limits
- oMLX stays BYPASS on Windows; it needs Apple Silicon for native MLX.
- CrossDesk needs a peer host + 6-char password for a live session.
- VoiceStudio weights are not bundled (upstream repo 404 on 2026-12-07); Piper is the shipped voice.
- The 646-language figure belongs to upstream OmniVoice, not to this module.
