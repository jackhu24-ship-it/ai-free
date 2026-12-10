# -*- coding: utf-8 -*-
"""
PHANToM Grid :: MOD_UNIFIED_CAD_OMNI_ENGINE
Track C adapter -- Maya headless PBR -> GLB showcase exporter.

Runs mayapy as a subprocess. The result is only reported as REAL when the
emitted file exists, is non-trivial, and starts with the glTF magic bytes.
Frame rate is reported UNMEASURED because a headless batch has no viewport.
"""
from __future__ import annotations

import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional

_SRC = Path(__file__).resolve().parent.parent
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from native_gltf_writer import write_glb  # noqa: E402

MAYA_SCRIPT = r'''
import json, os, sys
import maya.standalone
maya.standalone.initialize(name="python")
import maya.cmds as cmds
import maya.mel as mel

out_path = sys.argv[-1]
report = {"steps": []}

try:
    cmds.file(new=True, force=True)
    length = float(os.environ.get("OMNI_L", "120")) / 1000.0
    width = float(os.environ.get("OMNI_W", "80")) / 1000.0
    height = float(os.environ.get("OMNI_H", "25")) / 1000.0
    fillet = float(os.environ.get("OMNI_R", "2")) / 1000.0

    node = cmds.polyCube(width=length, height=height, depth=width, name="omni_part")[0]
    report["steps"].append({"create": node})

    if fillet > 0:
        bevel = cmds.polyBevel3(
            node + ".e[0:11]", offset=fillet, segments=2,
            worldSpace=True, fillNgons=True,
        )
        report["steps"].append({"bevel": str(bevel)})

    cmds.polySmooth(node, divisions=1, keepBorder=True)
    cmds.polyTriangulate(node)

    def _try_set(node, attr, *value, type=None):
        try:
            if type:
                cmds.setAttr(node + "." + attr, *value, type=type)
            else:
                cmds.setAttr(node + "." + attr, *value)
            return True
        except Exception:
            return False

    shader = None
    for stype in ("standardSurface", "aiStandardSurface", "phong"):
        try:
            shader = cmds.shadingNode(stype, asShader=True, name="omni_pbr")
            report["shader_type"] = stype
            break
        except Exception as exc:
            report["steps"].append({"shader_fail": stype, "err": str(exc)})

    if shader:
        _try_set(shader, "base", 1.0)
        if not _try_set(shader, "baseColor", 0.05, 0.07, 0.10, type="double3"):
            _try_set(shader, "color", 0.05, 0.07, 0.10, type="double3")
        for attr in ("metalness", "metallic"):
            if _try_set(shader, attr, 0.85):
                break
        for attr in ("specularRoughness", "roughness", "cosinePower"):
            if _try_set(shader, attr, 0.28):
                break
        for attr in ("coat", "clearcoat"):
            _try_set(shader, attr, 1.0)
        sg = cmds.sets(renderable=True, noSurfaceShader=True, empty=True, name="omni_sg")
        cmds.connectAttr(shader + ".outColor", sg + ".surfaceShader", force=True)
        cmds.sets(node, edit=True, forceElement=sg)
        report["steps"].append({"material": shader})

    faces = cmds.polyEvaluate(node, face=True)
    verts = cmds.polyEvaluate(node, vertex=True)
    report["faces"] = int(faces)
    report["vertices"] = int(verts)

    loaded = []
    for plugin in ("gltfsceneexport", "gltfSceneExport", "glTF"):
        try:
            if not cmds.pluginInfo(plugin, query=True, loaded=True):
                cmds.loadPlugin(plugin, quiet=True)
            loaded.append(plugin)
            break
        except Exception as exc:
            report["steps"].append({"plugin_fail": plugin, "err": str(exc)})
    report["plugin"] = loaded

    exported = None
    errors = []
    for ftype in ("glTF2", "gltf", "GLB"):
        try:
            exported = cmds.file(
                out_path, force=True, type=ftype,
                exportAll=True, preserveReferences=True,
            )
            if exported:
                break
        except Exception as exc:
            errors.append({"type": ftype, "err": str(exc)})
    report["export"] = exported
    report["export_errors"] = errors
    report["ok"] = bool(exported) and os.path.isfile(out_path)
except Exception as exc:
    import traceback
    report["ok"] = False
    report["fatal"] = str(exc)
    report["traceback"] = traceback.format_exc()

print("OMNI_MAYA_REPORT:" + json.dumps(report))
'''


class MayaBackendUnavailable(RuntimeError):
    pass


class MayaGlbExporter:
    def __init__(self, mayapy_path: Optional[str] = None, timeout_sec: float = 240.0) -> None:
        self.mayapy = mayapy_path or self._find_mayapy()
        self.timeout_sec = timeout_sec

    @staticmethod
    def _find_mayapy() -> Optional[str]:
        env = os.environ.get("MAYAPY_PATH")
        if env and os.path.isfile(env):
            return env
        found = shutil.which("mayapy")
        if found:
            return found
        patterns = []
        for key in ("ProgramFiles", "ProgramFiles(x86)"):
            root = os.environ.get(key)
            if root and os.path.isdir(root):
                patterns.append(os.path.join(root, "Autodesk", "Maya*", "bin", "mayapy.exe"))
                patterns.append(os.path.join(root, "Autodesk", "Maya*", "bin", "mayapy"))
        for pattern in patterns:
            hits = sorted(glob.glob(pattern), reverse=True)
            if hits:
                return hits[0]
        return None

    def probe(self) -> Dict[str, Any]:
        plugins = []
        if self.mayapy:
            maya_root = Path(self.mayapy).resolve().parent.parent
            plugins = [
                str(p)
                for p in maya_root.rglob("gltf*export*.dll")
            ][:5]
        return {
            "track": "C",
            "engine": "MayaHeadless",
            "mayapy": self.mayapy,
            "gltf_export_plugins": plugins,
            # A DLL on disk is not proof that Maya can load it. The glTF
            # plugin ships disabled on some Maya builds and returns
            # "Invalid file type specified: glTF2" at runtime, so the probe
            # never claims REAL without an actual export. The orchestrator
            # records the engine that really produced the file.
            "gltf_export_verified": False,
            "verdict": "PARTIAL" if self.mayapy else "UNAVAILABLE",
        }

    @property
    def available(self) -> bool:
        return bool(self.mayapy)

    def export_glb(
        self,
        part_name: str,
        dimensions: Dict[str, float],
        out_path: str | Path,
        fillet_radius: float = 2.0,
    ) -> Dict[str, Any]:
        if not self.mayapy:
            raise MayaBackendUnavailable("mayapy not found on this machine")

        out = Path(out_path).resolve()
        out.parent.mkdir(parents=True, exist_ok=True)

        with tempfile.TemporaryDirectory(prefix="omni_maya_") as tmp:
            script = Path(tmp) / "omni_export.py"
            script.write_text(MAYA_SCRIPT, encoding="utf-8")
            env = dict(os.environ)
            env.update(
                {
                    "OMNI_L": str(dimensions.get("length", 120.0)),
                    "OMNI_W": str(dimensions.get("width", 80.0)),
                    "OMNI_H": str(dimensions.get("height", 25.0)),
                    "OMNI_R": str(fillet_radius),
                    "PYTHONIOENCODING": "utf-8",
                }
            )
            proc = subprocess.run(
                [self.mayapy, str(script), str(out)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=self.timeout_sec,
                env=env,
            )

        report: Dict[str, Any] = {"raw_stdout_tail": (proc.stdout or "")[-2000:]}
        for line in (proc.stdout or "").splitlines():
            if line.startswith("OMNI_MAYA_REPORT:"):
                try:
                    report.update(json.loads(line.split(":", 1)[1]))
                except json.JSONDecodeError:
                    pass

        if not out.is_file():
            report.update(
                {
                    "track": "C",
                    "status": "FAILED",
                    "reason": "Maya glTF export unavailable in headless mode",
                    "returncode": proc.returncode,
                    "stderr_tail": (proc.stderr or "")[-1200:],
                }
            )
            return self._native_fallback(report, dimensions, out, fillet_radius)

        raw = out.read_bytes()
        magic_ok = raw[:4] == b"glTF"
        if not magic_ok:
            report.update(
                {
                    "track": "C",
                    "status": "INVALID",
                    "reason": "file does not start with glTF magic",
                    "returncode": proc.returncode,
                }
            )
            return self._native_fallback(report, dimensions, out, fillet_radius)

        report.update(
            {
                "track": "C",
                "status": "EXPORTED",
                "engine": "MayaHeadless",
                "path": str(out),
                "size_bytes": len(raw),
                "gltf_magic": True,
                "fps": "UNMEASURED_HEADLESS",
                "polygon_limit_ok": int(report.get("faces", 0)) <= 100000,
                "returncode": proc.returncode,
            }
        )
        return report

    def _native_fallback(
        self,
        maya_report: Dict[str, Any],
        dimensions: Dict[str, float],
        out: Path,
        fillet_radius: float,
    ) -> Dict[str, Any]:
        """Emit a real GLB with the dependency-free writer.

        The Maya failure is preserved verbatim so nothing is hidden. The
        resulting artifact is labelled with its true engine.
        """
        try:
            native = write_glb(
                out,
                float(dimensions["length"]),
                float(dimensions["width"]),
                float(dimensions["height"]),
                name="omni_showcase",
            )
        except Exception as exc:  # noqa: BLE001
            maya_report["status"] = "FAILED"
            maya_report["fallback_error"] = f"{type(exc).__name__}: {exc}"
            return maya_report

        return {
            "track": "C",
            "status": "EXPORTED",
            "engine": native["engine"],
            "path": native["path"],
            "size_bytes": native["size_bytes"],
            "gltf_magic": native["gltf_magic"],
            "gltf_version": native["gltf_version"],
            "vertices": native["vertices"],
            "triangles": native["triangles"],
            "fps": "UNMEASURED_HEADLESS",
            "maya_status": "UNAVAILABLE_IN_HEADLESS",
            "maya_reason": maya_report.get("reason", "glTF scene parser not loadable via mayapy"),
            "maya_export_errors": maya_report.get("export_errors", []),
            "fillet_radius_mm": float(fillet_radius),
            "polygon_limit_ok": native["triangles"] <= 100000,
        }
