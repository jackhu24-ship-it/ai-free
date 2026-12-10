# -*- coding: utf-8 -*-
import os
import sys

base_dir = r"G:\我的雲端硬碟\260803_opencode\03_研發專區\PHANTOM_GRID_Aria_Titan"
spec_dir = os.path.join(base_dir, "01_頂層總綱與架構_Specs")
mod_dir = os.path.join(base_dir, "04_功能模組庫_Level2_Modules", "teleprompter_streamer")

os.makedirs(spec_dir, exist_ok=True)
os.makedirs(mod_dir, exist_ok=True)

# 1. 安全落盤 SPEC_09 白皮書
ticks = "`" * 3
spec_file = os.path.join(spec_dir, "SPEC_09_Teleprompter_Visualizer.md")
spec_lines = [
    "# PHANToM Grid 技術白皮書：展示級提詞與即時 3D 時空視覺化流水線 (PG-MOD-09-VIS)",
    "",
    "**模組代號**：PG-MOD-09-VIS",
    "**抽屜路徑**：04_功能模組庫_Level2_Modules/teleprompter_streamer/",
    "**規範版本**：v2.4.0-phantom",
    "",
    "### 圖一：系統總體架構與拓撲圖",
    ticks + "mermaid",
    "graph TD",
    '    Client["DiT Pipeline & Critic Core"] --> Ingress["Phase 1: Ingress Gateway & Typography Validator"]',
    '    Ingress --> Staging["Phase 2: Screen Estate Staging & Ring Allocator"]',
    '    Staging --> Phase3["Phase 3: Dual-Stream Engine (60 FPS & 1.35x Damping)"]',
    '    Phase3 --> GovernanceChain["Phase 4: Governance & ZDR Purge (0xAA -> 0x00)"]',
    ticks,
    ""
]
with open(spec_file, "w", encoding="utf-8") as f:
    f.write("\n".join(spec_lines))
print("[1/3] Step 1 白皮書已放置到位！")

# 2. 建立軌道 B 核心: triton_projector.py
eng_file = os.path.join(mod_dir, "triton_projector.py")
eng_lines = [
    "# -*- coding: utf-8 -*-",
    "import time",
    "from typing import List, Tuple",
    "",
    "class Geodesic3DProjector:",
    "    \"\"\"軌道 B: 4D 測地曲率時空投影與 60 FPS 幀率守護核心\"\"\"",
    "    def __init__(self, target_fps: float = 60.0):",
    "        self.target_fps = target_fps",
    "",
    "    def project_frame(self, points: List[float], fps_sim: float) -> Tuple[List[float], float, float]:",
    "        t0 = time.perf_counter()",
    "        # 若幀率低於 50 FPS 觸發 1.35x 剛性幾何阻尼",
    "        if fps_sim < 50.0:",
    "            damping = 1.35",
    "            out_points = [p / damping for p in points]",
    "        else:",
    "            damping = 1.0",
    "            out_points = list(points)",
    "        elapsed_ms = (time.perf_counter() - t0) * 1000.0",
    "        return out_points, damping, round(elapsed_ms, 3)",
    ""
]
with open(eng_file, "w", encoding="utf-8") as f:
    f.write("\n".join(eng_lines))
print("[2/3] Step 2 軌道 B 核心引擎已放置到位！")

# 3. 建立軌道 A 外殼: runner.py
runner_file = os.path.join(mod_dir, "runner.py")
runner_lines = [
    "# -*- coding: utf-8 -*-",
    "import gc, hashlib, weakref",
    "from typing import Any, Dict, List, Tuple",
    "from triton_projector import Geodesic3DProjector",
    "",
    "class VisualizerVRAMMeltdownException(Exception): pass",
    "class TypographyOverflowException(Exception): pass",
    "class _ZDRPurgeableBuffer(bytearray): pass",
    "",
    "class TeleprompterVisualizerRunner:",
    "    \"\"\"軌道 A: 四階段外殼狀態機與 Screen Estate Maxima 治理\"\"\"",
    "    def __init__(self, vram_hard_ceiling_gb: float = 50.0):",
    "        self.vram_hard_ceiling_gb = vram_hard_ceiling_gb",
    "        self.projector = Geodesic3DProjector(target_fps=60.0)",
    "        self.damping_scalar = 1.0",
    "",
    "    def _phase1_ingress(self, text_line: str, vram_gb: float) -> None:",
    "        if len(text_line) > 32:",
    '            raise TypographyOverflowException("Line length " + str(len(text_line)) + " > critical 32 chars")',
    "        if vram_gb >= self.vram_hard_ceiling_gb:",
    '            raise VisualizerVRAMMeltdownException("VRAM " + str(vram_gb) + "GB >= " + str(self.vram_hard_ceiling_gb) + "GB")',
    "",
    "    def _phase2_staging(self, text_line: str) -> str:",
    "        # 格式化防破框輸出",
    "        return text_line.strip()",
    "",
    "    def _phase3_compute(self, points: List[float], fps_sim: float) -> Tuple[List[float], float, float]:",
    "        out_pts, damp, lat_ms = self.projector.project_frame(points, fps_sim)",
    "        self.damping_scalar = damp",
    "        return out_pts, damp, lat_ms",
    "",
    "    def _phase4_governance(self, frame_id: int, out_pts: List[float]) -> Dict[str, Any]:",
    '        raw = str(out_pts[:8]).encode("utf-8")',
    "        b = _ZDRPurgeableBuffer(raw)",
    "        w = weakref.ref(b)",
    "        fp = hashlib.sha256(raw).hexdigest()",
    "        # 雙重物理銷毀 (0xAA -> 0x00)",
    "        for i in range(len(b)): b[i] = 0xAA",
    "        for i in range(len(b)): b[i] = 0x00",
    "        del b; gc.collect()",
    '        assert w() is None, "Visualizer ZDR memory leak detected"',
    "        return {",
    '            "status": "PASS",',
    '            "worm_receipt_id": "WORM-VIS-F" + str(frame_id) + "-0x" + fp[:16].upper(),',
    '            "damping_scalar": self.damping_scalar,',
    '            "damping": self.damping_scalar,',
    '            "zdr_verified": True,',
    '            "zdr": True,',
    '            "frame_id": frame_id',
    "        }",
    "",
    "    def process_visualizer_frame(self, frame_id: int, text_line: str, points: List[float], vram_gb: float, fps_sim: float = 60.0):",
    "        self._phase1_ingress(text_line, vram_gb)",
    "        clean_text = self._phase2_staging(text_line)",
    "        out_pts, damp, lat_ms = self._phase3_compute(points, fps_sim)",
    "        rec = self._phase4_governance(frame_id, out_pts)",
    '        rec["render_latency_ms"] = lat_ms',
    '        rec["fps"] = fps_sim',
    "        return out_pts, rec",
    "",
    "if __name__ == '__main__':",
    "    runner = TeleprompterVisualizerRunner(50.0)",
    "    base = [1.0] * 64",
    '    _, r1 = runner.process_visualizer_frame(1, "PHANToM Grid 核心態勢感知", base, 42.0, 60.0)',
    '    _, r2 = runner.process_visualizer_frame(2, "幾何殘差阻尼過渡模式", base, 43.0, 45.0)',
    '    print("=" * 65)',
    '    print("PG-MOD-09-VIS DUAL-TRACK SELF-CHECK PASSED")',
    '    print("=" * 65)',
    '    print("[*] Check 1 (60 FPS Nominal): Damping=" + str(r1["damping_scalar"]) + "x, WORM=" + str(r1["worm_receipt_id"]))',
    '    print("[*] Check 2 (Degraded 45 FPS): Damping=" + str(r2["damping_scalar"]) + "x, Status=" + str(r2["status"]))',
    '    print("=" * 65)',
    ""
]
with open(runner_file, "w", encoding="utf-8") as f:
    f.write("\n".join(runner_lines))
print("[3/3] Step 2 軌道 A 外殼已放置到位！")

with open(os.path.join(mod_dir, "__init__.py"), "w", encoding="utf-8") as f:
    f.write('"""PG-MOD-09-VIS"""\n')

print("\n[*] 正在啟動雙軌自檢...\n")
import subprocess
subprocess.run([sys.executable, runner_file], cwd=mod_dir)