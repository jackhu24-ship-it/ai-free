# 02_double_track_code :: where the code actually lives

In this module the two tracks share one directory instead of nesting under this
drawer, because the orchestrator imports the adapters by plain module name and
moving them would only add path juggling.

| Track | File | Role |
| :--- | :--- | :--- |
| outer shell | `src/omni_orchestrator.py` | four-phase state machine, critic checkpoints, routing |
| Track A | `src/adapters/open_cad_mcp_bridge.py` | ezdxf DXF writer with a real reopen verification |
| Track B | `src/adapters/solidworks_brep_ops.py` | SolidWorks COM probe and STEP export, honest `UNAVAILABLE` |
| Track C | `src/adapters/maya_glb_exporter.py` | mayapy headless attempt, native GLB fallback |
| Track C writer | `src/native_gltf_writer.py` | GLB container written byte by byte, no third party |
| governance | `src/zdr_audit.py` | 2-pass overwrite vault and byte scan |

Everything under this drawer's parent is still enforced by
`04_tests_and_verification/run_test_task.py`; no file here is a mock.
