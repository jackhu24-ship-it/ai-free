import json
from pathlib import Path
from src.kernels.typography_safe_gate import TypographySafeGateKernel

class VideoStudioRunner:
    def __init__(self):
        self.gate = TypographySafeGateKernel()

    def execute_pipeline(self, scene_spec: dict, receipt_dir: Path | None = None) -> dict:
        buf = bytearray(4096)
        audit = self.gate.audit_scene(
            h1_pt=scene_spec.get('h1_pt', 48.0),
            body_pt=scene_spec.get('body_pt', 20.0),
            node_count=scene_spec.get('node_count', 3),
            box_x=scene_spec.get('box_x', 200),
            box_y=scene_spec.get('box_y', 120),
        )
        gov = self.gate.zdr_wipe_and_sign(buf, scene_spec.get('scene_id', 'ACT_01'))
        result = {**audit, **gov}
        if receipt_dir:
            receipt_dir.mkdir(parents=True, exist_ok=True)
            out_file = receipt_dir / f"{result['worm_receipt']}.json"
            out_file.write_text(json.dumps(result, indent=2), encoding='utf-8')
        return result
