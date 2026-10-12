import requests
import time

url = "http://127.0.0.1:8000"

print("=" * 60)
print(">>> [TEST] 驗證 ARIA-TITAN REST API 介面")
print("=" * 60)

try:
    # 1. 測試健康檢查
    r = requests.get(f"{url}/health", timeout=3)
    print("✓ 健康狀態檢查:", r.json())

    # 2. 測試同步推論端點
    t0 = time.perf_counter()
    r = requests.post(f"{url}/infer/sync", json={"tokens_to_generate": 30}, timeout=5)
    t1 = time.perf_counter()
    print("✓ 同步推論響應:", r.json())
    print(f"✓ 總請求延遲: {(t1 - t0) * 1000:.2f} ms")
    print("=" * 60)
except Exception as e:
    print(f"[-] 伺服器未啟動或連線失敗: {e}")
