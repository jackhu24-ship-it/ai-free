"""
PHANToM Grid - MOD_73_PITCH_ENGINE: TeleprompterGuard
提詞時鐘守護與字速核校算子
"""
from typing import Tuple

class TeleprompterGuard:
    def __init__(self, target_seconds: float = 240.0, wpm_zh: int = 220, wpm_en: int = 130):
        self.target_seconds = target_seconds
        self.wpm_zh = wpm_zh
        self.wpm_en = wpm_en

    def estimate_seconds(self, text: str, is_english: bool = False) -> float:
        wpm = self.wpm_en if is_english else self.wpm_zh
        units = len(text.split()) if is_english else len(text.replace(" ", "").replace("\n", ""))
        return (units / wpm) * 60.0

    def check_budget(self, estimated_s: float) -> Tuple[bool, str]:
        if estimated_s > self.target_seconds:
            return False, f"OVERTIME: {estimated_s:.1f}s > {self.target_seconds}s (Apply 1.35x Damping)"
        return True, "PASS"
