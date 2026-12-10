from pathlib import Path
from typing import List
import numpy as np

class ZeroDepUSDAExporter:
    def __init__(self, module_id: str, fps: int = 30, metallic: float = 0.85, roughness: float = 0.25, sss: float = 0.70):
        self.module_id = module_id
        self.fps = fps
        self.metallic = metallic
        self.roughness = roughness
        self.sss = sss
        self._pose_frames: List[np.ndarray] = []
        self._pt_frames: List[np.ndarray] = []

    def append_frame(self, pose_out: np.ndarray, pt_out: np.ndarray) -> None:
        self._pose_frames.append(np.asarray(pose_out[0], dtype=np.float32).copy())
        self._pt_frames.append(np.asarray(pt_out, dtype=np.float32).copy())

    def export_usda(self, output_path: Path) -> Path:
        end_f = max(0, len(self._pt_frames) - 1)
        pt_lines = [
            f"            {i}: [" + ", ".join(f"({p[0]:.4f}, {p[1]:.4f}, {p[2]:.4f})" for p in pts) + "],"
            for i, pts in enumerate(self._pt_frames)
        ]
        rig_lines = [
            f"            {i}: ({j[0][0]:.4f}, {j[0][1]:.4f}, {j[0][2]:.4f}),"
            for i, j in enumerate(self._pose_frames)
        ]
        usda = f"""#usda 1.0
(
    defaultPrim = "{self.module_id}_Scene"
    endTimeCode = {end_f}
    framesPerSecond = {self.fps}
    startTimeCode = 0
    upAxis = "Y"
)
def Xform "{self.module_id}_Scene"
{{
    def Points "DynamicParticles"
    {{
        point3f[] points.timeSamples = {{
{chr(10).join(pt_lines)}
        }}
    }}
    def Xform "PrimaryRig"
    {{
        double3 xformOp:translate.timeSamples = {{
{chr(10).join(rig_lines)}
        }}
        uniform token[] xformOpOrder = ["xformOp:translate"]
    }}
}}
"""
        out = Path(output_path)
        out.write_text(usda, encoding="utf-8")
        return out
