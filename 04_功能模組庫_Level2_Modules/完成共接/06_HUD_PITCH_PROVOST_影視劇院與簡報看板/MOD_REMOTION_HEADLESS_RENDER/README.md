# MOD_REMOTION_HEADLESS_RENDER_V3_SS

Deterministic parameterized video rendering. Real Chrome frames, real H.264,
ffprobe-verified frame counts, 3-pass wipe.

> This module exists because "the agent rendered a video" is not a verifiable
> statement. Here the agent may only write JSON; the renderer owns layout,
> timing and encoding, and the report carries measurements taken from the
> produced files.

---

## 1. What the AI is allowed to write

One JSON document:

```json
{
  "scenes": [
    {
      "scene_id": "open",
      "template_name": "locked_hero.html",
      "start_sec": 0.0,
      "duration_sec": 1.0,
      "safe_y_norm": 0.50,
      "lufs": -14.0,
      "confidence": 0.99,
      "assets": { "title": "SOVEREIGN RENDER", "sub": "DETERMINISTIC FRAME CAPTURE" }
    }
  ]
}
```

Nothing else. No animation code, no per-frame logic, no timing decisions.

## 2. Pipeline

```
Phase 1 INGRESS : template SHA-256 + CSS ban scan + schema/time/safezone/LUFS/HITL
Phase 2 STAGING : 50 GB VRAM breaker + 1.35x damping plan + EBU R128 (if audio)
Phase 3 COMPUTE : chrome --headless per frame -> PNG IHDR check -> TMR vote
                  -> ffmpeg libx264 -> ffprobe -count_frames equality
Phase 4 GOVERN  : PIL luma scan of outer 10% bands -> zero-PII distill
                  -> 3-pass overwrite -> WORM receipt
```

## 3. Why the template is frozen

A CSS `transition` or `@keyframes` means the snapshot depends on wall-clock
time, so two runs of the same scene differ. That breaks reproducibility and
silently breaks safe-area compliance. The freezer therefore rejects the file
before any capture:

| Banned | Regex |
| :--- | :--- |
| `@keyframes` | `@keyframes` |
| `animation:` | `(?<![-\w])animation\s*:` |
| `transition:` | `(?<![-\w])transition\s*:` |
| `will-change:` | `will-change\s*:` |
| `@-webkit-keyframes` | `@-webkit-keyframes` |

The template digest is SHA-256 over sorted `(name, bytes)` pairs, so a one-byte
edit changes the seal and the run is rejected with `TemplateTamperError`.

## 4. Two independent safe-area checks

1. **Arithmetic** - the declared `safe_y_norm` must be within `[0.10, 0.90]`.
2. **Pixels** - after rendering, the top and bottom 10% bands are converted to
   luma and the maximum must stay `<= 118`.

The second check exists because a template can honour the declaration and still
overflow: at `safe_y_norm = 0.10` the declared value is legal, but the caption
block still pushes white glyphs into the top band. Only the pixel check catches
it. The suite asserts exactly that case.

## 5. Honesty fields

```json
"honesty": {
  "frames_are_real_chrome_captures": true,
  "mp4_verified_by_ffprobe": true,
  "vram_measured_on_host": false,
  "loudness_measured": false
}
```

`vram_measured_on_host` is `false` on a host without NVML, and the probe block
then reports `"backend": "UNAVAILABLE"`, `"used_gb": null`. `loudness_measured`
is `false` unless a real audio file was measured through `ebur128`.

## 6. Measured on the build host

| Item | Value | Source |
| :--- | :--- | :--- |
| Engine | Chrome headless + libx264 + yuv420p | process invocation |
| Frame size | 1080 x 1920 | PNG IHDR + ffprobe |
| Smoke render | 3 frames, 78,037 byte MP4 | `ffprobe -count_frames` |
| Gate 1 + Gate 2 | 47 checks / 47 passed / 6 cases / PASS | harness |
| 12 adversarial traps | 12 / 12 intercepted | harness |
| ZDR | 3 passes, 4,330,785 bytes overwritten, 0.00 MB residual | byte scan |
| VRAM | `UNAVAILABLE` | probe |
| Loudness | measured only when audio supplied | `ebur128` |

## 7. The 12 adversarial traps

Each trap is enforced by a live code path, not by a try/except around a
hard-coded True:

1. template hash tamper
2. `@keyframes` in template
3. `transition:` in template
4. `animation:` in template
5. empty `scenes`
6. path traversal in `template_name`
7. negative `start_sec`
8. zero `duration_sec`
9. safe-zone arithmetic breach
10. declared loudness above -14 LUFS
11. HITL confidence below 0.95
12. declared VRAM at or above 50 GB

Plus three numeric-purity guards (`bool`, `NaN`, `str`) and a three-way TMR
divergence that must be rejected rather than outvoted.

## 8. CLI

```bash
python 03_cli/remotion_cli.py --schedule config/schedule_sample.json --out render_out
```

Or on Windows: `launch_remotion.bat`

## 9. Drawers

```
01_Specs/                  specification + Table 01 defense matrix
02_double_track_code/      kernel, capture, stitcher, zdr, runner
03_cli/                    command line entry point
04_tests_and_verification/ Gate 1 + Gate 2 harness
assets/                    cover image, audit receipts
config/                    task spec + sample schedule
diagrams/                  01 topology, 02 sequence, 03 state, 04 boundary
docs/                      rendered Table 01
templates/                 frozen HTML template
```
