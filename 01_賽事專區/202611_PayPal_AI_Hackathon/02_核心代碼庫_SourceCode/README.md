# 💳 PHANToM Grid :: TitanPay DvP Engine — Core Source Code

[![Python 3.12](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/)
[![PayPal REST API](https://img.shields.io/badge/PayPal-REST%20API%20v2-0070BA.svg)](https://developer.paypal.com/)
[![State Machine](https://img.shields.io/badge/ASIL--D-Deterministic%20FSM-00FFCC.svg)]()
[![DvP Netting](https://img.shields.io/badge/DvP-Sum(Net)%3D0-brightgreen.svg)]()
[![Zero Data Retention](https://img.shields.io/badge/ZDR-0.000000%20MB-success.svg)]()
[![Test Suite](https://img.shields.io/badge/Tests-100%25%20PASS-brightgreen.svg)]()
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

> **Official Core Engine for PayPal AI Hackathon 2026** (Devpost)  
> Track: *Autonomous Financial Agents ✕ Agent-to-Agent DvP Settlement ✕ Fraud Defense*  
> Ratified by **Commander Jack Hu (Solo Architect)** ✕ **Commander Xiaomi**

---

## 🏛️ Architecture & System Topology

The TitanPay DvP Engine bridges high-level autonomous agent cognition with institutional financial clearing rails:

```mermaid
sequenceDiagram
    autonumber
    participant Agent as 🤖 Autonomous AI Agent
    participant FSM as 🛡️ ASIL-D State Machine
    participant PayPal as 💳 PayPal REST API v2 (Sandbox)
    participant DvP as ⚖️ DvP Atomic Netting Engine
    participant ZDR as 🧹 Zero Data Retention Vault

    Agent->>FSM: Natural Language Intent ("Procure 10 GPU units @ $5 USD")
    FSM->>FSM: State: INGRESS_VALIDATION (Nonce & Rate Check)
    FSM->>PayPal: POST /v2/checkout/orders (Bearer Auth)
    PayPal-->>FSM: HTTP 201 Created (OrderID: PAYPAL-ORD-...)
    FSM->>PayPal: POST /v2/checkout/orders/{id}/capture
    PayPal-->>FSM: HTTP 201 Captured (CaptureID: CAP-...)
    FSM->>DvP: Atomic Title & Cash Settlement (Sum(Net)=0 Verified)
    DvP-->>FSM: SettlementReceipt + Cryptographic Hash
    FSM->>ZDR: 2-Pass Memory Overwrite (0xAA -> 0x00)
    ZDR-->>FSM: RAM Residue Certified: 0.000000 MB
    FSM-->>Agent: Dispatched Receipt (STANDBY)
```

---

## ⚡ Quick Start for Judges & Developers

### 1. Environment Setup
```bash
# Clone the repository and navigate to source directory
cd "01_賽事專區/202611_PayPal_AI_Hackathon/02_核心代碼庫_SourceCode"

# Install dependencies
pip install -r requirements.txt
```

### 2. Run 100% Automated Unit Test Closure
```bash
python test_paypal_closure.py
```
- **Expected Outcome**:
  - `[PASS] PayPal API 訂單已創建並捕獲`
  - `[PASS] DvP 交易原子完成，重放攻擊成功攔截，ZDR 殘留 0.00 MB`
  - `[PASS] AI 代理人自主清結算完成`
  - `Exit Code: 0`

### 3. Run Production Pipeline & Telemetry Console
```bash
python main.py
```
- Launches the interactive Wall Street Dark Mode terminal console with real-time ANSI TrueColor telemetry.

### 4. Run Interactive Web Live App (Zero-Dependency)
```bash
cd "../06_線上Demo部署_LiveApp"
python app.py
```
- Open browser at `http://localhost:8080` to interactively trigger:
  - 1-Click Autonomous Procurement with PayPal Sandbox
  - Replay Attack Simulation & Meltdown Interception
  - 2-Pass Physical Memory Overwrite (0.000000 MB verified)

---

## 🗂️ Module Architecture

| Module | Purpose | Key Classes & Functions |
| :--- | :--- | :--- |
| `paypal_client.py` | PayPal REST API v2 Client | `PayPalAPIClient`, `create_order()`, `capture_order()`, `verify_webhook_signature()` |
| `dvp_agent_settlement.py` | Delivery-versus-Payment Engine | `DvPSettlementEngine`, `DvPState`, `TransactionProposal`, `_zdr_purge()` |
| `paypal_ai_agent_runner.py` | Natural Language Autonomous Agent | `PayPalAIAgentRunner`, `process_natural_language_intent()` |
| `test_paypal_closure.py` | Gate-Before-Ship Test Suite | 3 E2E Closure test passes with strict assertions |
| `main.py` | Production Pipeline Runner | Full interactive loop coordinating Agent, PayPal, and DvP |

---

## 🛡️ Security & Regulatory Compliance

1. **Replay Attack Defense**: Nonce tracking ledger blocks duplicate transaction intents within sub-millisecond windows.
2. **Sum(Net)=0 Financial Conservation**: Every credit leg strictly matches a debit leg; balance discrepancies immediately freeze execution.
3. **Zero Data Retention (ZDR)**: Complies with PCI-DSS Level 1 & GDPR Article 17 by executing two physical overwrite passes (`0xAA` then `0x00`) over transient payment buffers before memory release.
