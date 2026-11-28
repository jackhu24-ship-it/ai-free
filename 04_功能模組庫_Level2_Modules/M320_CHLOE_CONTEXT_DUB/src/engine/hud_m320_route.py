"""HUD one-click route for M320 (mount on the 127.0.0.1:9091 FastAPI app).

`run_one_click` is framework-free and unit-testable; `build_router()` wraps it for FastAPI
(imported lazily so the module works where fastapi is not installed).
"""
from __future__ import annotations
import os
import re
import sys
from typing import Dict, List, Optional

sys.path.insert(0, os.path.dirname(__file__))
from m320_runner import M320ChloeContextRunner  # noqa: E402

MODULE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DEFAULT_AUDIT_DIR = os.path.join(MODULE_ROOT, "assets", "audit_receipts")
_SAFE_NAME = re.compile(r"^[A-Za-z0-9_\-]{1,64}$")


def run_one_click(project_name: str, segments: List[Dict], official_ascii_only: bool = True,
                  ranks: Optional[Dict[str, int]] = None, glossary: Optional[Dict[str, str]] = None,
                  audit_dir: Optional[str] = None, work_dir: Optional[str] = None,
                  translator=None) -> Dict:
    if not _SAFE_NAME.match(project_name):  # blocks path traversal into the wipe/work dir
        raise ValueError("project_name must match [A-Za-z0-9_-]{1,64}")
    work_dir = work_dir or rf"R:\phantom_temp\M320_{project_name}"
    runner = M320ChloeContextRunner(work_dir=work_dir, official_ascii_only=official_ascii_only,
                                    translator=translator)
    res = runner.run(segments, audit_dir or DEFAULT_AUDIT_DIR, ranks=ranks, glossary=glossary)
    segs = res["segments"]
    amber = [{"seg_id": s["seg_id"], "speaker": s["speaker"], "listener": s["listener"],
              "draft": s["translated_text"], "confidence": s["confidence"]}
             for s in segs if s["needs_human_gate"]]
    # Overflow means risky lines exceeded the 8% quota and were NOT queued: surface it, don't show green.
    led = "AMBER_PULSE" if amber else ("AMBER_WARN" if res["unreviewed_overflow"] else "GREEN_SOLID")
    return {
        "hud_border_led": led,
        "total_segments": len(segs),
        "auto_approved_count": len(segs) - len(amber),
        "human_gate_amber_queue": amber,
        "unreviewed_overflow": res["unreviewed_overflow"],
        "entities_locked": list(runner.context_graph["entities"].keys()),
        "backend": res["backend"],
        "zdr_status": res["zdr"]["status"],
        "zdr_sha256": res["zdr"]["sha256"],
        "srt": res["srt"],
    }


def build_router():
    from fastapi import APIRouter, HTTPException
    from pydantic import BaseModel

    class HudDubRequest(BaseModel):
        project_name: str
        official_ascii_only: bool = True
        segments: List[Dict]
        ranks: Optional[Dict[str, int]] = None
        glossary: Optional[Dict[str, str]] = None

    router = APIRouter(prefix="/api/m320", tags=["M320_CHLOE_CONTEXT_DUB"])

    @router.post("/one-click-dub")
    def one_click(req: HudDubRequest):  # sync def: FastAPI runs it in a threadpool, no event-loop blocking
        try:
            return run_one_click(req.project_name, req.segments, req.official_ascii_only,
                                 req.ranks, req.glossary)
        except ValueError as e:
            raise HTTPException(status_code=422, detail=str(e))

    return router
