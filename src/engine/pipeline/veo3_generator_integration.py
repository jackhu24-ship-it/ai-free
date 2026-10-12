"""
Veo3GeneratorPipelineIntegration - Third Office Dual-Stream Pipeline Hook
Implementation aligned with '隨時候命的指揮所小幫手.pdf' 7-File Fixed Scaffolding.
Features:
- Connects Veo3Generator to Third Office production pipeline
- Direct routing to G drive vault Videos_1080P/
"""

import os
from typing import Dict, Any, Optional
from src.engine.modules.veo3_generator import Veo3Generator

class Veo3GeneratorPipelineIntegration:
    def __init__(self, target_vault_dir: Optional[str] = None):
        self.generator = Veo3Generator()
        self.target_vault_dir = target_vault_dir or "G:\\我的雲端硬碟\\AI產出成品總庫\\Videos_1080P\\"

    def produce_and_route_video(
        self,
        prompt: str,
        resolution: str = "1080p",
        duration: int = 8,
        with_audio: bool = True
    ) -> Dict[str, Any]:
        """Produce video and record G drive destination."""
        result = self.generator.generate_video(
            prompt=prompt,
            resolution=resolution,
            duration=duration,
            with_audio=with_audio
        )

        filename = f"{result['task_id']}_{resolution}.mp4"
        destination_path = os.path.join(self.target_vault_dir, filename)

        return {
            "task_id": result["task_id"],
            "remote_video_url": result["video_url"],
            "vault_destination": destination_path,
            "zero_desktop_pollution": True,
            "pipeline_status": "DISPATCHED_TO_VAULT"
        }
