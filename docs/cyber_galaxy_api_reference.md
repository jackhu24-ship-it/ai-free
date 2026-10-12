# 📚 StarChain Cyber-Galaxy API 與操作指南 (API & Operations Reference)

**版本**：v0.9.0-CyberGalaxy  
**官方文檔站**：`https://docs.getstarchain.com`  

---

## ⚡ 一、70 Gbps 量子網關 API (Quantum Gateway)

```python
from quantum_gateway import QuantumGatewayEngine

gw = QuantumGatewayEngine(bandwidth_gbps=70.0)
channel = gw.establish_quantum_key_exchange("Earth-Node-01", "Cyber-Galaxy-Node-10K")
print(f"Session Key: {channel['session_key_id']} | QBER: {channel['quantum_bit_error_rate']}")
```

---

## 🧠 二、WASM 邊緣神經推理 (WASM Edge AI)

```python
from wasm_ai_engine import WasmAiEngine

ai = WasmAiEngine()
res = ai.run_edge_inference([0.5] * 16)
print(f"Inference Latency: {res['inference_latency_microseconds']} µs | Throughput: {res['throughput_tx_per_sec']} Tx/s")
```

---

## 🌱 三、Green-Staking 能耗與碳中和 (Green-Staking)

```python
from green_staking_watcher import GreenStakingWatcher

watcher = GreenStakingWatcher(node_count=10000)
audit = watcher.monitor_power_and_calculate_rewards()
print(f"Energy: {audit['power_consumption_kwh_per_1k_nodes']} kWh/1k nodes | APR: {audit['eco_boosted_apr_pct']}%")
```

---

## 🔒 四、q-STARK 智能合約鏈上調用 (q-STARK Contract)

```solidity
// 調用 q-STARK 驗證合約
IQStarkVerifier(qstarkVerifierAddress).verifyQStarkProof(
    rootCommitment,
    friProofBytes,
    evaluationPointsArray
);
```
