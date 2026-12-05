# MOD_REMOTION_HEADLESS_RENDER_V3_SS

Deterministic, parameterized, headless video rendering engine for PHANToM GRID.

> Status: SS-Tier V3. Every frame in this module is produced by a real
> `chrome --headless=new --screenshot` process and every video is stitched by
> a real `ffmpeg` call and verified by `ffprobe -count_frames`. No frame, no
> duration, no loudness figure and no VRAM figure is ever invented.

---

## 1. Why this module exists

Presentation pipelines that rely on an AI agent to author per-frame animation
code are non-deterministic: the same brief yields different frames each run,
and a drifting agent can silently produce a video that violates broadcast
safe-area or loudness contracts. This module removes the agent from the frame
loop entirely.

The AI is allowed to write **one JSON document**. The renderer then owns
everything that must be reproducible: layout math, frame count, encoding
parameters, safe-area compliance and the wipe receipt.

```
JSON schedule  ->  frozen HTML template  ->  Chrome per-frame capture
               ->  ffmpeg H.264 stitch     ->  ffprobe frame verification
               ->  pixel safe-area audit   ->  3-pass ZDR  ->  WORM receipt
```

## 2. The frozen template contract

`templates/locked_hero.html` is a single self-contained page. It reads its
state from the URL fragment (`#frame=12&total=90&title=...&y=0.5`), draws
synchronously on a `<canvas>` plus DOM nodes, and sets
`document.body[data-rendered]` when complete.

Because the snapshot must be identical across machines, the template is
subject to a hard CSS ban list enforced by `TemplateFreezer`:

| Banned construct  | Reason |
| :--- | :--- |
| `@keyframes` | frame timing becomes dependent on wall clock |
| `animation:` | same, plus indeterminate delay |
| `transition:` | snapshot may capture a mid-interpolation state |
| `will-change:` | compositor-layer promotion changes rasterisation |
| `@-webkit-keyframes` | vendor-aliased form of the above |

Templates are also sealed by a SHA-256 digest over every source file in the
template directory (sorted, name + bytes + separator). The pipeline only
renders when the digest matches the digest recorded at seal time, so a
one-byte edit to the template is a hard rejection rather than a silent
visual drift.

## 3. Four-phase lifecycle

| Phase | Work | Failure mode |
| :--- | :--- | :--- |
| 1 Ingress | template hash verify + CSS scan + schema/time/safe-zone/LUFS/HITL validation | typed gate exception, nothing rendered |
| 2 Staging | 50 GB VRAM breaker, 1.35x damping plan, EBU R128 measurement when audio supplied | circuit breaker / loudness rejection |
| 3 Compute | Chrome headless capture at 1080x1920, PNG IHDR check, TMR frame vote, ffmpeg stitch, ffprobe frame-count equality | capture or encode error |
| 4 Governance | PIL luma scan of the outer 10% bands, zero-PII distillation, 3-pass overwrite, WORM receipt | pixel violation, no seal |

## 4. Hard gates (all evaluated on real data)

| Gate | Contract | Enforced in |
| :--- | :--- | :--- |
| Template freeze | SHA-256 over real template bytes | `TemplateFreezer.verify` |
| CSS ban | regex scan over real template source | `TemplateFreezer.scan_css` |
| Title safe arithmetic | `0.10 <= safe_y_norm <= 0.90` | `ScheduleGate.parse` |
| Title safe pixels | outer 10% band max luma <= 118 | `runner._audit_title_safe` |
| Loudness | integrated LUFS <= -14.0 | `ffmpeg_stitcher.measure_lufs` |
| HITL confidence | `confidence >= 0.95` | `ScheduleGate.parse` |
| VRAM breaker | declared GB < 50.0 | `render_kernel.check_vram` |
| TMR vote | 2-of-3 majority, 3-way split rejected | `render_kernel.tmr_frame_vote` |
| Frame integrity | captured == encoded == ffprobe `nb_read_frames` | `runner.run` |
| Residue | 3-pass `0xAA -> 0x55 -> 0x00`, scan residual == 0 | `zdr_audit.ZdrVault` |

## 5. Honesty contract

Three fields in the report exist purely so an operator can see what was
actually measured on this host:

```json
"honesty": {
  "frames_are_real_chrome_captures": true,
  "mp4_verified_by_ffprobe": true,
  "vram_measured_on_host": false,
  "loudness_measured": false
}
```

* `vram_measured_on_host` is `false` whenever NVML is unavailable. The report
  then carries `"backend": "UNAVAILABLE"` and `"used_gb": null`. The module
  never substitutes a plausible-looking number.
* `loudness_measured` is `false` unless a real audio file was supplied and
  `ebur128` returned a parseable integrated value.
* `fps` is reported from the ffprobe stream, not from the requested parameter.

## 6. 8% sovereign gate

Rule: an automated pipeline may not self-approve a scene it is not sure about.
Any scene declaring `confidence < 0.95` raises `SovereignHitlLockError` and
the run stops before a single frame is captured, so a human decides. This is
the deliberate 8% hand-back in the 92/8 split.

## 7. Measured results on the build host

| Item | Value | Source |
| :--- | :--- | :--- |
| Renderer | Chrome headless + libx264 | process invocation |
| Frame size | 1080 x 1920 | PNG IHDR + ffprobe |
| Smoke render | 3 frames, 78,037 byte MP4 | `ffprobe -count_frames` |
| ZDR bytes overwritten | 4,330,785 | byte scan of retained buffers |
| ZDR residual | 0.00 MB | post-wipe scan |
| VRAM | UNAVAILABLE (no NVML) | probe |
| Loudness | MEASURED when audio supplied | `ebur128` |

## 8. Drawers

```
01_Specs/                 this document + Table 01
02_double_track_code/     kernel, capture, stitcher, zdr, runner
03_cli/                   command line entry point
04_tests_and_verification/ Gate 1 + Gate 2 harness
assets/                   cover image, audit receipts
config/                   task spec + sample schedule
diagrams/                 four Mermaid sources
docs/                     Table 01 rendered form
templates/                frozen HTML template
```
