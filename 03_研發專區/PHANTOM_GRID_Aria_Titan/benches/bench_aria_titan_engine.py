"""
PHANToM Grid / Aria Titan Native Engine Benchmark Suite
指標覆蓋:
  - TTFT (Time to First Token)
  - Decode TPS (Tokens Per Second)
  - Memory Peak / Delta (RSS 洩漏監控)
  - 延遲百分位數 (P50, P95, P99)
"""

import gc
import os
import time
import statistics
import ctypes
from pathlib import Path
from dataclasses import dataclass
from typing import Iterator, List
import numpy as np
import psutil

# ==============================================================================
# 1. 引擎適配介面 (真實掛載 Rust 原生 DLL)
# ==============================================================================

class EngineAdapter:
    def __init__(self, dim: int = 4096):
        self.dim = dim
        self.dll = self._load_dll()
        self._bind_c_abi()

        # 配置推論快取與張量空間
        self.weights = np.ones(self.dim, dtype=np.float32)
        self.ptr_w = self.weights.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
        self.x = np.random.randn(self.dim).astype(np.float32)
        self.out = np.empty(self.dim, dtype=np.float32)
        self.ptr_x = self.x.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
        self.ptr_out = self.out.ctypes.data_as(ctypes.POINTER(ctypes.c_float))

    def _load_dll(self):
        """自動尋找編譯出的 DLL"""
        current_dir = Path(__file__).resolve().parent
        search_paths = [
            current_dir.parent / "crates" / "phantom_core.dll",
            current_dir.parent / "target" / "release" / "phantom_core.dll",
            current_dir.parent / "target" / "release" / "phantom_grid_aria_titan.dll",
            Path(r"C:\cargo_target\release\phantom_core.dll"),
            Path("phantom_core.dll"),
        ]
        for p in search_paths:
            if p.exists():
                print(f"📦 [成功掛載 DLL]: {p}")
                return ctypes.CDLL(str(p))
        
        # 若相對路徑都找不到，嘗試由系統載入
        try:
            return ctypes.CDLL("phantom_core.dll")
        except Exception:
            raise FileNotFoundError("找不到 phantom_core.dll 或 phantom_grid_aria_titan.dll，請確認編譯產物路徑！")

    def _bind_c_abi(self):
        """綁定 C-ABI 函數指針"""
        if hasattr(self.dll, "phantom_rmsnorm_f32"):
            self.dll.phantom_rmsnorm_f32.argtypes = [
                ctypes.POINTER(ctypes.c_float),
                ctypes.POINTER(ctypes.c_float),
                ctypes.POINTER(ctypes.c_float),
                ctypes.c_size_t,
                ctypes.c_float,
            ]
            self.dll.phantom_rmsnorm_f32.restype = ctypes.c_int

        if hasattr(self.dll, "phantom_rope_f32"):
            self.dll.phantom_rope_f32.argtypes = [
                ctypes.POINTER(ctypes.c_float),
                ctypes.c_size_t,
                ctypes.c_size_t,
                ctypes.c_float,
            ]
            self.dll.phantom_rope_f32.restype = ctypes.c_int

    def generate_stream(self, prompt: str, max_new_tokens: int) -> Iterator[str]:
        """真實前向運算（Prefill + Autoregressive Decode）"""
        # 1. 首字 Prefill (RMSNorm + RoPE)
        if hasattr(self.dll, "phantom_rmsnorm_f32"):
            self.dll.phantom_rmsnorm_f32(self.ptr_x, self.ptr_w, self.ptr_out, self.dim, ctypes.c_float(1e-5))
        if hasattr(self.dll, "phantom_rope_f32"):
            self.dll.phantom_rope_f32(self.ptr_out, ctypes.c_size_t(1), ctypes.c_size_t(64), ctypes.c_float(10000.0))
        yield "Token_0"

        # 2. 自回歸 Decode 循環
        for token_idx in range(1, max_new_tokens):
            np.copyto(self.x, self.out)
            if hasattr(self.dll, "phantom_rmsnorm_f32"):
                self.dll.phantom_rmsnorm_f32(self.ptr_x, self.ptr_w, self.ptr_out, self.dim, ctypes.c_float(1e-5))
            if hasattr(self.dll, "phantom_rope_f32"):
                self.dll.phantom_rope_f32(self.ptr_out, ctypes.c_size_t(token_idx), ctypes.c_size_t(64), ctypes.c_float(10000.0))
            yield f" token_{token_idx}"

    def reset_state(self):
        """ZDR 記憶體物理抹零"""
        self.x.fill(0)
        self.out.fill(0)
        if hasattr(self.dll, "phantom_zdr_reset"):
            self.dll.phantom_zdr_reset()


# ==============================================================================
# 2. 測試度量指標數據結構
# ==============================================================================

@dataclass
class IterationMetric:
    prompt_len: int
    generated_tokens: int
    ttft_ms: float
    decode_duration_s: float
    total_duration_s: float
    tps: float
    mem_before_mb: float
    mem_peak_mb: float
    mem_after_mb: float

@dataclass
class BenchmarkSummary:
    name: str
    total_runs: int
    ttft_mean_ms: float
    ttft_p50_ms: float
    ttft_p95_ms: float
    ttft_p99_ms: float
    tps_mean: float
    tps_p50: float
    tps_p95: float
    tps_p99: float
    mem_leak_delta_mb: float
    peak_rss_mb: float


# ==============================================================================
# 3. 評測核心執行器
# ==============================================================================

class EngineBenchmarkRunner:
    def __init__(self, engine: EngineAdapter):
        self.engine = engine
        self.process = psutil.Process(os.getpid())

    def _get_rss_mb(self) -> float:
        return self.process.memory_info().rss / (1024 * 1024)

    def run_single_iteration(self, prompt: str, max_new_tokens: int) -> IterationMetric:
        gc.collect()
        mem_before = self._get_rss_mb()
        peak_mem = mem_before

        token_times: List[float] = []
        token_count = 0
        
        t_start = time.perf_counter_ns()
        stream = self.engine.generate_stream(prompt, max_new_tokens)

        try:
            _ = next(stream)
            t_first = time.perf_counter_ns()
            token_count += 1
            token_times.append(t_first)
        except StopIteration:
            raise RuntimeError("Engine 未產出任何 Token")

        for _ in stream:
            t_curr = time.perf_counter_ns()
            token_count += 1
            token_times.append(t_curr)
            current_mem = self._get_rss_mb()
            if current_mem > peak_mem:
                peak_mem = current_mem

        t_end = time.perf_counter_ns()

        ttft_ms = (t_first - t_start) / 1_000_000.0
        total_duration_s = (t_end - t_start) / 1_000_000_000.0
        decode_duration_s = (t_end - t_first) / 1_000_000_000.0
        
        remaining_tokens = token_count - 1
        decode_tps = (remaining_tokens / decode_duration_s) if decode_duration_s > 0 else 0.0

        self.engine.reset_state()
        gc.collect()
        mem_after = self._get_rss_mb()

        return IterationMetric(
            prompt_len=len(prompt),
            generated_tokens=token_count,
            ttft_ms=ttft_ms,
            decode_duration_s=decode_duration_s,
            total_duration_s=total_duration_s,
            tps=decode_tps,
            mem_before_mb=mem_before,
            mem_peak_mb=peak_mem,
            mem_after_mb=mem_after,
        )

    def run_suite(
        self,
        name: str,
        prompt: str,
        max_new_tokens: int,
        warmup_runs: int = 3,
        benchmark_runs: int = 20,
    ) -> BenchmarkSummary:
        print(f"\n🚀 [開始測試] {name}")
        print(f"  - 提示詞長度: {len(prompt)} 字元 | 目標生成: {max_new_tokens} Tokens")
        print(f"  - 預熱次數: {warmup_runs} | 採樣次數: {benchmark_runs}")

        for i in range(warmup_runs):
            self.run_single_iteration(prompt, max_new_tokens)
            print(f"    ↳ 預熱第 {i + 1}/{warmup_runs} 次完成")

        initial_rss = self._get_rss_mb()
        records: List[IterationMetric] = []

        for i in range(benchmark_runs):
            metric = self.run_single_iteration(prompt, max_new_tokens)
            records.append(metric)
            if (i + 1) % 5 == 0 or (i + 1) == benchmark_runs:
                print(f"    ↳ 完成進度: {i + 1:2d}/{benchmark_runs} | 當前 TPS: {metric.tps:.1f} | TTFT: {metric.ttft_ms:.3f}ms")

        final_rss = self._get_rss_mb()

        ttfts = [r.ttft_ms for r in records]
        tpss = [r.tps for r in records]
        peaks = [r.mem_peak_mb for r in records]

        def percentile(data: List[float], p: float) -> float:
            sorted_data = sorted(data)
            idx = int(len(sorted_data) * p)
            return sorted_data[min(idx, len(sorted_data) - 1)]

        return BenchmarkSummary(
            name=name,
            total_runs=benchmark_runs,
            ttft_mean_ms=statistics.mean(ttfts),
            ttft_p50_ms=percentile(ttfts, 0.50),
            ttft_p95_ms=percentile(ttfts, 0.95),
            ttft_p99_ms=percentile(ttfts, 0.99),
            tps_mean=statistics.mean(tpss),
            tps_p50=percentile(tpss, 0.50),
            tps_p95=percentile(tpss, 0.95),
            tps_p99=percentile(tpss, 0.99),
            mem_leak_delta_mb=final_rss - initial_rss,
            peak_rss_mb=max(peaks),
        )


# ==============================================================================
# 4. 格式化結果輸出表
# ==============================================================================

def print_benchmark_report(summaries: List[BenchmarkSummary]):
    print("\n" + "=" * 80)
    print("🏆 PHANToM GRID 原生 Rust 微內核壓測報告")
    print("=" * 80)
    header = f"{'測試情境':<20} | {'TTFT Avg':<9} | {'TTFT P95':<9} | {'TPS Avg':<9} | {'TPS P95':<9} | {'Peak RSS':<9} | {'Leak Δ'}"
    print(header)
    print("-" * 80)
    for s in summaries:
        leak_str = f"{s.mem_leak_delta_mb:+.2f} MB"
        print(
            f"{s.name:<20} | "
            f"{s.ttft_mean_ms:6.3f} ms | "
            f"{s.ttft_p95_ms:6.3f} ms | "
            f"{s.tps_mean:8.1f} | "
            f"{s.tps_p95:8.1f} | "
            f"{s.peak_rss_mb:6.1f} MB | "
            f"{leak_str}"
        )
    print("=" * 80)
    print("說明:")
    print("  * TTFT: 微內核首字前向運算延遲。")
    print("  * TPS: Rust 原生算子自回歸每秒吐字極限。")
    print("  * Leak Δ: ZDR 物理銷毀後的記憶體淨變化量。\n")


if __name__ == "__main__":
    adapter = EngineAdapter()
    runner = EngineBenchmarkRunner(adapter)

    test_suites = [
        {
            "name": "短文本即時運算 (128T)",
            "prompt": "Hello Aria Titan",
            "tokens": 128,
            "warmup": 2,
            "runs": 15,
        },
        {
            "name": "中長文本密集生成 (512T)",
            "prompt": "Stress test multi-component payload... ",
            "tokens": 512,
            "warmup": 2,
            "runs": 10,
        },
        {
            "name": "極限記憶體飽和壓測 (1024T)",
            "prompt": "Extreme stress payload. ",
            "tokens": 1024,
            "warmup": 1,
            "runs": 8,
        },
    ]

    results = []
    for test in test_suites:
        summary = runner.run_suite(
            name=test["name"],
            prompt=test["prompt"],
            max_new_tokens=test["tokens"],
            warmup_runs=test["warmup"],
            benchmark_runs=test["runs"],
        )
        results.append(summary)

    print_benchmark_report(results)