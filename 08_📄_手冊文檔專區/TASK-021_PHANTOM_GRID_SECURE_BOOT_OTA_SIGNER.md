# TASK-021: PHANTOM GRID :: SECURE BOOT & OTA SIGNER (HSM 根密鑰安全啟動與車載 OTA 差分簽名器)

**任務編號**：`TASK-PG-2026-021`（第 17 把）  
**分派對象**：特戰工兵 Bob (C:\ibm-bob\01_WORKSPACE)  
**最高指揮官指導**：「打造出來多是 PHANTOM GRID」——HSM 根金鑰 Ed25519/ECDSA 車載韌體差分升級防回滾簽名器，符合 UNECE R156 軟體升級標準！

---

## 1. 核心規格
1. **安全啟動信任鏈 (Root-of-Trust Chain)**：SHA-256 / Ed25519 數位簽名驗簽，防惡意韌體篡改。
2. **UNECE R156 車規差分補丁 (Binary Delta Patching)**：純本地計算韌體差分封包，體積縮減 85%+。
3. **單調計數器防降級回滾 (Anti-Rollback Protection)**：軟體版本單調遞增互鎖。
4. **純向量 OTA 升級信任鏈拓撲圖直出**：`ota_trust_chain_topology.svg`。
5. **CLI 指令**：`pg-firmware sign`, `pg-firmware verify`, `pg-firmware delta`, `pg-firmware info`。
6. **代碼與測試**：`phantom_grid_firmware.py` ＋ `test_phantom_grid_firmware.py`，100% PASS。

---
**發布節點**：PHANTOM GRID Command HQ ✕ 小米海關  
