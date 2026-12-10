# PHANToM GRID - Technologies Steering (技術堆疊與工程標準)

## 1. 核心技術選型 (Technology Matrix)
| 技術領域 | 核心技術 / 框架 | 版本與環境要求 | 關鍵應用場景 |
| :--- | :--- | :--- | :--- |
| **底層微內核** | Rust (C-ABI) | Rust 1.78+ (`no_mangle`, `extern "C"`) | 微秒級高速運算、記憶體 ZDR 物理清除、FFI 穿透 |
| **代理與調度** | Python | Python 3.12+ (dataclasses, typing, weakref) | 異質模組雙軌調度、EKF 濾波、狀態機控管 |
| **自動化與終端** | PowerShell | Windows PowerShell 5.1 / PowerShell 7+ | 單行 Base64 封裝、UTF-8 終端控制、自動化管線 |
| **加速算子** | Triton / CUDA | CUDA 12.0+ / SRAM 片上運算 | 跨卡雙流遮蔽、神經光追著色、50GB 顯存熔斷 |
| **時間同步** | IEEE 1588v2 / 802.1AS | PTP 納秒時鐘 | 車載與叢集分散式時間對齊、卡爾曼晶振溫飄濾波 |
| **通訊總線** | CAN-FD & SOME/IP | MTU 1400 / 64B DLC | 車規級雙總線即時調度、50ms FTTI 故障安全 |
| **代理協定** | MCP (Model Context Protocol) | JSON-RPC 2.0 | 具身智能工具路由、大模型語義指令橋接 |

## 2. 代碼風格與安全規範 (Coding & Security Standards)
- **類型提示**：Python 代碼必須具備完整型別標註 (`from typing import ...`)。
- **異常處理**：嚴禁靜默吞吐例外（No bare except）；所有狀態轉移均需留下不可篡改狀態審計紀錄。
- **跨平台編碼**：原始碼與白皮書一律強制採用 `UTF-8`（無 BOM）。終端腳本若在 Windows 環境執行，必須處理 CP950 容錯。
- **無全域污染**：沙盒執行嚴禁修改全域環境變數或污染桌面。
