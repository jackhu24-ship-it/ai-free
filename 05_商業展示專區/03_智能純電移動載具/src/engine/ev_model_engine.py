# -*- coding: utf-8 -*-

class CyberEVModelEngine:
    def __init__(self):
        self.vram_limit_gb = 50.0
        self.current_vram_gb = 2.45
        self.active_dolly_stage = 1
        
    def set_dolly_stage(self, stage: int):
        if 1 <= stage <= 4:
            self.active_dolly_stage = stage
            return True
        return False
        
    def check_vram_guard(self, injection_gb: float) -> bool:
        self.current_vram_gb = injection_gb
        if self.current_vram_gb >= self.vram_limit_gb:
            return False
        return True
