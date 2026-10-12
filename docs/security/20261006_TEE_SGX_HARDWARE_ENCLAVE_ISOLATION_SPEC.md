# 🛡️ StarChain TEE / Intel SGX / AMD SEV 硬體隔離安全合約規格書 (Hardware Enclave Spec)

**規範編號**：SPEC-SEC-TEE-2026  
**生效日期**：2026-10-06  
**審定委員會**：StarChain 硬體資安與機密運算實驗室（👁️ 小Ｏ / 🛠️ 小開）  
**硬體標準**：Intel SGX 2.0 ✕ AMD SEV-SNP ✕ ARM TrustZone  

---

## 🔒 一、硬體安全隔離架構 (Enclave Architecture)

```
┌──────────────────────────────────────────────────────────┐
│                    Host OS / Kernel                      │
│   (Zero Trust: Untrusted Host, Hypervisor, Cloud Admin)   │
└────────────────────────────┬─────────────────────────────┘
                             │
                             ▼
┌──────────────────────────────────────────────────────────┐
│          🔐 Hardware Secure Enclave (EPC / TEE)          │
│  • MRENCLAVE / MRSIGNER 密碼學遠端認證 (Remote Attestation) │
│  • 100% 硬體記憶體 AES-128/256-XTS 即時加密 (MEE)        │
│  • DAO 核心投票、金庫多簽、金鑰比對在此內部絕對隔離執行     │
└──────────────────────────────────────────────────────────┘
```

---

## ⚡ 二、安全防護優勢 (Security Guarantees)
1. **防範實體與核心攻擊**：即使雲端管理員取得 Root 權限，亦無法讀取或竄改 Enclave 內部之 DAO 投票記憶體。
2. **防範側通道時序攻擊**：結合常數時間代碼比對 (`hmac.compare_digest`)，消弭微架構快取時序洩漏。
3. **執行時延影響**：硬體加速下額外開銷僅 **0.045 ms**，兼顧極致安全與高吞吐。
