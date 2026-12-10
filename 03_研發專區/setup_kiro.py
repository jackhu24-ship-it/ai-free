import os

def create_kiro_structure():
    # 定義要建立的目錄與對應的檔案內容
    files_to_create = {
        ".kiro/steering/product.md": """# Product: PHANToM GRID Core & AI Agent Framework

## Core Mission
- Build a terminal-first native LLM inference engine and AI agent framework.
- Implement zero-copy Rust FFI, ZDR (Zero-Data-Retention) physical memory wiping, RMSNorm/RoPE operators, and autoregressive token generation.

## Key Principles
- Spec-First Protocol: Every module must have a clear whitepaper and 4-diagram-1-table specification before code implementation.
- Safety & Precision: Strict adherence to memory safety and performance benchmarks.
""",
        
        ".kiro/steering/structure.md": """# Architecture Structure

- **Rust Microkernel (`phantom_core`)**: Handles high-performance inference, zero-copy FFI bridges, and memory security.
- **Python Orchestration Engine**: Manages agentic loops, task scheduling, and API integrations.
- **Terminal CLI & UI**: Interactive command-line interface for real-time operation and monitoring.
- **Specification Layer**: Markdown-based whitepapers (`SPEC_00` to `SPEC_11`) defining system topology.
""",
        
        ".kiro/steering/technologies.md": """# Technology Stack

- **Languages**: Rust (Edition 2021+), Python 3.10+
- **Environments**: Windows PowerShell, VS Code / Kiro IDE, Local/Cloud Sandboxes
- **Compute & Acceleration**: Triton SRAM kernels, Multi-card NCCL dual-stream scheduling (where applicable)
- **Communication**: C-ABI FFI bridges (`phantom_core.dll` / shared libraries)
""",
        
        ".kiro/rules/phantom_rules.md": """# PHANToM GRID - Kiro Agent Enforcement Rules

1. **Spec-First Protocol (四圖一表先行)**：
   - Never write code for a new module without an existing markdown specification or whitepaper.
2. **Rust & FFI Safety**：
   - Enforce ZDR physical memory clearing and zero-copy boundaries across all FFI calls.
3. **Script Generation & Execution**：
   - Terminal execution scripts must use pure ASCII or Base64 single-line formats to avoid Windows PowerShell decoding errors.
4. **Test Task Closed-Loop**：
   - Every code change must be verified with unit tests and stability stress tests.
"""
    }

    print("🚀 開始建立 PHANToM GRID 的 Kiro IDE 目錄與設定檔...")

    for filepath, content in files_to_create.items():
        # 確保父目錄存在
        parent_dir = os.path.dirname(filepath)
        if parent_dir and not os.path.exists(parent_dir):
            os.makedirs(parent_dir, exist_ok=True)
            print(f"📁 建立資料夾: {parent_dir}")

        # 寫入檔案（採用 UTF-8 編碼確保純 ASCII / 中文相容）
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"✅ 已建立檔案: {filepath}")

    print("\n✨ .kiro 架構初始化完成！現在 Kiro IDE 已經成功讀取你的專案規範。")

if __name__ == "__main__":
    create_kiro_structure()