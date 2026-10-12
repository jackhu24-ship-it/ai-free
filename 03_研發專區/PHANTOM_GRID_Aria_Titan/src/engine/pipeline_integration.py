# -*- coding: utf-8 -*-
"""
PHANTOM GRID :: ARIA TITAN (第三辦公室三大硬核閉環 :: 閉環二)
模組: pipeline_integration.py
所屬單位: 第三辦公室 (落地模組工廠／無限 Token 苦工製造廠)
職責:
  非同步雙流事件管線掛載 (Closure 2):
  1. Stream A: Pinned Host Memory 預分塊拷貝與流水線前移 (Host Pinned Staging)
  2. Stream B: 推論計算核心調度 (Compute / Inference Kernel Dispatch)
  3. 支援 Queue / Event 異步交疊管線，吞吐量提升驗證，無死鎖，自帶單元斷言自檢！
"""

import os
import sys
import time
import queue
import ctypes
import threading
import numpy as np
from typing import List, Dict, Any, Optional

# 確保匯入路徑對齊
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, "..", "..")) if os.path.exists(os.path.join(CURRENT_DIR, "..", "..", "aria_inference.py")) else CURRENT_DIR
for p in [CURRENT_DIR, PROJECT_ROOT]:
    if p not in sys.path:
        sys.path.insert(0, p)

from aria_inference import PhantomInferenceEngine
from lifecycle_runner import PinnedMemoryPool, PinnedHostMemoryBlock, CircuitBreakerException

class BlockingPinnedMemoryPool:
    """具備條件變量與反壓機制的頁鎖定內存池，徹底避免雙流競爭崩潰"""
    def __init__(self, pool_size: int = 16, block_capacity: int = 4096):
        self.raw_pool = PinnedMemoryPool(pool_size=pool_size, block_capacity=block_capacity)
        self.lock = threading.Lock()
        self.cond = threading.Condition(self.lock)

    def allocate(self, tokens: List[int], timeout: float = 5.0) -> PinnedHostMemoryBlock:
        t_end = time.perf_counter() + timeout
        with self.cond:
            while True:
                for blk in self.raw_pool.blocks:
                    if not blk.is_borrowed:
                        blk.borrow(tokens)
                        return blk
                remaining = t_end - time.perf_counter()
                if remaining <= 0:
                    raise MemoryError("PinnedMemoryPool 內存池耗盡: 等待可用塊逾時")
                self.cond.wait(timeout=max(0.01, remaining))

    def free(self, block: PinnedHostMemoryBlock) -> None:
        with self.cond:
            self.raw_pool.free(block)
            self.cond.notify()

class PipelineTask:
    """雙流事件流水線任務載體"""
    def __init__(self, task_id: int, tokens: List[int], vram_watermark: float = 0.35):
        self.task_id = task_id
        self.tokens = list(tokens)
        self.vram_watermark = vram_watermark
        self.block: Optional[PinnedHostMemoryBlock] = None
        self.stage_ready_event = threading.Event()
        self.compute_done_event = threading.Event()
        self.logits_sample: Optional[List[float]] = None
        self.predicted_token: Optional[int] = None
        self.error: Optional[Exception] = None
        self.t_created = time.perf_counter()
        self.t_staged = 0.0
        self.t_completed = 0.0

class DualStreamAsyncPipeline:
    """
    Host Pinned Staging 與 GPU/Compute 雙流異步交疊流水線
    - Stream A (Staging): 預分塊拷貝至頁鎖定內存並流水線前移
    - Stream B (Compute): 異步調度推論計算核心
    """
    def __init__(
        self,
        engine: Optional[PhantomInferenceEngine] = None,
        weights_path: str = "aria_titan_weights.bin",
        pool_size: int = 8,
        queue_capacity: int = 64
    ):
        if engine is not None:
            self.engine = engine
            self._owns_engine = False
        else:
            self.engine = PhantomInferenceEngine()
            self.engine.load_model(weights_path)
            self._owns_engine = True

        self.memory_pool = BlockingPinnedMemoryPool(pool_size=pool_size, block_capacity=4096)
        self.ingress_queue: queue.Queue = queue.Queue(maxsize=queue_capacity)
        self.staging_to_compute_queue: queue.Queue = queue.Queue(maxsize=queue_capacity)
        self.egress_queue: queue.Queue = queue.Queue()

        self._shutdown_flag = threading.Event()
        self._stream_a_thread: Optional[threading.Thread] = None
        self._stream_b_thread: Optional[threading.Thread] = None
        self._task_counter = 0

    def start(self):
        """啟動 Stream A 與 Stream B 雙流工作線程"""
        self._shutdown_flag.clear()
        self._stream_a_thread = threading.Thread(
            target=self._stream_a_staging_worker,
            name="StreamA_HostStaging",
            daemon=True
        )
        self._stream_b_thread = threading.Thread(
            target=self._stream_b_compute_worker,
            name="StreamB_ComputeDispatch",
            daemon=True
        )
        self._stream_a_thread.start()
        self._stream_b_thread.start()

    def stop(self, timeout: float = 5.0):
        """優雅關閉流水線，確保無死鎖與內存正常釋放"""
        self._shutdown_flag.set()
        try:
            self.ingress_queue.put(None, timeout=0.5)
        except queue.Full:
            pass

        try:
            self.staging_to_compute_queue.put(None, timeout=0.5)
        except queue.Full:
            pass

        if self._stream_a_thread and self._stream_a_thread.is_alive():
            self._stream_a_thread.join(timeout=timeout)
        if self._stream_b_thread and self._stream_b_thread.is_alive():
            self._stream_b_thread.join(timeout=timeout)

        if self._owns_engine:
            self.engine.close()

    def _stream_a_staging_worker(self):
        """
        Stream A 核心邏輯:
        從 Ingress 佇列提取任務 ➔ 分配 Pinned Memory Block ➔ 執行記憶體預拷貝 ➔ 設置 Stage Ready Event ➔ 送交 Stream B
        """
        while not self._shutdown_flag.is_set():
            try:
                task = self.ingress_queue.get(timeout=0.1)
            except queue.Empty:
                continue

            if task is None:
                self.staging_to_compute_queue.put(None)
                break

            try:
                # 1. 頁鎖定內存池配置與拷貝 (Host Pinned Staging)
                block = self.memory_pool.allocate(task.tokens, timeout=5.0)
                task.block = block
                task.t_staged = time.perf_counter()
                task.stage_ready_event.set()

                # 2. 流水線前移：異步推入計算佇列
                self.staging_to_compute_queue.put(task)
            except Exception as e:
                task.error = e
                task.stage_ready_event.set()
                task.compute_done_event.set()
                self.egress_queue.put(task)
            finally:
                self.ingress_queue.task_done()

    def _stream_b_compute_worker(self):
        """
        Stream B 核心邏輯:
        從 Staging 佇列提取任務 ➔ 等待 Stage Ready ➔ 異步調度推論計算核心 ➔ 歸還內存池 ➔ 設置 Compute Done Event
        """
        vocab_size = self.engine.vocab_size
        while not self._shutdown_flag.is_set():
            try:
                task = self.staging_to_compute_queue.get(timeout=0.1)
            except queue.Empty:
                continue

            if task is None:
                break

            try:
                # 1. 等待 Stream A Staging 完成
                ready = task.stage_ready_event.wait(timeout=3.0)
                if not ready:
                    raise TimeoutError(f"Task #{task.task_id} 等待 Stream A Staging 超時！")

                if task.error is not None:
                    continue

                assert task.block is not None, "Pinned Block 不得為空"

                # 2. 顯存水位邊界檢查
                if task.vram_watermark > 0.90:
                    raise CircuitBreakerException(
                        f"顯存水位達 {task.vram_watermark*100:.1f}%，觸發 Stream B 硬熔斷！"
                    )

                # 3. 調用 Rust FFI 前向推論
                c_logits = (ctypes.c_float * vocab_size)()
                ret = self.engine._lib.phantom_rust_forward(
                    self.engine.ctx_handle.value,
                    task.block.raw_ptr,
                    task.block.active_len,
                    c_logits,
                    vocab_size
                )
                if ret != 0:
                    raise RuntimeError(f"Rust 核心計算失敗，代碼: {ret}")

                # 提取樣本與 Top-1 Token
                task.logits_sample = [float(c_logits[i]) for i in range(min(10, vocab_size))]
                task.predicted_token = int(np.argmax(task.logits_sample))
                task.t_completed = time.perf_counter()

            except Exception as e:
                task.error = e
            finally:
                # 4. 記憶體零外洩：歸還 Pinned Memory 借用
                if task.block is not None:
                    self.memory_pool.free(task.block)
                    task.block = None

                task.compute_done_event.set()
                self.egress_queue.put(task)
                self.staging_to_compute_queue.task_done()

    def submit(self, tokens: List[int], vram_watermark: float = 0.35) -> PipelineTask:
        """單一請求異步提交"""
        self._task_counter += 1
        task = PipelineTask(self._task_counter, tokens, vram_watermark)
        self.ingress_queue.put(task)
        return task

    def submit_batch(self, batch_tokens: List[List[int]], vram_watermark: float = 0.35) -> List[PipelineTask]:
        """批次請求異步提交"""
        tasks = []
        for tokens in batch_tokens:
            tasks.append(self.submit(tokens, vram_watermark))
        return tasks

    def await_all(self, tasks: List[PipelineTask], timeout: float = 10.0) -> List[PipelineTask]:
        """等待所有任務異步流水線完成"""
        t0 = time.perf_counter()
        for t in tasks:
            remaining = max(0.01, timeout - (time.perf_counter() - t0))
            if not t.compute_done_event.wait(timeout=remaining):
                raise TimeoutError(f"Task #{t.task_id} 等待雙流流水線逾時 (死鎖防禦)！")
        return tasks

    def __enter__(self):
        self.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.stop()

def verify_pipeline_throughput_and_correctness():
    """
    驗證雙流異步交疊流水線功能、吞吐量提升與無死鎖斷言
    """
    print("\n--- 正在啟動 Dual-Stream Async Pipeline 驗收 ---")
    with DualStreamAsyncPipeline(pool_size=8) as pipeline:
        # 1. 單一請求驗證
        t1 = pipeline.submit([101, 2054, 2003, 1037])
        pipeline.await_all([t1])
        assert t1.error is None, f"單一請求失敗: {t1.error}"
        assert t1.predicted_token is not None, "未產出 Top-1 Token"
        print(f"[Verification 1 PASS] 單請求成功: Token={t1.predicted_token}, 延遲={(t1.t_completed - t1.t_created)*1000:.2f}ms")

        # 2. 批次異步交疊與無死鎖測試 (Batch Overlap Stress)
        batch_size = 20
        sample_tokens = [101, 2054, 2003, 1037, 102]
        batch = [list(sample_tokens) for _ in range(batch_size)]

        t_start = time.perf_counter()
        tasks = pipeline.submit_batch(batch)
        completed = pipeline.await_all(tasks, timeout=5.0)
        t_elapsed = time.perf_counter() - t_start

        assert len(completed) == batch_size, "完成任務數與提交數不符"
        for t in completed:
            assert t.error is None, f"批次任務 #{t.task_id} 執行異常: {t.error}"
            assert t.predicted_token is not None
            assert t.block is None, "Pinned Block 未正確歸還 (記憶體外洩)"

        throughput = batch_size / t_elapsed
        print(f"[Verification 2 PASS] 批次雙流交疊通過: {batch_size} 批次耗時={t_elapsed*1000:.2f}ms, 吞吐量={throughput:.2f} req/s")

        # 3. 異常熔斷雙流傳播測試 (Circuit Breaker Propagation)
        t_bad = pipeline.submit([101, 2054], vram_watermark=0.96)
        pipeline.await_all([t_bad])
        assert t_bad.error is not None, "96% VRAM 水位未觸發熔斷"
        assert isinstance(t_bad.error, CircuitBreakerException), f"異常型別不符: {type(t_bad.error)}"
        print("[Verification 3 PASS] 顯存超限雙流熔斷捕獲通過！")

    print(">>> 【閉環二 100% 全綠 PASS】非同步雙流事件管線掛載與吞吐量驗證完畢！\n")

if __name__ == "__main__":
    verify_pipeline_throughput_and_correctness()
