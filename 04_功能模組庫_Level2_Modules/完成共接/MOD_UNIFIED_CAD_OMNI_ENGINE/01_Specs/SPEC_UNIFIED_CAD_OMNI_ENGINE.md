# MOD_UNIFIED_CAD_OMNI_ENGINE

**Unified CAD Omni Engine: one contract, three geometry tracks, honest status.**

Domain: `CAD_DIGITAL_TWIN` | Tier: Sovereign Level 2 | Parent: `MOD_CROSS_DOMAIN_SYNTHESIS_ENGINE`

---

## 1. Scope

A single orchestrated run produces industry-standard CAD artefacts across three
backend families while keeping one verifiable contract:

1. **Track A - 2D/3D DXF assembly.** Connector blocks, wire paths, layer
   discipline and BOM attributes, written through `ezdxf`.
2. **Track B - B-Rep feature modelling.** Solid fillet/chamfer/extrude through
   a SolidWorks COM bridge when licensed and installed.
3. **Track C - PBR showcase export.** Tessellated superellipsoid bodies exported
   as portable glTF 2.0 binary for web/AR viewers.

The engine never claims a track succeeded because the code path exists. Each
track is gated by a capability probe whose result appears verbatim in the
report.

## 2. Capability probe contract

| Probe | Method | Pass condition |
| :--- | :--- | :--- |
| `dxf_writer` | `import ezdxf`, open `Drawing("R2010")` | writer object created |
| `solidworks` | `win32com.client.Dispatch("SldWorks.Application")` | COM object with `RevisionNumber` |
| `maya_headless` | run `mayapy.exe -c` with a plugin load | non-empty result and plugin listed |
| `gltf_native` | pure-Python writer import | always available |

Probe results are one of `REAL`, `UNAVAILABLE`, `ERROR`. `auto` routing skips
non-`REAL` tracks; `strict` routing raises.

## 3. Ingress contract

`config/task_spec.yaml` declares routing, hardware limits and geometry limits.
`omni_orchestrator.py` validates every numeric field with `guard_finite`:

* reject `bool` (`True` is not a dimension),
* reject `str` (`"25.4"` is not a dimension),
* reject `NaN` / `Inf`.

Geometry bounds: `min_dimension_mm = 0.01`, `max_dimension_mm = 100000.0`,
fillet radius strictly `> 0`, polygon budget `100000`.

## 4. The native glTF 2.0 writer

`src/native_gltf_writer.py` emits a spec-compliant `.glb` with no third-party
dependency:

```
header   : magic 0x46546C67 ("glTF"), version 2, total length
chunk 0  : JSON (asset, scenes, nodes, meshes, accessors,
                 bufferViews, buffers, materials)
chunk 1  : BIN  (POSITION float32 xyz, NORMAL float32 xyz, indices uint32)
```

Material is metallic-roughness PBR with a base colour factor, so the mesh
renders correctly in a viewer without an external texture.

Surface generation is a superellipsoid swept on a `rings x segments` lattice.
`rings < 4` or `segments < 6` cannot close the surface and is rejected.

Measured output: 4,704 vertices, 9,216 triangles, 224,496 bytes.

## 5. State machine

```
INGRESS -> PROBED -> STAGED -> COMPUTE -> GOVERNANCE -> IDLE
                    |            |
                    |            +-> DAMPED (1.35x at 33%/66% critics)
                    +-> REJECT_BACKEND (strict policy)
```

Every transition is timestamped and returned in `report["transitions"]`.
Critic checkpoints at 33% and 66% compare the polygon budget and the dimension
envelope; a breach applies damping rather than silently continuing.

## 6. Governance and honesty

| Item | Contract |
| :--- | :--- |
| ZDR | `0xAA -> 0x00` (2 passes), byte-scan residual must be 0 |
| VRAM | NVML probe; absent GPU -> `measured:false`, `used_gb:null` |
| Absent software | reported `UNAVAILABLE`, never faked into a file |
| Byte counts | read from the artefact on disk, not from a constant |

## 7. Measured results on the build host

| Item | Value |
| :--- | :--- |
| Track A | `REAL` - DXF 43,546 bytes, 6 entities |
| Track B | `UNAVAILABLE` - no SolidWorks COM server |
| Track C | `REAL` - GLB 224,496 bytes, 4,704 verts, 9,216 tris |
| Maya glTF plugin | `UNAVAILABLE_IN_HEADLESS` |
| ZDR | 2 passes, `verified_zero: true`, 0.00 MB residual |
| VRAM | `UNAVAILABLE` (no NVML on host) |
| Gate 1 + Gate 2 | 47 checks / 47 passed / 6 cases / PASS |

## 8. Defect ledger

The build host's Maya installation ships the glTF scene parser DLL but `mayapy`
rejects the plugin path (`Plug-in ... was not found on MAYA_PLUG_IN_PATH`), and
`cmds.file(q=True, type=True)` reports only `mayaBinary`. Rather than shipping a
track that cannot run, Track C uses the in-repo writer and records the Maya
status as `UNAVAILABLE_IN_HEADLESS`.
