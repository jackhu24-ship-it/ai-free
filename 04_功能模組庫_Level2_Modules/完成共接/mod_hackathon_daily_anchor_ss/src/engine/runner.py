"""PHANToM Grid :: PG-MOD-86 Four-Phase Closed-Loop Runner."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict

# Allow direct execution from anywhere
_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from src.kernels.daily_scene_translator import (
    ActionPrimitiveExtractor,
    ContestIngressParser,
    DailySceneTranslator,
    build_trio_battle_pack,
    wipe_buffer_3pass_zdr,
)


class HackathonDailyAnchorRunner:
    """Four-phase deterministic pipeline with 50GB VRAM fuse & 3-Pass ZDR buffer wipe."""

    VRAM_LIMIT_GB = 50.0

    def __init__(self, receipt_dir: Path | None = None) -> None:
        self.parser = ContestIngressParser()
        self.extractor = ActionPrimitiveExtractor()
        self.translator = DailySceneTranslator()
        self.receipt_dir = receipt_dir

    def run(self, raw_contest_text: str, top_k: int = 3, vram_gb: float = 12.0) -> Dict[str, Any]:
        if vram_gb >= self.VRAM_LIMIT_GB:
            raise MemoryError(
                f"VRAM_CIRCUIT_BREAKER_TRIPPED: {vram_gb:.2f} GB >= {self.VRAM_LIMIT_GB:.2f} GB"
            )
        # Mutable buffer to hold raw ingress text for genuine 3-Pass ZDR wipe
        raw_buf = bytearray(raw_contest_text.encode("utf-8"))
        try:
            profile = self.parser.parse(raw_contest_text)
            primitives = self.extractor.extract(profile, raw_contest_text)
            candidates = self.translator.match_scenes(primitives, top_k=top_k)
            battle_pack = build_trio_battle_pack(
                profile, primitives, candidates, raw_contest_text=raw_contest_text
            )
            # Pre-ZDR zero-PII winning-pattern distillation (abstract rule only, no raw text)
            distilled_rule = {
                "timestamp_utc": battle_pack["generated_at_utc"],
                "pattern_signature": "TRACK::" + "+".join(p["primitive_id"] for p in primitives),
                "selected_flagship": battle_pack["selected_flagship"],
                "input_theory_trap_detected": battle_pack["input_theory_trap_detected"],
                "hitl_status": battle_pack["hitl_status"],
                "pii_stripped": True,
            }
            if self.receipt_dir is not None:
                self.receipt_dir.mkdir(parents=True, exist_ok=True)
                with open(self.receipt_dir / "distilled_skills_ss.jsonl", "a", encoding="utf-8") as f:
                    f.write(json.dumps(distilled_rule, sort_keys=True) + "\n")
            battle_pack["pre_zdr_distilled"] = distilled_rule
        finally:
            zdr_report = wipe_buffer_3pass_zdr(raw_buf)

        battle_pack["vram_guard_gb"] = round(vram_gb, 2)
        battle_pack["zdr_audit"] = zdr_report
        if self.receipt_dir is not None:
            self.receipt_dir.mkdir(parents=True, exist_ok=True)
            receipt_file = self.receipt_dir / f"{battle_pack['worm_receipt']}.json"
            receipt_file.write_text(
                json.dumps(
                    {
                        "worm_receipt": battle_pack["worm_receipt"],
                        "generated_at_utc": battle_pack["generated_at_utc"],
                        "selected_flagship": battle_pack["selected_flagship"],
                        "vram_guard_gb": battle_pack["vram_guard_gb"],
                        "zdr_audit": zdr_report,
                    },
                    indent=2,
                ),
                encoding="utf-8",
            )
        return battle_pack


def main() -> int:
    if len(sys.argv) > 1:
        text = Path(sys.argv[1]).read_text(encoding="utf-8")
    else:
        text = sys.stdin.read()
    runner = HackathonDailyAnchorRunner()
    result = runner.run(text)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
