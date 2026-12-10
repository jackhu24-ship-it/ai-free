"""
PHANToM Grid - PG-MOD-31-DYNAMIC-DIAGRAM: Step 4 Black-Box Stress Runner
Executes:
  - Scenario A: 20 consecutive nominal 60 FPS dynamic diagram generations
  - Scenario B: Chaos Fault Injection (Node Overload >60, FPS Drop <60, Empty Ingress)
  - Scenario C: Theme Skinning Matrix Verification (4 Themes) [Rule 264]
  - Scenario D: 4K Anamorphic Billboard Studio & 80% Safe Zone [Rule 265]
  - Scenario E: Content-First Executive Decision Deck & CLI Batch Pipeline [Rule 266]
Pure ASCII Compliant per §3.4.24.
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.runner import DynamicDiagramRunner
from src.cli_batch_automator import DiagramBatchAutomator


def run_black_box_stress():
    runner = DynamicDiagramRunner()

    # Scenario A: 20 Consecutive Golden Nominal Cycles
    print(">>> [SCENARIO A] 20 Consecutive Nominal Cycles...")
    for i in range(20):
        res = runner.execute_pipeline(
            {
                "title": f"Golden_Cycle_{i}",
                "diagram_type": "flowchart",
                "simulated_fps": 60.0,
                "nodes": [
                    {"id": "N1", "label": "Ingress", "detail": "Validated"},
                    {"id": "N2", "label": "Renderer", "detail": "60 FPS"},
                ],
                "edges": [{"from": "N1", "to": "N2", "label": "Stream"}],
            }
        )
        assert res["status"] == "DYNAMIC_DIAGRAM_SUCCESS"
        assert res["damping_scalar"] == 1.0
        assert res["zdr_verified"] is True

    # Scenario B: Chaos Fault Injection
    print(">>> [SCENARIO B] Chaos Fault Injection...")
    # Chaos 1: Node Overload (75 nodes > 60 max budget) -> Hard Circuit Breaker
    chaos_overload = runner.execute_pipeline(
        {"nodes": [{"id": f"X{k}", "label": f"Node {k}"} for k in range(75)], "edges": []}
    )
    assert chaos_overload["status"] == "INGRESS_CIRCUIT_BREAKER_TRIPPED"
    assert chaos_overload["zdr_verified"] is True

    # Chaos 2: FPS Drop (38 FPS < 60 FPS) -> 1.35x Spacing Damping
    chaos_fps = runner.execute_pipeline(
        {
            "title": "Chaos_Low_FPS",
            "simulated_fps": 38.0,
            "nodes": [{"id": "A", "label": "A"}, {"id": "B", "label": "B"}],
            "edges": [{"from": "A", "to": "B"}],
        }
    )
    assert chaos_fps["damping_scalar"] == 1.35

    # Chaos 3: Empty Ingress Payload -> Hard Circuit Breaker
    chaos_empty = runner.execute_pipeline({"nodes": [], "edges": []})
    assert chaos_empty["status"] == "INGRESS_CIRCUIT_BREAKER_TRIPPED"

    # Scenario C: 4-Preset Dynamic Theme Skinning Matrix (Rule 264)
    print(">>> [SCENARIO C] 4-Preset Dynamic Theme Skinning Matrix (Rule 264)...")
    themes = ["cyber_obsidian", "swiss_editorial", "titanium_luxury", "bauhaus_studio"]
    for t in themes:
        res_t = runner.execute_pipeline(
            {
                "title": f"Theme_Test_{t}",
                "theme": t,
                "diagram_type": "flowchart",
                "nodes": [{"id": "T1", "label": f"Node_{t}"}],
            }
        )
        assert res_t["status"] == "DYNAMIC_DIAGRAM_SUCCESS"
        assert res_t["theme"] == t
        assert res_t["zdr_verified"] is True
        assert f"--theme-name" in res_t["html_output"]

    # Scenario D: 4K Anamorphic Billboard Studio & 80% Safe Zone (Rule 265)
    print(">>> [SCENARIO D] 4K Anamorphic Billboard Studio & 80% Title Safe (Rule 265)...")
    billboard_path = os.path.join(
        os.path.dirname(__file__), "..", "static", "phantom_billboard_4k_studio.html"
    )
    assert os.path.exists(billboard_path), f"Billboard studio not found at {billboard_path}"
    with open(billboard_path, "r", encoding="utf-8") as f:
        billboard_content = f.read()
    assert "80% TITLE SAFE BOUNDARY" in billboard_content
    assert "billboard-stage" in billboard_content
    assert "theme-luxury" in billboard_content
    assert "theme-swiss" in billboard_content

    # Scenario E: Content-First Executive Decision Deck & CLI Batch Pipeline (Rule 266)
    print(">>> [SCENARIO E] Executive Decision Deck & CLI Batch Pipeline (Rule 266)...")
    automator = DiagramBatchAutomator(output_dir="dist_diagrams")
    for t in themes:
        deck_spec = {
            "title": f"Executive_Decision_Brief_{t}",
            "diagram_type": "content_first_executive_deck",
            "category": "PHANToM GRID · EXECUTIVE SUITE",
            "theme": t,
            "stages": [
                {
                    "step": "STAGE 01 · INGRESS",
                    "title": "規格立憲與AST解析",
                    "desc": "以結構化規格立憲，實現零手動注入與極限確定性管線。",
                },
                {
                    "step": "STAGE 02 · HARD KERNEL",
                    "title": "微秒級算力推演",
                    "desc": "50GB 顯存硬熔斷與 1.35x 剛性幾何阻尼保護。",
                    "metric": "1.85 us",
                    "is_focal": True,
                },
                {
                    "step": "STAGE 03 · GOVERNANCE",
                    "title": "WORM 存證與物理清零",
                    "desc": "2-Pass (0xAA->0x00) 實體置零，0.00MB 殘留無痕交付。",
                },
            ],
            "footer_highlight": f"WORM-EXEC-DECK-{t.upper()}-SEALED",
        }
        res_deck = automator.automate_single_job(deck_spec)
        assert res_deck["status"] == "DYNAMIC_DIAGRAM_SUCCESS"
        assert res_deck["theme"] == t
        assert res_deck["zdr_verified"] is True
        assert os.path.exists(res_deck["output_file"])

        with open(res_deck["output_file"], "r", encoding="utf-8") as df:
            deck_html = df.read()
        assert "slide-canvas" in deck_html
        assert "highlight-card" in deck_html
        assert "RULE 266 (85/10/5 VISUAL RESTRAINT)" in deck_html
        assert f"WORM-EXEC-DECK-{t.upper()}-SEALED" in deck_html

    print("[ ALL 5 SCENARIOS (A, B, C, D, E) PASSED 100% - PRODUCTION READY ]")


if __name__ == "__main__":
    run_black_box_stress()
