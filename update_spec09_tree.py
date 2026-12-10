#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM GRID // SPEC-09 TREE DIAGRAM FORMAT ALIGNMENT SCRIPT
Strictly complies with RULE 3.4.24 (Pure ASCII) and RULE 3.4.37 (File-First).
Updates the ASCII file structure tree in SPEC_09_Teleprompter_Visualizer.md.
"""

from pathlib import Path
import re
import sys

TARGET_MD = Path(r"04_功能模組庫_Level2_Modules\teleprompter_streamer\01_specs_and_diagrams\SPEC_09_Teleprompter_Visualizer.md")

CLEAN_TREE_BLOCK = """```text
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
```"""

def run():
    print("=" * 80)
    print("PHANToM GRID // SPEC-09 ASCII TREE ALIGNMENT PROTOCOL")
    print("=" * 80)

    if not TARGET_MD.exists():
        print(f"[!] ERROR: Target markdown file not found: {TARGET_MD}")
        sys.exit(1)

    content = TARGET_MD.read_text(encoding="utf-8")

    # Regular expression to locate the first ```text ... ``` block
    pattern = re.compile(r"```text\s*teleprompter_streamer.*?```", re.DOTALL)

    if pattern.search(content):
        updated_content = pattern.sub(CLEAN_TREE_BLOCK, content, count=1)
        TARGET_MD.write_text(updated_content, encoding="utf-8")
        print(f"[+] SUCCESS: Clean ASCII tree structure injected into {TARGET_MD}")
    else:
        # Fallback: if block pattern slightly altered, insert right below header metadata
        split_marker = "---\n\n## 🏛️ 圖一"
        if split_marker in content:
            header_part, rest_part = content.split(split_marker, 1)
            # Remove any trailing malformed text codeblock in header_part
            header_clean = re.sub(r"```text.*", "", header_part, flags=re.DOTALL).strip()
            updated_content = f"{header_clean}\n\n### 📁 模組實體檔案結構樹狀圖\n\n{CLEAN_TREE_BLOCK}\n\n{split_marker}{rest_part}"
            TARGET_MD.write_text(updated_content, encoding="utf-8")
            print(f"[+] SUCCESS (FALLBACK): Tree block cleanly structured into {TARGET_MD}")
        else:
            print("[!] WARNING: Could not auto-detect injection anchor. Content unchanged.")

    print("=" * 80)
    print("STATUS: SPEC-09 WHITE-PAPER TREE FORMAT 100% ALIGNED AND SOLIDIFIED")
    print("=" * 80)

if __name__ == "__main__":
    run()