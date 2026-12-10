import json
from dataclasses import dataclass, asdict
from typing import List

VALID_TEMPLATES = {
    "TEMPLATE-01-TERMINAL-LOGS",
    "TEMPLATE-02-DYNAMIC-HUD",
    "TEMPLATE-03-CHAOS-ARENA",
    "TEMPLATE-04-STORY-CANVAS"
}

@dataclass
class SceneSpec:
    scene_id: str
    start_ms: int
    end_ms: int
    template_id: str
    skin_id: str
    step_tag: str
    h1_title: str
    active_card_title: str
    active_card_lines: List[str]
    bottom_caption: str
    telemetry_status: str

class StoryboardGenerator:
    def __init__(self, max_chars_per_line: int = 28):
        self.max_chars_per_line = max_chars_per_line

    def validate_scene(self, scene: SceneSpec) -> bool:
        if scene.template_id not in VALID_TEMPLATES:
            raise ValueError(f"STD-VIDEO-v4 Violation: Unregistered template '{scene.template_id}'")
        for line in scene.active_card_lines:
            if len(line) > self.max_chars_per_line:
                raise ValueError(f"PITFALL-38 Violation: Line exceeds {self.max_chars_per_line} chars: '{line}'")
        if scene.template_id == "TEMPLATE-01-TERMINAL-LOGS" and "\n" in scene.bottom_caption:
            raise ValueError("TEMPLATE-01 Violation: Bottom 42pt transcript must be strictly single-line")
        return True

    def build_default_90s_demo(self, primary_skin: str = "SKIN_SPATIAL_EMERALD") -> List[SceneSpec]:
        scenes = [
            SceneSpec(
                scene_id="S01",
                start_ms=0,
                end_ms=15000,
                template_id="TEMPLATE-02-DYNAMIC-HUD",
                skin_id=primary_skin,
                step_tag="[IMPACT] -> STEP 1/3",
                h1_title="LOOKBACK DETERMINISTIC ENGINE",
                active_card_title="SYSTEMIC BUG REMEDIATION",
                active_card_lines=[
                    "1 Appeal Won -> 413 Found",
                    "$25,861 Owed Automatically",
                    "0 Adverse Actions Executed"
                ],
                bottom_caption="One winning appeal automatically fixes the bug and pays all 413 harmed households.",
                telemetry_status="60Hz ACTIVE | VRAM 18.2 GB"
            ),
            SceneSpec(
                scene_id="S02",
                start_ms=15000,
                end_ms=35000,
                template_id="TEMPLATE-01-TERMINAL-LOGS",
                skin_id="SKIN_ALGO_CYAN",
                step_tag="[MCP-TRIAGE] -> STEP 2/3",
                h1_title="GITLAB DUO CLI & STATUTE MATCH",
                active_card_title="WORK ITEM #2 TRIGGER",
                active_card_lines=[
                    "Matches 7 CFR 273.9(d)(3)",
                    "Pinpoints $23 vs $42 Bug",
                    "Opens MR !1 in 210 Seconds"
                ],
                bottom_caption="MCP queries the rule engine in read-only mode and isolates the exact statutory mismatch.",
                telemetry_status="TRIAGE: 210s | MR !1 READY"
            ),
            SceneSpec(
                scene_id="S03",
                start_ms=35000,
                end_ms=60000,
                template_id="TEMPLATE-02-DYNAMIC-HUD",
                skin_id=primary_skin,
                step_tag="[ISOLATION] -> STEP 2/3",
                h1_title="ZERO-AI POST-MERGE PIPELINE",
                active_card_title="DUAL-TRACK GUARDRAIL",
                active_card_lines=[
                    "AI Writes Fix + Unit Tests",
                    "Human Reviews & Merges PR",
                    "CI Runs Deterministic Replay"
                ],
                bottom_caption="Once merged by a human, AI exits completely and deterministic CI computes exact payouts.",
                telemetry_status="HALLUCINATION RISK: 0.00%"
            ),
            SceneSpec(
                scene_id="S04",
                start_ms=60000,
                end_ms=80000,
                template_id="TEMPLATE-01-TERMINAL-LOGS",
                skin_id="SKIN_ALGO_CYAN",
                step_tag="[REPLAY] -> STEP 3/3",
                h1_title="HISTORICAL CLAIM RECALCULATION",
                active_card_title="ONE-WAY SAFETY LOCK",
                active_card_lines=[
                    "Replays 10,656 Past Claims",
                    "Generates $25,861 Batch",
                    "9 Overpayments Held Safely"
                ],
                bottom_caption="All 9 overpaid cases are frozen for human review with zero automated adverse actions.",
                telemetry_status="REPLAY: 10,656 | ADVERSE: 0"
            ),
            SceneSpec(
                scene_id="S05",
                start_ms=80000,
                end_ms=90000,
                template_id="TEMPLATE-02-DYNAMIC-HUD",
                skin_id=primary_skin,
                step_tag="[CLOSURE] -> STEP 3/3",
                h1_title="PHANTOM GRID GOVERNANCE",
                active_card_title="ASIL-D & ZDR VERIFIED",
                active_card_lines=[
                    "55/45 HUD Geometry Locked",
                    "Top-Pass Border Sealed",
                    "2-Pass ZDR 0.000000 MB"
                ],
                bottom_caption="All visual, acoustic, and ZDR memory wipe gates verified for 1440P master export.",
                telemetry_status="[VERIFIED] ZDR: 0.000000 MB"
            )
        ]
        for s in scenes:
            self.validate_scene(s)
        return scenes

    def export_json(self, output_path: str) -> None:
        scenes = [asdict(s) for s in self.build_default_90s_demo()]
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(scenes, f, indent=2)
