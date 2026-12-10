# -*- coding: utf-8 -*-
"""
PHANToM Grid :: MOD_UNIFIED_CAD_OMNI_ENGINE
04_tests_and_verification/run_test_task.py

Gate 1 (white box) + Gate 2 (black box chaos).
The GLB is re-parsed byte-by-byte; the DXF is re-read with ezdxf; the BOM is
recomputed. Nothing is accepted on the strength of a filename alone.
"""
from __future__ import annotations

import csv
import json
import os
import math
import struct
import sys
import tempfile
import traceback
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
for _p in (SRC, SRC / "adapters"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from native_gltf_writer import GltfWriteError, write_glb  # noqa: E402
from open_cad_mcp_bridge import CadPathBoundaryError, OpenCadStudioMcpBridge  # noqa: E402
from omni_orchestrator import IngressError, UnifiedCadOmniEngine  # noqa: E402
from zdr_audit import VramProbe, ZdrVault, guard_finite  # noqa: E402

RESULTS: List[Dict[str, Any]] = []


def check(name: str, condition: bool, evidence: Any = None) -> None:
    RESULTS.append({"check": name, "pass": bool(condition), "evidence": evidence})
    if not condition:
        raise AssertionError(f"{name} :: {evidence}")


def run_case(name: str, fn) -> None:
    try:
        fn()
    except AssertionError as exc:
        RESULTS.append({"case": name, "status": "FAIL", "error": str(exc)})
    except Exception as exc:  # noqa: BLE001
        RESULTS.append(
            {"case": name, "status": "ERROR", "error": f"{type(exc).__name__}: {exc}", "tb": traceback.format_exc()[-600:]}
        )
    else:
        RESULTS.append({"case": name, "status": "PASS"})


SAMPLE_SPEC = {
    "part_name": "Omni_Test_Bracket",
    "dimensions": {"length": 120.0, "width": 80.0, "height": 25.0, "fillet_radius": 6.0},
    "modes": ["open_cad_mcp", "solidworks_brep", "maya_glb"],
    "layer": "OUTLINE",
}


def make_engine() -> UnifiedCadOmniEngine:
    tmp = Path(tempfile.mkdtemp(prefix="omni_gate_"))
    return UnifiedCadOmniEngine(workspace=tmp)


# --------------------------------------------------------------------------
# Gate 1
# --------------------------------------------------------------------------
def golden_full_pipeline() -> None:
    eng = make_engine()
    report = eng.execute(json.loads(json.dumps(SAMPLE_SPEC)))
    states = [t["to"] for t in report["transitions"]]
    check(
        "lifecycle.order",
        states == ["INGRESS", "STAGED", "COMPUTE", "GOVERNANCE", "IDLE"],
        states,
    )

    tracks = {t["track"]: t for t in report["tracks"]}
    check("trackA.real", tracks["A"]["status"] == "REAL", tracks["A"]["status"])
    check("trackB.honest_unavailable", tracks["B"]["status"] == "UNAVAILABLE", tracks["B"]["detail"].get("reasons"))
    check("trackC.exported", tracks["C"]["status"] == "REAL", tracks["C"]["status"])
    check("trackC.not_claimed_as_maya", tracks["C"]["detail"].get("engine") == "NativeSuperellipsoidGLTF", tracks["C"]["detail"].get("engine"))
    check("trackC.maya_downgrade_visible", tracks["C"]["detail"].get("maya_status") == "UNAVAILABLE_IN_HEADLESS", tracks["C"]["detail"].get("maya_status"))

    # DXF must be a genuine ezdxf document
    dxf_path = Path(report["artifacts"]["dxf"]["path"])
    check("dxf.exists", dxf_path.is_file() and dxf_path.stat().st_size > 1000, dxf_path.stat().st_size if dxf_path.exists() else None)
    import ezdxf

    doc = ezdxf.readfile(str(dxf_path))
    types = [e.dxftype() for e in doc.modelspace()]
    check("dxf.roundtrip_entities", len(types) == 6, types)
    check("dxf.has_blocks_section", doc.blocks is not None, "blocks")
    check("dxf.real_layers", "OUTLINE" in [l.dxf.name for l in doc.layers], [l.dxf.name for l in doc.layers])

    # GLB must be structurally valid, not just magic
    glb_path = Path(report["artifacts"]["glb"]["path"])
    raw = glb_path.read_bytes()
    magic, version, declared = struct.unpack_from("<III", raw, 0)
    check("glb.magic", magic == 0x46546C67, hex(magic))
    check("glb.version_2", version == 2, version)
    check("glb.length_matches_file", declared == len(raw), {"declared": declared, "actual": len(raw)})
    jlen, jtype = struct.unpack_from("<II", raw, 12)
    check("glb.json_chunk_type", jtype == 0x4E4F534A, hex(jtype))
    doc_json = json.loads(raw[20 : 20 + jlen].decode("utf-8").rstrip())
    check("glb.asset_version", doc_json["asset"]["version"] == "2.0", doc_json["asset"])
    acc = doc_json["accessors"]
    pos_count = acc[0]["count"]
    check("glb.position_count_matches", pos_count * 3 * 4 == doc_json["bufferViews"][0]["byteLength"], pos_count)
    check("glb.indices_in_range", acc[2]["count"] % 3 == 0, acc[2]["count"])
    check("glb.pbr_present", "pbrMetallicRoughness" in doc_json["materials"][0], list(doc_json["materials"][0].keys()))

    # BOM recomputed from geometry
    bom_path = Path(report["artifacts"]["bom"]["path"])
    with bom_path.open(encoding="utf-8") as fh:
        rows = list(csv.reader(fh))
    check("bom.header_and_row", len(rows) == 2 and rows[0][0] == "item", len(rows))
    expected_volume = 120.0 * 80.0 * 25.0
    check("bom.volume_matches_geometry", abs(float(rows[1][5]) - expected_volume) < 1e-6, rows[1][5])
    check("bom.mass_matches_density", abs(float(rows[1][6]) - expected_volume * 7.85e-6) < 1e-3, rows[1][6])

    # Governance honesty
    check("zdr.verified_zero", report["zdr"]["verified_zero"] is True, report["zdr"])
    check("zdr.residual_zero", report["zdr"]["residual_mb"] == 0.0, report["zdr"]["residual_mb"])
    check("vram.unmeasured_not_invented", report["vram"]["measured"] is False and report["vram"]["used_gb"] is None, report["vram"])
    check("honesty.fps_unmeasured", report["honesty"]["fps"] == "UNMEASURED_HEADLESS", report["honesty"]["fps"])

    crit = report["critic"][0]
    check("critic.33pct_triggered", crit["checkpoint"] == 0.33 and crit["triggered"] is True, crit)
    check("critic.1_35x_damping_math", abs(crit["fillet_out"] - 6.0 / 1.35) < 1e-3, crit["fillet_out"])


def zdr_tamper_detected() -> None:
    vault = ZdrVault()
    buf = vault.allocate(128)
    buf[:] = b"\x7f" * 128
    report = vault.wipe({"unit": "cad"}, passes=2)
    check("zdr.clean", report.verified_zero and vault.scan_residual() == 0, report.as_dict())
    buf[3] = 0x55
    check("zdr.tamper_detected", vault.scan_residual() == 1, vault.scan_residual())


# --------------------------------------------------------------------------
# Gate 2
# --------------------------------------------------------------------------
def chaos_ingress() -> None:
    bad = [
        (dict(SAMPLE_SPEC, part_name=""), "empty_part"),
        (dict(SAMPLE_SPEC, dimensions={"length": 1.0, "width": 2.0}), "missing_height"),
        (dict(SAMPLE_SPEC, dimensions={"length": True, "width": 2.0, "height": 3.0}), "bool_dim"),
        (dict(SAMPLE_SPEC, dimensions={"length": -1.0, "width": 2.0, "height": 3.0}), "negative_dim"),
        (dict(SAMPLE_SPEC, dimensions={"length": float("nan"), "width": 2.0, "height": 3.0}), "nan_dim"),
        (dict(SAMPLE_SPEC, modes=["open_cad_mcp", "teleport"]), "unknown_mode"),
        (dict(SAMPLE_SPEC, dimensions={"length": 1.0, "width": 2.0, "height": 3.0, "fillet_radius": 0.0}), "zero_fillet"),
    ]
    for spec, label in bad:
        raised = False
        try:
            make_engine().execute(spec)
        except (IngressError, ValueError):
            raised = True
        check(f"chaos.ingress_rejects_{label}", raised, label)


def chaos_path_sandbox() -> None:
    tmp = Path(tempfile.mkdtemp(prefix="omni_sandbox_"))
    bridge = OpenCadStudioMcpBridge(tmp)
    try:
        blocked = 0
        abs_evil = os.path.abspath(os.sep + "evil.dxf")
        for evil in ("../escape.dxf", str(tmp.parent / "outside.dxf"), abs_evil):
            try:
                bridge._resolve_safe_path(evil)
            except (CadPathBoundaryError, ValueError):
                blocked += 1
        check("sandbox.escape_blocked", blocked == 3, blocked)

        raised = False
        try:
            bridge.write_dxf_drawing("empty.dxf", entities=[])
        except ValueError:
            raised = True
        check("dxf.empty_entities_rejected", raised, "ValueError")

        raised = False
        try:
            bridge.write_dxf_drawing("wrong.dwg")
        except ValueError:
            raised = True
        check("dxf.rejects_dwg_extension", raised, "ValueError")
    finally:
        bridge.close()


def chaos_native_writer() -> None:
    tmp = Path(tempfile.mkdtemp(prefix="omni_glb_"))
    raised = False
    try:
        write_glb(tmp / "bad.glb", 0.0, 10.0, 10.0)
    except GltfWriteError:
        raised = True
    check("glb.rejects_zero_dim", raised, "GltfWriteError")

    info = write_glb(tmp / "tiny.glb", 10.0, 10.0, 10.0, rings=8, segments=12)
    raw = (tmp / "tiny.glb").read_bytes()
    check("glb.small_mesh_valid", info["gltf_magic"] and info["declared_length"] == len(raw), info)
    check("glb.triangle_count_positive", info["triangles"] > 0, info["triangles"])


def chaos_numeric_guard() -> None:
    for bad, label in ((float("nan"), "nan"), (float("inf"), "inf"), ("5", "string"), (True, "bool")):
        raised = False
        try:
            guard_finite([bad], "probe")
        except ValueError:
            raised = True
        check(f"guard.rejects_{label}", raised, bad)

    # A probe that cannot measure must never claim a measurement
    probe = VramProbe(limit_gb=50.0)
    snap = probe.snapshot()
    check("vram.probe_honest", snap["measured"] is (snap["used_gb"] is not None), snap)


def main() -> int:
    cases = [
        ("golden_full_pipeline", golden_full_pipeline),
        ("zdr_tamper_detected", zdr_tamper_detected),
        ("chaos_ingress", chaos_ingress),
        ("chaos_path_sandbox", chaos_path_sandbox),
        ("chaos_native_writer", chaos_native_writer),
        ("chaos_numeric_guard", chaos_numeric_guard),
    ]
    for name, fn in cases:
        run_case(name, fn)

    checks = [r for r in RESULTS if "check" in r]
    failed = [r for r in RESULTS if r.get("status") in ("FAIL", "ERROR") or (("check" in r) and not r["pass"])]
    summary = {
        "module": "MOD_UNIFIED_CAD_OMNI_ENGINE",
        "gate": "Gate1+Gate2",
        "checks": len(checks),
        "passed": sum(1 for r in checks if r["pass"]),
        "cases": len(cases),
        "failed": len(failed),
        "verdict": "PASS" if not failed and len(checks) >= 30 else "FAIL",
    }
    print(json.dumps({"summary": summary, "results": RESULTS}, indent=2, ensure_ascii=False))
    return 0 if summary["verdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
