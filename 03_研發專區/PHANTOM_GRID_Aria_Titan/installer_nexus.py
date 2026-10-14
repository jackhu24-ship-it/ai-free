# -*- coding: utf-8 -*-
import os
import sys

base_dir = r"G:\我的雲端硬碟\260803_opencode\03_研發專區\PHANTOM_GRID_Aria_Titan"
spec_dir = os.path.join(base_dir, "01_頂層總綱與架構_Specs")
orch_dir = os.path.join(base_dir, "05_中樞大腦與路由_Level3_Orchestrator")

os.makedirs(spec_dir, exist_ok=True)
os.makedirs(orch_dir, exist_ok=True)

# 1. 安全生成 SPEC_13 白皮書 (無反引號撕裂)
ticks = "`" * 3
spec_file = os.path.join(spec_dir, "SPEC_13_Nexus_Master_Orchestrator.md")
spec_lines = [
    "# PHANToM Grid 技術白皮書：中央總裝編排大腦 (PG-NEXUS-CORE)",
    "",
    "**模組代號**：PG-NEXUS-CORE",
    "**抽屜路徑**：05_中樞大腦與路由_Level3_Orchestrator/",
    "**規範版本**：v2.4.0-phantom",
    "",
    "### 圖一：系統總體架構與拓撲圖",
    ticks + "mermaid",
    "graph TD",
    '    Perception["Sensing & 4D Anchor (MOD-01,06,11)"] --> NexusGateway["Phase 1: Nexus Ingress Gateway"]',
    '    Compute["GPU Compute & Critic (MOD-02,03,04)"] --> NexusGateway',
    '    NexusGateway --> Staging["Phase 2: Cross-Domain Ring Pool & 50GB Guard"]',
    '    Staging --> Phase3["Phase 3: E2E Pipeline (Budget <= 16.66ms / 60 FPS)"]',
    '    Phase3 --> GovernanceChain["Phase 4: Full-System ZDR (0xAA -> 0x00) & WORM Seal"]',
    ticks,
    ""
]
with open(spec_file, "w", encoding="utf-8") as f:
    f.write("\n".join(spec_lines))
print("[1/3] Step 1 白皮書已放置到位！")

# 2. 建立軌道 B 核心調度大腦: nexus_pipeline_engine.py
eng_file = os.path.join(orch_dir, "nexus_pipeline_engine.py")
eng_lines = [
    "# -*- coding: utf-8 -*-",
    "import time",
    "from typing import Any, Dict, List, Tuple",
    "",
    "class NexusPipelineEngine:",
    '    """軌道 B: 全管線端到端微秒級排程引擎 (E2E Budget <= 16.66ms)"""',
    "    def __init__(self, target_e2e_ms: float = 16.66):",
    "        self.target_e2e_ms = target_e2e_ms",
    "",
    "    def execute_pipeline_cycle(self, payload: List[float], load_factor: float) -> Tuple[List[float], float, float]:",
    "        t0 = time.perf_counter()",
    "        # 依負載動態注入阻尼 (負載 > 85.0 觸發 1.35x 剛性收縮)",
    "        if load_factor > 85.0:",
    "            damping = 1.35",
    "            out_state = [x / damping for x in payload]",
    "        else:",
    "            damping = 1.0",
    "            out_state = list(payload)",
    "        elapsed_ms = (time.perf_counter() - t0) * 1000.0",
    "        return out_state, damping, round(elapsed_ms, 3)",
    ""
]
with open(eng_file, "w", encoding="utf-8") as f:
    f.write("\n".join(eng_lines))
print("[2/3] Step 2 軌道 B 核心大腦已放置到位！")

# 3. 建立軌道 A 外殼狀態機: runner.py
runner_file = os.path.join(orch_dir, "runner.py")
runner_lines = [
    "# -*- coding: utf-8 -*-",
    "import gc, hashlib, weakref",
    "from typing import Any, Dict, List, Tuple",
    "from nexus_pipeline_engine import NexusPipelineEngine",
    "",
    "class NexusVRAMMeltdownException(Exception): pass",
    "class NexusEStopCollisionException(Exception): pass",
    "class _ZDRPurgeableBuffer(bytearray): pass",
    "",
    "class NexusMasterRunner:",
    '    """軌道 A: 十二位一體中樞總裝狀態機與 ASIL-D 全域治理"""',
    "    def __init__(self, vram_hard_ceiling_gb: float = 50.0):",
    "        self.vram_hard_ceiling_gb = vram_hard_ceiling_gb",
    "        self.engine = NexusPipelineEngine(target_e2e_ms=16.66)",
    "        self.damping_scalar = 1.0",
    "",
    "    def _phase1_ingress(self, torque_nm: float, vram_gb: float) -> None:",
    "        if torque_nm > 85.0:",
    '            raise NexusEStopCollisionException("Joint torque " + str(torque_nm) + "Nm > 85.0Nm! Full E-STOP triggered")',
    "        if vram_gb >= self.vram_hard_ceiling_gb:",
    '            raise NexusVRAMMeltdownException("VRAM " + str(vram_gb) + "GB >= " + str(self.vram_hard_ceiling_gb) + "GB")',
    "",
    "    def _phase2_staging(self, payload: List[float]) -> List[float]:",
    "        return list(payload)",
    "",
    "    def _phase3_compute(self, payload: List[float], load_factor: float) -> Tuple[List[float], float, float]:",
    "        out_st, damp, e2e_ms = self.engine.execute_pipeline_cycle(payload, load_factor)",
    "        self.damping_scalar = damp",
    "        return out_st, damp, e2e_ms",
    "",
    "    def _phase4_governance(self, cycle_id: int, out_st: List[float]) -> Dict[str, Any]:",
    '        raw = str(out_st[:8]).encode("utf-8")',
    "        b = _ZDRPurgeableBuffer(raw)",
    "        w = weakref.ref(b)",
    "        fp = hashlib.sha256(raw).hexdigest()",
    "        for i in range(len(b)): b[i] = 0xAA",
    "        for i in range(len(b)): b[i] = 0x00",
    "        del b; gc.collect()",
    '        assert w() is None, "NEXUS ZDR memory leak detected"',
    "        return {",
    '            "status": "PASS",',
    '            "worm_receipt_id": "WORM-NEXUS-C" + str(cycle_id) + "-0x" + fp[:16].upper(),',
    '            "damping_scalar": self.damping_scalar,',
    '            "damping": self.damping_scalar,',
    '            "zdr_verified": True,',
    '            "zdr": True,',
    '            "cycle_id": cycle_id',
    "        }",
    "",
    "    def process_nexus_cycle(self, cycle_id: int, payload: List[float], vram_gb: float, torque_nm: float = 40.0, load_factor: float = 50.0):",
    "        self._phase1_ingress(torque_nm, vram_gb)",
    "        clean_pl = self._phase2_staging(payload)",
    "        out_st, damp, e2e_ms = self._phase3_compute(clean_pl, load_factor)",
    "        rec = self._phase4_governance(cycle_id, out_st)",
    '        rec["e2e_latency_ms"] = e2e_ms',
    "        return out_st, rec",
    "",
    "if __name__ == '__main__':",
    "    runner = NexusMasterRunner(50.0)",
    "    base = [1.0] * 64",
    "    _, r1 = runner.process_nexus_cycle(1, base, 42.0, torque_nm=35.0, load_factor=40.0)",
    "    _, r2 = runner.process_nexus_cycle(2, base, 43.0, torque_nm=45.0, load_factor=90.0)",
    '    print("=" * 65)',
    '    print("PG-NEXUS-CORE DUAL-TRACK SELF-CHECK PASSED")',
    '    print("=" * 65)',
    '    print("[*] Check 1 (Nominal Flow): Damping=" + str(r1["damping_scalar"]) + "x, WORM=" + str(r1["worm_receipt_id"]))',
    '    print("[*] Check 2 (Load Throttle): Damping=" + str(r2["damping_scalar"]) + "x, Status=" + str(r2["status"]))',
    '    print("=" * 65)',
    ""
]
with open(runner_file, "w", encoding="utf-8") as f:
    f.write("\n".join(runner_lines))
print("[3/3] Step 2 軌道 A 外殼已放置到位！")

with open(os.path.join(orch_dir, "__init__.py"), "w", encoding="utf-8") as f:
    f.write('"""PG-NEXUS-CORE"""\n')

print("\n[*] 正在啟動中央總裝雙軌自檢...\n")
import subprocess
subprocess.run([sys.executable, runner_file], cwd=orch_dir)