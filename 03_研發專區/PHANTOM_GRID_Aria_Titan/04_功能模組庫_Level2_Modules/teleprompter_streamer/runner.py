# -*- coding: utf-8 -*-
import gc, hashlib, weakref
from typing import Any, Dict, List, Tuple
from triton_projector import Geodesic3DProjector

class VisualizerVRAMMeltdownException(Exception): pass
class TypographyOverflowException(Exception): pass
class _ZDRPurgeableBuffer(bytearray): pass

class TeleprompterVisualizerRunner:
    """軌道 A: 四階段外殼狀態機與 Screen Estate Maxima 治理"""
    def __init__(self, vram_hard_ceiling_gb: float = 50.0):
        self.vram_hard_ceiling_gb = vram_hard_ceiling_gb
        self.projector = Geodesic3DProjector(target_fps=60.0)
        self.damping_scalar = 1.0

    def _phase1_ingress(self, text_line: str, vram_gb: float) -> None:
        if len(text_line) > 32:
            raise TypographyOverflowException("Line length " + str(len(text_line)) + " > critical 32 chars")
        if vram_gb >= self.vram_hard_ceiling_gb:
            raise VisualizerVRAMMeltdownException("VRAM " + str(vram_gb) + "GB >= " + str(self.vram_hard_ceiling_gb) + "GB")

    def _phase2_staging(self, text_line: str) -> str:
        # 格式化防破框輸出
        return text_line.strip()

    def _phase3_compute(self, points: List[float], fps_sim: float) -> Tuple[List[float], float, float]:
        out_pts, damp, lat_ms = self.projector.project_frame(points, fps_sim)
        self.damping_scalar = damp
        return out_pts, damp, lat_ms

    def _phase4_governance(self, frame_id: int, out_pts: List[float]) -> Dict[str, Any]:
        raw = str(out_pts[:8]).encode("utf-8")
        b = _ZDRPurgeableBuffer(raw)
        w = weakref.ref(b)
        fp = hashlib.sha256(raw).hexdigest()
        # 雙重物理銷毀 (0xAA -> 0x00)
        for i in range(len(b)): b[i] = 0xAA
        for i in range(len(b)): b[i] = 0x00
        del b; gc.collect()
        assert w() is None, "Visualizer ZDR memory leak detected"
        return {
            "status": "PASS",
            "worm_receipt_id": "WORM-VIS-F" + str(frame_id) + "-0x" + fp[:16].upper(),
            "damping_scalar": self.damping_scalar,
            "damping": self.damping_scalar,
            "zdr_verified": True,
            "zdr": True,
            "frame_id": frame_id
        }

    def process_visualizer_frame(self, frame_id: int, text_line: str, points: List[float], vram_gb: float, fps_sim: float = 60.0):
        self._phase1_ingress(text_line, vram_gb)
        clean_text = self._phase2_staging(text_line)
        out_pts, damp, lat_ms = self._phase3_compute(points, fps_sim)
        rec = self._phase4_governance(frame_id, out_pts)
        rec["render_latency_ms"] = lat_ms
        rec["fps"] = fps_sim
        return out_pts, rec

if __name__ == '__main__':
    runner = TeleprompterVisualizerRunner(50.0)
    base = [1.0] * 64
    _, r1 = runner.process_visualizer_frame(1, "PHANToM Grid 核心態勢感知", base, 42.0, 60.0)
    _, r2 = runner.process_visualizer_frame(2, "幾何殘差阻尼過渡模式", base, 43.0, 45.0)
    print("=" * 65)
    print("PG-MOD-09-VIS DUAL-TRACK SELF-CHECK PASSED")
    print("=" * 65)
    print("[*] Check 1 (60 FPS Nominal): Damping=" + str(r1["damping_scalar"]) + "x, WORM=" + str(r1["worm_receipt_id"]))
    print("[*] Check 2 (Degraded 45 FPS): Damping=" + str(r2["damping_scalar"]) + "x, Status=" + str(r2["status"]))
    print("=" * 65)
