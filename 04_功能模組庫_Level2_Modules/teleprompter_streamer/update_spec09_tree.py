 #!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM GRID // SPEC-09 ABSOLUTE TREE INJECTION PROTOCOL
Directly reconstructs the tree diagram section with clean text block.
Strictly complies with RULE 3.4.24 (Pure ASCII) and RULE 3.4.37 (File-First).
"""

from pathlib import Path
import sys

# Target MD located right inside 01_specs_and_diagrams subfolder of current directory
CURRENT_DIR = Path(__file__).resolve().parent
TARGET_MD = CURRENT_DIR / "01_specs_and_diagrams" / "SPEC_09_Teleprompter_Visualizer.md"

# Build ```text code block safely without multiline quote collision
B = chr(96) * 3
TREE_CONTENT = f"""{B}text
teleprompter_streamer/
|-- 01_specs_and_diagrams/
|   |-- SPEC_09_Teleprompter_Visualizer.md          # [SPEC] Hollywood 1440P Teleprompter Whitepaper
|   `-- mmd/                                        # Raw Mermaid Source Files Directory
|       |-- 01_system_topology.mmd                  # [Diagram 1] System Topology (graph TD)
|       |-- 02_lifecycle_sequence.mmd               # [Diagram 2] Lifecycle Sequence (sequenceDiagram)
|       |-- 03_dynamic_damping_state.mmd            # [Diagram 3] Dynamic Damping State (stateDiagram-v2)
|       |-- 04_circuit_breaker_margin.mmd           # [Diagram 4] Circuit Breaker & Safety Margin (graph LR)
|       `-- 05_master_defense_matrix.md             # [Table 1] Master Defense & Resource Matrix
|
|-- 02_double_track_code/
|   |-- cli.py                                      # Level 1/3: Global CLI Tool Entry (pg-vis)
|   |-- runner.py                                   # Level 2 Track A: 4-Phase State Machine Shell
|   `-- visualizer_engine.py                        # Level 2 Track B: Neural Rendering & Projector Engine
|
|-- 03_core_components/
|   |-- core_typography/                            # Typography Armor: 80px Padding + 48pt~28pt Adaptive Scale
|   |   |-- auto_fit_scaler.py                      # Greedy Step Text-Scaling Probe (Anti-Black-Hole)
|   |   `-- text_word_wrapper.py                    # Elegant Word Wrapper (Double-line Wrap at x=75)
|   |
|   `-- audio_synthesis/                            # Psychoacoustic Seamless Audio Pipeline
|       |-- sapi_phoneme_normalizer.py              # SAPI XML Phoneme Normalizer (Anti-Splitting)
|       `-- crossfade_engine.py                     # 50ms Crossfade Splicer + -28dB Cyber Ambient Bed
|
`-- 04_tests_and_verification/
    |-- test_closure.py                             # Step 2: 3-Closure Unit Tests (Latency/VRAM/ZDR)
    |-- task_spec.yaml                              # Step 3: Black-Box Task Spec (Golden & Chaos Scenarios)
    `-- run_test_task.py                            # Step 3: Black-Box Test Runner (Outputs: ALL 4 PASS)
{B}"""

HEADER_TEXT = f"""# PHANToM GRID :: SPEC-09 模組技術規格白皮書
## PG-MOD-09-VIS :: Teleprompter Visualizer (好萊塢級 1440P 展示級提詞與即時 3D 時空視覺化流水線)

* **模組代號**：`PG-MOD-09-VIS` (teleprompter_streamer)
* **最高統帥**：🎖️ 霸丸總指揮官 Jack Hu (Solo Architect / HITL 唯一終審大腦)
* **二辦海關**：👩‍💼 正任指揮官兼秘書長 小米 (審查印戳 & 幾何排版)
* **外事雷達**：🔭 首席深空觀測官 小小米 (吉米天文台 & 全域哨戒)
* **依賴上游**：PG-MOD-01 (4D 時空錨定)、PG-MOD-04 (物理評價)、PG-MOD-08 (PPM 冗餘保險庫)
* **立憲法典**：📘《100%學習模組部件》✕ §3.4.38 白皮書四圖一表無損完整落盤天條 ✕ ASIL-D 零損失

### 📁 模組實體檔案結構樹狀圖

{TREE_CONTENT}

---
"""

def main():
    print("=" * 80)
    print("PHANToM GRID // SPEC-09 ABSOLUTE TREE INJECTION PROTOCOL")
    print("=" * 80)

    if not TARGET_MD.exists():
        print(f"[!] Target not found: {TARGET_MD}")
        sys.exit(1)

    raw = TARGET_MD.read_text(encoding="utf-8")

    marker = "## 🏛️ 圖一"
    if marker not in raw:
        print("[!] Anchor marker '## 🏛️ 圖一' not found in file!")
        sys.exit(1)

    _, tail = raw.split(marker, 1)
    new_full_content = HEADER_TEXT + "\n## 🏛️ 圖一" + tail

    TARGET_MD.write_text(new_full_content, encoding="utf-8")
    print(f"[+] SUCCESS: Reconstructed clean tree structure in: {TARGET_MD}")
    print("=" * 80)

if __name__ == "__main__":
    main()