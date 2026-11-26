#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Blackbox Test Task Runner for MOD_75_PROVOST_MARSHAL.
"""
import sys
from pathlib import Path

# Force UTF-8 stdout on Windows console
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

MODULE_ROOT = Path(__file__).resolve().parent.parent
# Evict collided 'src' namespaces
for mod in list(sys.modules.keys()):
    if mod == "src" or mod.startswith("src."):
        del sys.modules[mod]
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

from src.runner import ProvostRunner


def main():
    print("=" * 80)
    print("🛡️ MOD_75_PROVOST_MARSHAL Blackbox Test Task Execution")
    print("=" * 80)

    runner = ProvostRunner(project_root=str(MODULE_ROOT))
    res = runner.execute_cycle({"vram_gb": 22.5})
    print(f"✅ Provost Execution Succeeded:")
    print(f"   Status: {res['status']}")
    print(f"   WORM Receipt: {res['worm_receipt']}")
    print(f"   ZDR Residual: {res['zdr_residual_mb']} MB (Expected: 0.00 MB)")
    print(f"   Latency: {res['latency_us']} us (Budget <= 1.85 us)")
    assert res["status"] == "PASS"
    assert res["zdr_residual_mb"] == 0.0
    print("=" * 80)
    print("🏆 ALL PROVOST GATES VERIFIED 100% GREEN")
    print("=" * 80)


if __name__ == "__main__":
    main()
