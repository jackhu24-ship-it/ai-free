# -*- coding: utf-8 -*-
"""
PHANToM Grid :: MOD_UNIFIED_CAD_OMNI_ENGINE :: command line entry point.

    python omni_cad_cli.py                     run config/sample_task.json
    python omni_cad_cli.py --task my_part.json run a caller supplied task
    python omni_cad_cli.py --probe             capability probe only, writes nothing
    python omni_cad_cli.py --json              machine readable report

The module configuration (config/task_spec.yaml) is NOT the task contract.
It holds the hardware envelope and routing policy. The task contract is a
separate document describing the part to build. Conflating the two is the
single easiest way to produce a run that looks green and builds nothing, so
the two arguments are kept apart on purpose.

Exit codes:
    0  success (all invoked tracks real or honestly unavailable, wipe clean)
    2  ingress / routing rejection (nothing written)
    3  governance fault (residual not zero)
    4  environment blocked (no task file)
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
for _p in (SRC, SRC / "adapters"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from omni_orchestrator import IngressError, UnifiedCadOmniEngine  # noqa: E402


def _load_task(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() in (".yaml", ".yml"):
        import yaml

        return yaml.safe_load(text) or {}
    return json.loads(text)


def _probe() -> dict:
    from maya_glb_exporter import MayaGlbExporter
    from open_cad_mcp_bridge import OpenCadStudioMcpBridge
    from solidworks_brep_ops import SolidWorksBrepOps

    return {
        "A_open_cad_mcp": OpenCadStudioMcpBridge.probe(),
        "B_solidworks_brep": SolidWorksBrepOps().probe(),
        "C_maya_glb": MayaGlbExporter().probe(),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Unified CAD Omni Engine")
    ap.add_argument("--task", default=str(ROOT / "config" / "sample_task.json"))
    ap.add_argument("--config", default=str(ROOT / "config" / "task_spec.yaml"))
    ap.add_argument("--out", default=None, help="workspace directory")
    ap.add_argument("--probe", action="store_true", help="capability probe only")
    ap.add_argument("--json", action="store_true", help="machine readable report")
    args = ap.parse_args()

    if args.probe:
        print(json.dumps({"mode": "probe", "tracks": _probe()}, indent=2,
                         ensure_ascii=False, default=str))
        return 0

    task_path = Path(args.task)
    if not task_path.is_file():
        print(f"[BLOCKED] task not found: {task_path}", file=sys.stderr)
        return 4

    workspace = Path(args.out) if args.out else None
    engine = UnifiedCadOmniEngine(spec_path=Path(args.config), workspace=workspace)

    try:
        task = _load_task(task_path)
        report = engine.execute(task)
    except IngressError as exc:
        print(f"[REJECT] {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:  # noqa: BLE001
        print(f"[REJECT] {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False, default=str))
    else:
        print("=" * 70)
        print(" MOD_UNIFIED_CAD_OMNI_ENGINE")
        print("=" * 70)
        print(f"  part                  {report['contract']['part_name']}")
        for t in report["tracks"]:
            detail = t.get("detail") or {}
            note = detail.get("engine") or detail.get("reasons") or ""
            if isinstance(note, list):
                note = "; ".join(str(x) for x in note)
            print(f"  track {t['track']} {t['engine']:<22} {t['status']:<12} {note}")
        for art, info in (report.get("artifacts") or {}).items():
            if isinstance(info, dict):
                size = info.get("size_bytes")
                path = info.get("path", "")
                if size is None:
                    size = info.get("bytes")
                if path:
                    print(f"  artifact {art:<12} {size} bytes  {Path(path).name}")
                else:
                    print(f"  artifact {art:<12} {size} bytes")
        zdr = report["zdr"]
        print(f"  zdr residual          {zdr.get('residual_mb')} MB "
              f"({zdr.get('passes')} passes, verified={zdr.get('verified_zero')})")
        vram = report["vram"]
        print(f"  vram measured         {vram.get('measured')} (used_gb={vram.get('used_gb')})")
        print(f"  worm sha256           {report.get('worm_sha256', '')[:32]}...")
        print("=" * 70)

    if report["zdr"].get("verified_zero") is not True:
        return 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
