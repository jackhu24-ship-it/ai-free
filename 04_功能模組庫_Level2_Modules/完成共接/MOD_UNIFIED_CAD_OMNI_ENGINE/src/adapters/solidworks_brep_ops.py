# -*- coding: utf-8 -*-
"""
PHANToM Grid :: MOD_UNIFIED_CAD_OMNI_ENGINE
Track B adapter -- SolidWorks COM / SMLib B-Rep operations.

This machine has no SolidWorks installation. The adapter therefore reports
UNAVAILABLE and refuses to emit a fake STEP/BOM. Nothing here pretends.
"""
from __future__ import annotations

import glob
import os
import shutil
from pathlib import Path
from typing import Any, Dict, List, Optional


class BackendUnavailable(RuntimeError):
    """Raised when a physical backend is not installed on this machine."""


class SolidWorksBrepOps:
    def __init__(self, timeout_sec: float = 120.0) -> None:
        self.timeout_sec = timeout_sec
        self._probe = self._run_probe()

    # -- probe -----------------------------------------------------------
    @staticmethod
    def _registry_present() -> bool:
        try:
            import winreg

            for root in (winreg.HKEY_CLASSES_ROOT, winreg.HKEY_LOCAL_MACHINE):
                try:
                    with winreg.OpenKey(root, r"SldWorks.Application"):
                        return True
                except OSError:
                    continue
        except ImportError:
            pass
        return False

    @staticmethod
    def _program_roots() -> List[str]:
        roots: List[str] = []
        for key in ("ProgramFiles", "ProgramFiles(x86)"):
            value = os.environ.get(key)
            if value and os.path.isdir(value):
                roots.append(value)
        return roots

    @classmethod
    def _install_dirs(cls) -> List[str]:
        hits: List[str] = []
        for root in cls._program_roots():
            hits.extend(glob.glob(os.path.join(root, "SOLIDWORKS Corp", "SOLIDWORKS*")))
        return hits

    @classmethod
    def _smlib_present(cls) -> List[str]:
        hits: List[str] = []
        for root in cls._program_roots():
            hits.extend(glob.glob(os.path.join(root, "**", "SMLib*.dll"), recursive=True)[:5])
        home = Path.home()
        if home.is_dir():
            hits.extend(glob.glob(os.path.join(str(home), "**", "SMLib*.dll"), recursive=True)[:5])
        return hits

    def _run_probe(self) -> Dict[str, Any]:
        installs = self._install_dirs()
        smlib = self._smlib_present()
        pywin32 = False
        try:
            import win32com.client  # noqa: F401

            pywin32 = True
        except Exception:
            pywin32 = False
        registry = self._registry_present()
        available = bool(installs) and registry and pywin32
        verdict = "REAL" if available else "UNAVAILABLE"
        reasons: List[str] = []
        if not installs:
            reasons.append("no SOLIDWORKS install directory")
        if not registry:
            reasons.append("SldWorks.Application COM class not registered")
        if not pywin32:
            reasons.append("pywin32 not installed")
        return {
            "track": "B",
            "engine": "SolidWorksCOM+SMLib",
            "install_dirs": installs,
            "smlib_dlls": smlib,
            "pywin32": pywin32,
            "com_registered": registry,
            "verdict": verdict,
            "reasons": reasons,
        }

    def probe(self) -> Dict[str, Any]:
        return dict(self._probe)

    @property
    def available(self) -> bool:
        return self._probe["verdict"] == "REAL"

    # -- operations ------------------------------------------------------
    def _app(self):
        if not self.available:
            raise BackendUnavailable(
                "SolidWorks backend unavailable: " + "; ".join(self._probe["reasons"])
            )
        import win32com.client  # type: ignore

        return win32com.client.Dispatch("SldWorks.Application")

    def export_step(
        self,
        part_name: str,
        dimensions: Dict[str, float],
        out_path: str | Path,
        fillet_radius: float = 2.0,
    ) -> Dict[str, Any]:
        """Extrude a box, apply a fillet, export STEP. Real COM only."""
        app = self._app()
        out = Path(out_path).resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        length = float(dimensions["length"]) / 1000.0
        width = float(dimensions["width"]) / 1000.0
        height = float(dimensions["height"]) / 1000.0

        model = app.NewDocument("Part", 0, 0.0, 0.0)
        if model is None:
            raise RuntimeError("SolidWorks could not create a part document")
        sketch = model.SketchManager.InsertSketch(True)
        model.SketchManager.CreateCenterRectangle(0.0, 0.0, 0.0, length / 2.0, width / 2.0, 0.0)
        model.SketchManager.InsertSketch(True)
        model.FeatureManager.FeatureExtrusion2(
            True, False, False, 0, 0, height, 0.0, False, False, False, False,
            0.0, 0.0, False, False, False, False, True, True, True, 0, 0.0, False,
        )
        edges = model.Extension.SelectByID2("", "EDGE", 0, 0, 0, True, 0, None, 0)
        if edges and fillet_radius > 0:
            model.FeatureManager.InsertFilletFeature2(float(fillet_radius) / 1000.0)
        ok = model.SaveAs3(str(out.with_suffix(".step")), 0, 0)
        model = None
        app.ExitApp()
        if not ok or not out.with_suffix(".step").exists():
            raise RuntimeError("STEP export failed")
        return {
            "track": "B",
            "status": "EXPORTED",
            "path": str(out.with_suffix(".step")),
            "size_bytes": out.with_suffix(".step").stat().st_size,
        }

    def extract_bom(self, assembly_path: str | Path) -> List[Dict[str, Any]]:
        raise BackendUnavailable(
            "BOM extraction requires a live SolidWorks assembly; backend is unavailable here"
        )
