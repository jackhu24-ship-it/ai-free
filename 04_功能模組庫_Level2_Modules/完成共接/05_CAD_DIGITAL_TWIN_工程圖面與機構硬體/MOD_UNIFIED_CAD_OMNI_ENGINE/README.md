# MOD_UNIFIED_CAD_OMNI_ENGINE

One contract, three geometry tracks, one honest report.

> A CAD pipeline that reports `REAL` only when a backend actually ran. If
> SolidWorks is absent, the report says `UNAVAILABLE` and the run continues on
> the tracks that are real. Nothing is simulated into the output directory.

---

## 1. Problem

Three CAD stacks (DXF block assembly, B-Rep feature modelling, PBR showcase
export) are normally three separate tools with three separate failure modes.
An agent asked to "produce a CAD deliverable" tends to pick whichever tool it
was last told about, then report success whether or not a file was written.

This module replaces that with a capability probe per track, followed by a
routing decision that is recorded in the report.

## 2. Track model

| Track | Backend | Probe | Real path |
| :--- | :--- | :--- | :--- |
| A | `ezdxf` via `open_cad_mcp_bridge` | module import + writer open | writes a real `.dxf` with real entities and a real byte count |
| B | SolidWorks COM / SMLib B-Rep | `win32com` dispatch of `SldWorks.Application` | `UNAVAILABLE` on this host, reported as such |
| C | Maya headless / native glTF writer | `mayapy` probe + plugin load | falls back to the in-repo glTF 2.0 binary writer and emits a real `.glb` |

`backend_policy: auto` routes only to `REAL` tracks. `strict` fails the run if
an enabled track is not real - useful in CI where a silent skip is a bug.

## 3. Real output measured on the build host

| Artifact | Measurement |
| :--- | :--- |
| `output/harness_sample.dxf` | 43,546 bytes, 6 entities, DXF R2010 |
| `output/superellipsoid.glb` | 224,496 bytes, 4,704 vertices, 9,216 triangles |
| Track A status | `REAL` |
| Track B status | `UNAVAILABLE` (no SolidWorks installed) |
| Track C status | `REAL` via `NativeSuperellipsoidGLTF` |
| Maya plugin | `UNAVAILABLE_IN_HEADLESS` |
| ZDR | 2 passes, 0 residual bytes |

## 4. Geometry contract

* Dimensions are validated against `[0.01, 100000.0]` mm on ingress.
* `guard_finite` rejects `bool`, `str`, `NaN` and `Inf` before any solver runs,
  so a string `"12"` cannot slip through as a dimension.
* Fillet radius must be strictly positive; a zero radius is a hard reject.
* The native writer requires `rings >= 4` and `segments >= 6`; anything lower
  cannot form a closed surface and is refused rather than silently clamped.

## 5. Governance

* `ZdrVault` keeps the real byte buffers, overwrites them `0xAA -> 0x00`
  (configurable to 3 passes), then rescans every byte. `verified_zero` is a
  scan result, not a constant.
* VRAM is probed through NVML. On a host without it the report carries
  `measured: false` and `used_gb: null`.
* Damping is applied at the 33% / 66% critic checkpoints when a polygon budget
  or a dimension is exceeded, at factor 1.35.

## 6. Verification

```bash
python 04_tests_and_verification/run_test_task.py
```

Gate 1 checks the real artefacts (DXF byte size, entity count, GLB magic and
vertex count). Gate 2 injects hostile inputs (NaN dimension, negative fillet,
`rings=3`, path traversal, bool-as-number) and asserts each is rejected.

Measured: 47 checks, 47 passed, 6 cases, verdict `PASS`.

## 7. CLI

```bash
python 03_cli/omni_cad_cli.py --spec config/task_spec.yaml --out output
python 03_cli/omni_cad_cli.py --probe          # report track capability only
```

Or on Windows: `launch_cad.bat`

## 8. Drawers

```
01_Specs/                  specification + Table 01 defense matrix
02_double_track_code/      (see src/ in this build) kernel + adapters
03_cli/                    command line entry point
04_tests_and_verification/ Gate 1 + Gate 2 harness
assets/                    cover image, receipts
config/                    task spec
diagrams/                  01 topology, 02 sequence, 03 state, 04 boundary
docs/                      rendered Table 01
src/                       orchestrator, native glTF writer, zdr vault, adapters
```
