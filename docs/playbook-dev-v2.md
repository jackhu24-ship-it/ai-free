# 📘 StarChain 官方開發者實戰手冊 (Developer Playbook v2.0)

**發布版本**：v2.0.0-MainnetGA  
**官方文檔站**：`https://docs.getstarchain.com`  
**發布日期**：2026-10-15  

---

## 🐳 一、Docker 一鍵容器化運行 (Dockerized Quickstart)

```bash
cd examples/docker-demo
docker-compose up -d
```

### Docker 容器內架構
1. **PQC 密鑰封裝引擎**：FIPS 203 (ML-KEM-768) + FIPS 204 (ML-DSA-65)
2. **多鏈橋接網關**：Polkadot / Fantom / Cosmos / Solana / BSC
3. **AI 費用預測代理**：自動微調 Gas 支出

---

## 💻 二、5 分鐘 Python SDK 範例

```python
from multi_chain_bridge_fantom import MultiChainBridgeFantom
from fee_opt_ai import FeeOptAi

# 1. 取得 AI 預測最佳費用
fee_ai = FeeOptAi()
optimal_fee = fee_ai.predict_optimal_fee_usd()
print("Optimal Gas:", optimal_fee["ai_optimized_fee_usd"])

# 2. 執行 Fantom / Polkadot 跨鏈原子交換
bridge = MultiChainBridgeFantom()
swap = bridge.execute_ftm_dot_atomic_swap("fantom_sonic")
print("Swap Hash:", swap["tx_hash"])
```
