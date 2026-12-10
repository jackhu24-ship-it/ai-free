# 🛠️ StarChain 官方 SDK 參考手冊 (SDK Reference v1.0)

**版本**：v1.0.0-GA  
**發布日期**：2026-09-20  
**支援語言**：Python 3.10+, Node.js 18+, Rust 1.75+, Go 1.21+  

---

## ⚡ 一、模組導覽 (Module Index)

| 模組名稱 | 類別 / 介面 | 核心功能 |
| :--- | :--- | :--- |
| `pqc_gateway` | `PqcGatewayContractEngine` | NIST FIPS 203/204/205 密鑰封裝與簽章 |
| `demo_scheduler` | `CustomerDemoScheduler` | 客戶展示與端到端多模態跑通 |
| `multi_chain` | `StarchainMultiChainBridge` | Cosmos IBC / Solana SVM / Polkadot XCM / BSC EVM 跨鏈路由 |
| `dao_governance` | `DaoVotingEngine` | 鏈上提案、去中心化投票與金庫釋放 |
| `telemetry_alert` | `L2TelemetryAlertEngine` | 地月 L2 退相干與抖動偵測、PagerDuty 告警 |

---

## 💻 二、5 行極速調用範例 (Quickstart)

```python
from starchain_multi_chain_bridge import StarchainMultiChainBridge

bridge = StarchainMultiChainBridge()
transfer = bridge.execute_multi_chain_pqc_transfer("polkadot_relay")
print("Bridge Status:", transfer["status"], "Tx Hash:", transfer["tx_hash"])
```
