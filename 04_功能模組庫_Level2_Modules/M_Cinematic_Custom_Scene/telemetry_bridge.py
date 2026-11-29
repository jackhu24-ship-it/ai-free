import datetime
import json
import os
from pathlib import Path
from typing import Dict, Any, Optional

class TelemetryAndObsidianBridge:
    def __init__(self, module_id: str, hud_json_path: Path, obsidian_dir: Optional[Path] = None):
        self.module_id = module_id
        self.hud_json_path = Path(hud_json_path)
        self.obsidian_dir = Path(obsidian_dir) if obsidian_dir else None

    @staticmethod
    def _atomic_write(target: Path, text: str) -> None:
        target.parent.mkdir(parents=True, exist_ok=True)
        tmp = target.with_suffix(target.suffix + ".tmp")
        with tmp.open("w", encoding="utf-8") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, target)

    def emit(self, res: Dict[str, Any], vram_gb: float = 0.0) -> Dict[str, Any]:
        now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        zdr = res.get("zdr_governance", {})
        payload = {
            "schema": "phantom_7inch_hud_v1",
            "layout_profile": "compact_7inch",
            "timestamp_utc": now,
            "module_id": self.module_id,
            "backend": res.get("compute_backend", "unknown"),
            "vram_used_gb": round(float(vram_gb), 3),
            "damping_triggered": bool(res.get("damping_triggered", False)),
            "zdr_sha256": zdr.get("sha256", ""),
        }
        self._atomic_write(self.hud_json_path, json.dumps(payload, indent=2, ensure_ascii=False))
        if self.obsidian_dir is not None and self.obsidian_dir.parent.exists():
            md = f"# AUTO_{self.module_id}\n- Updated: `{now}`\n- Backend: `{payload['backend']}`\n- SHA-256: `{payload['zdr_sha256']}`\n"
            self._atomic_write(self.obsidian_dir / f"AUTO_{self.module_id}.md", md)
        return payload
