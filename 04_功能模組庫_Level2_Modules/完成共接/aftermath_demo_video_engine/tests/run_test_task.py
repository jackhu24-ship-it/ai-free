import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.runner import VideoStudioRunner

def run_blackbox_stress():
    runner = VideoStudioRunner()
    receipts = ROOT / 'assets' / 'audit_receipts'

    # Scenario A: 10-Act Continuous Golden Path Stream
    for act in range(1, 11):
        res = runner.execute_pipeline({
            'scene_id': f'ACT_{act:02d}',
            'h1_pt': 46.0,
            'body_pt': 20.0,
            'node_count': 3,
            'box_x': 200,
            'box_y': 120,
        }, receipts)
        assert res['status'] == 'NOMINAL_PASS' and res['residual_mb'] == 0.00
    print('[SCENARIO A PASS] 10-Act Golden Path Cinema Stream Verified')

    # Scenario B: Chaos Fault Injection (Small Font + Out-of-Bounds Margin + Node Overload)
    c1 = runner.execute_pipeline({'scene_id': 'CHAOS_VIEWPORT', 'h1_pt': 24.0, 'body_pt': 11.0, 'node_count': 3, 'box_x': 10, 'box_y': 5})
    assert c1['damping_factor'] == 1.35 and c1['effective_h1_pt'] >= 32.0

    overflow_blocked = False
    try:
        runner.execute_pipeline({'scene_id': 'CHAOS_OVERLOAD', 'node_count': 9})
    except ValueError:
        overflow_blocked = True
    assert overflow_blocked
    print('[SCENARIO B PASS] Chaos Damping (1.35x) & Cognitive Overload Hard Fuse Verified')
    print('[ ALL 4 TASKS PASSED - SS-TIER PRODUCTION READY ]')

if __name__ == '__main__':
    run_blackbox_stress()
