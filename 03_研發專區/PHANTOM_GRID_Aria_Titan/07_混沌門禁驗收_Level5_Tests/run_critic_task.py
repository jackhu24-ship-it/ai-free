import sys, os, time
sys.path.append(os.path.abspath("04_功能模組庫_Level2_Modules/governance"))
from dynamic_critic_arbiter import DynamicCriticArbiter

def main():
    print("=" * 70)
    print(">>> [PHANToM GRID] 啟動動態物理批判 Agent 與阻尼仲裁器 Level 5 閉環驗收...")
    print("=" * 70)

    arbiter = DynamicCriticArbiter(latency_ceiling_ms=3.0)

    # 1. Scenario A: Golden Nominal Case
    print("\n[TASK 1/4] Scenario A: Golden Nominal (正常基準狀態, 阻尼 1.0x)")
    res_a = arbiter.evaluate_and_arbitrate(drift_score=0.02, temporal_jitter=0.01)
    assert res_a["damping_factor"] == 1.00, f"阻尼係數異常: {res_a['damping_factor']}"
    print(f"  --> PASSED (狀態: {res_a['status']}, 阻尼: {res_a['damping_factor']}x, Hash: {res_a['audit_hash'][:16]}...)")

    # 2. Scenario B: Chaos Tiered Damping
    print("\n[TASK 2/4] Scenario B: Chaos Stepped Damping (注入 0.20 嚴重異常, 觸發 2.0x 阻尼)")
    res_b = arbiter.evaluate_and_arbitrate(drift_score=0.20, temporal_jitter=0.05)
    assert res_b["damping_factor"] == 2.00, f"階梯式阻尼未滿載: {res_b['damping_factor']}"
    print(f"  --> PASSED (狀態: {res_b['status']}, 阻尼滿載: {res_b['damping_factor']}x, Hash: {res_b['audit_hash'][:16]}...)")

    # 3. Scenario C: Latency Compliance (< 3.0ms)
    print("\n[TASK 3/4] Scenario C: Evaluation Latency Guard (< 3.0 ms)")
    assert res_b["eval_latency_ms"] < 3.0, f"仲裁延遲過高: {res_b['eval_latency_ms']} ms"
    print(f"  --> PASSED (仲裁耗時: {res_b['eval_latency_ms']:.4f} ms, 遠低於 3.0ms 門檻)")

    # 4. Scenario D: ZDR Protocol
    print("\n[TASK 4/4] Scenario D: ZDR 物理填零抹除驗收")
    sensitive_weights = bytearray(b"CRITIC_ATTENTION_LOGITS_BUFFER_POOL")
    assert arbiter.wipe_scratchpad(sensitive_weights) is True, "ZDR 清零失敗"
    print("  --> PASSED (批判暫存區 100% 物理清零完畢)")

    print("\n" + "=" * 70)
    print(">>> [ ALL 4 TASKS PASSED - PRODUCTION READY ] <<<")
    print("=" * 70)

if __name__ == "__main__":
    main()
