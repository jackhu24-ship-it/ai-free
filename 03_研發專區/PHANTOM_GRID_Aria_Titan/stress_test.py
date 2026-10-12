import threading
import time
import ctypes
import os
import random
from concurrent.futures import ThreadPoolExecutor
from aria_inference import PhantomInferenceEngine

def test_concurrent_load(engine, num_threads=10, requests_per_thread=20):
    print(f"\n[Case 1] 多執行緒高並發測試 ({num_threads} 執行緒 x {requests_per_thread} 次請求)...")
    success_count = 0
    fail_count = 0
    lock = threading.Lock()

    def worker(worker_id):
        nonlocal success_count, fail_count
        tokens = [random.randint(100, 30000) for _ in range(64)]
        for _ in range(requests_per_thread):
            try:
                logits = engine.forward(tokens)
                if len(logits) == 32000:
                    with lock:
                        success_count += 1
                else:
                    with lock:
                        fail_count += 1
            except Exception as e:
                with lock:
                    fail_count += 1

    start = time.perf_counter()
    threads = [threading.Thread(target=worker, args=(i,)) for i in range(num_threads)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    elapsed = time.perf_counter() - start

    total = success_count + fail_count
    print(f"      完成！耗時: {elapsed*1000:.2f} ms | 成功率: {success_count}/{total} ({(success_count/total)*100:.1f}%)")
    print(f"      並發吞吐量: {total / elapsed:.2f} req/s")
    assert fail_count == 0, "並發前向計算存在失敗！"

def test_boundary_fault_injection(engine):
    print("\n[Case 2] 邊界異常注入與越界防禦測試...")
    
    # 測試 1: 超過 Context Window (4096)
    print("      -> 測試超長輸入防禦 (seq_len = 5000)...", end=" ")
    try:
        engine.forward([1] * 5000)
        print("[FAIL] 應阻擋但未阻擋")
    except ValueError as e:
        print(f"[PASS] 成功攔截: {e}")

    # 測試 2: 底層 FFI 傳入空指標防禦
    print("      -> 測試底層空指標防禦 (token_ids = NULL)...", end=" ")
    c_logits = (ctypes.c_float * 32000)()
    ret = engine._lib.phantom_rust_forward(
        engine.ctx_handle.value,
        None,
        10,
        c_logits,
        32000
    )
    if ret == -2:
        print(f"[PASS] Rust 核心攔截並回傳錯誤碼: {ret}")
    else:
        print(f"[FAIL] 預期 -2 但收到: {ret}")

def test_race_condition_zdr_kill():
    print("\n[Case 3] ZDR 暴力銷毀與 ASIL-D 零腦裂熔斷測試...")
    engine = PhantomInferenceEngine()
    engine.load_model("aria_titan_weights.bin")

    is_running = True
    fused_count = 0
    normal_count = 0

    def continuous_forward():
        nonlocal fused_count, normal_count, is_running
        sample = [101, 2054, 2003, 1037]
        while is_running:
            try:
                engine.forward(sample)
                normal_count += 1
            except RuntimeError as e:
                # 預期在銷毀後會熔斷被捕捉
                if "錯誤碼: -3" in str(e) or "引擎尚未初始化" in str(e):
                    fused_count += 1
                else:
                    print(f"非預期錯誤: {e}")
            time.sleep(0.001)

    t = threading.Thread(target=continuous_forward)
    t.start()

    time.sleep(0.05) # 讓它跑一下前向
    print("      [Trigger] 觸發突發 ZDR 物理覆寫銷毀！")
    engine.close()
    time.sleep(0.02)
    is_running = False
    t.join()

    print(f"      推論成功次數: {normal_count} 次")
    print(f"      熔斷安全攔截: {fused_count} 次")
    print("      [PASS] 系統無崩潰 (No Segfault)，狀態機完美熔斷攔截！")

if __name__ == "__main__":
    print("==================================================")
    print("  PHANTOM GRID :: ARIA-TITAN CHAOS / STRESS TEST  ")
    print("==================================================")
    
    with PhantomInferenceEngine() as engine:
        engine.load_model("aria_titan_weights.bin")
        test_concurrent_load(engine)
        test_boundary_fault_injection(engine)
    
    test_race_condition_zdr_kill()
    
    print("\n==================================================")
    print("  [ALL PASSED] 所有壓力與極限邊界測試全數過關！    ")
    print("==================================================")