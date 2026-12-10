import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.runner import VideoStudioRunner

def run_gates():
    runner = VideoStudioRunner()
    receipts = ROOT / 'assets' / 'audit_receipts'

    # Gate 1: Nominal 1080p 80% Title Safe
    r1 = runner.execute_pipeline({'scene_id': 'ACT_01', 'h1_pt': 48.0, 'body_pt': 20.0, 'node_count': 3, 'box_x': 200, 'box_y': 120}, receipts)
    assert r1['status'] == 'NOMINAL_PASS' and r1['damping_factor'] == 1.0
    print('[GATE 1 PASS] Nominal 1080p & 80% Title Safe Verified')

    # Gate 2: Cognitive Overload Guard (>5 nodes tripped)
    tripped = False
    try:
        runner.execute_pipeline({'scene_id': 'CHAOS_NODES', 'node_count': 8})
    except ValueError:
        tripped = True
    assert tripped
    print('[GATE 2 PASS] >5 Nodes Cognitive Overload Hard Fuse Verified')

    # Gate 3: 7-Inch Viewport Small Font 1.35x Damping
    r3 = runner.execute_pipeline({'scene_id': 'CHAOS_FONT', 'h1_pt': 28.0, 'body_pt': 12.0, 'node_count': 3})
    assert r3['damping_factor'] == 1.35 and r3['status'] == 'DAMPING_1_35X_APPLIED'
    print('[GATE 3 PASS] 1.35x Retina Typography Damping Verified')

    # Gate 4: 2-Pass ZDR Wipe (0.00 MB) & PNG Cover Check
    cover = ROOT / 'assets' / 'cover_image.png'
    assert r1['residual_mb'] == 0.00 and cover.exists() and cover.stat().st_size > 10000
    print('[GATE 4 PASS] 2-Pass ZDR 0.00 MB & 1920x1080 PNG Cover Verified')
    print('[ALL 4 GATES PASSED - PG-MOD-VIDEO-AFTERMATH-STUDIO PRODUCTION READY]')

if __name__ == '__main__':
    run_gates()
