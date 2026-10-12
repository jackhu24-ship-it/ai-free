PHANToM GRID :: ARIA-TITAN 合體模組實體放置詳細路徑拓撲

Plaintext

PHANToM\_GRID\_Aria\_Titan/

├── Cargo.toml                                       # Rust Workspace / Root 專案設定

├── Cargo.lock

│

├── crates/                                          # \[底層 Rust 核心引擎艙]

│          └── **phantom\_core/**                       # 原生微內核 (4,005.6 FPS / 0.25 ms)

│          ├── Cargo.toml                           # 宣告 crate-type = \["cdylib", "rlib"]

│          └── src/ 

│                       ├── lib.rs                      # C-ABI 導出介面 (#\[no\_mangle] pub extern "C")

│                   ├── ops.rs                      # RMSNorm, RoPE, MatMul 核心算子

│                   └── zdr.rs                      # Zero-Driven-Reset 物理內存銷毀核心

│

├── target/                                          # \[Rust 構建二進制產物]

│   └── release/

│                 ├── phantom\_grid\_aria\_titan.dll             # Windows 平台動態鏈結庫 (或 libphantom\_core.so)

│                 └── ...

│

├── python/                                          # \[上層 Python 航母調度艙]

│   ├──  bridge/                                    # 👑 零拷貝 C-ABI 轉接模組專屬艙

│   │           ├── \_\_init\_\_.py                    # 導出 AriaTitanBridge / 封裝引用

│   │           └── rust\_bridge.py                 # 🚀 本次工單核心：Ctypes / C-ABI Zero-Copy Nexus

│   │

│   ├── core/                                       # Python 側狀態機與模型架構

│   │         ├── \_\_init\_\_.py

│   │         ├── model.py                         # ARIA-TITAN 模型主結構

│   │         └── context.py                       # 上下文與 KV-Cache 管理

│   │

│   ├── runner.py                                   # 終端調度入口 (調用 rust\_bridge.py 完全體)

│   ├── interactive\_cli.py                          # 互動式 CLI 戰情室

│   └── tests/                                      # Gate-Before-Ship 驗收測試集

│               ├── test\_zdr\_leak.py                # 500 次 Reset 0.00 MB 洩漏驗收

│               └── test\_bridge\_latency.py          # 端到端 0.25 ms 延遲指標回歸

│

└── specs/                                           # 系統白皮書與架構規範

&#x20;           ── spec\_c\_abi\_nexus.md                    # 零拷貝 C-ABI 介面定義白皮書



