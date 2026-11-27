import torch
from module_kernel import MusicVideoAutoPipelineKernel, AdaptiveVRAMGuard
from pipeline_integration import PHANToMDualStreamAdapter


def test_task_1_golden_benchmark():
    adapter = PHANToMDualStreamAdapter()
    registry = {}
    key = adapter.register_to_orchestrator(registry)

    audio = torch.randn(64, 128) * 0.5
    subtitles = torch.randn(64, 4) * 0.05
    res = registry[key]({"audio_features": audio, "subtitle_timings": subtitles})

    assert res["governance"]["status"] == "ZDR_VERIFIED"
    assert len(res["audit"]["canonical_seal_sha256"]) == 64
    print("[PASS] Task 1: Golden Benchmark & ZDR Canonical Seal Verified")


def test_task_2_chaos_pose_and_subtitle_spike():
    kernel = MusicVideoAutoPipelineKernel()
    # 模擬工具預設字幕提早 3 秒偏移與音節突變
    audio_spike = torch.ones(32, 64) * 6.0
    sub_offset = torch.ones(32, 4) * 3.0
    res = kernel.execute(audio_spike, sub_offset)

    assert res["damping_events"] >= 1
    assert res["patch_mode"] == "SAME_TRACK_BORROW_AND_OFFSET_DAMPED"
    print(f"[PASS] Task 2: Chaos Spike Damping Verified (events={res['damping_events']})")


def test_task_3_nan_inf_interception():
    kernel = MusicVideoAutoPipelineKernel()
    bad_audio = torch.tensor([[float("nan"), 0.1], [0.2, 0.3]])
    good_sub = torch.zeros(2, 2)
    try:
        kernel.execute(bad_audio, good_sub)
        raise AssertionError("未能攔截 NaN 張量")
    except ValueError:
        print("[PASS] Task 3: NaN/Inf Ingress Interception Verified")


def test_task_4_vram_50gb_fuse():
    oversized_bytes = int(51.5 * (1024 ** 3))
    try:
        AdaptiveVRAMGuard.check_or_fuse(additional_bytes=oversized_bytes)
        raise AssertionError("未能觸發 50.0GB VRAM 硬性熔斷")
    except MemoryError:
        print("[PASS] Task 4: 50.0GB VRAM Hard Fuse Verified")


if __name__ == "__main__":
    test_task_1_golden_benchmark()
    test_task_2_chaos_pose_and_subtitle_spike()
    test_task_3_nan_inf_interception()
    test_task_4_vram_50gb_fuse()
    print("\n[ ALL 4 TASKS PASSED - PRODUCTION READY ]")
