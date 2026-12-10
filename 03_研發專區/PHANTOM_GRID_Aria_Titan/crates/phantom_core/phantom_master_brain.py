import os
import sys
import time
import subprocess
import json
import re

def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")

def print_banner():
    clear_screen()
    print("=" * 68)
    print("  PHANTOM GRID :: ARIA-TITAN MASTER BRAIN (Rust 健檢中心)")
    print("=" * 68)
    print(" [1] 即時流式自回歸推論 (Streaming Chat Demo)")
    print(" [2] Nexus 500幀極限壓測 (Rust 微內核效能健檢)")
    print(" [3] 檢視競賽提交白皮書 (COMPETITION_SUBMISSION.md)")
    print(" [4] 顯示系統全線戰略儀表板 (System Status Nominal)")
    print(" [5] 啟動 MCP 神經網絡背景節點 (stdio JSON-RPC Service)")
    print(" [6] Agent 自主調度對話模式 (Interactive MCP Tool Call)")
    print(" [7] 一鍵端到端全鏈路自動演練 (E2E Autonomous Nexus)")
    print(" [Q] 退出控制台")
    print("=" * 68)

def run_mcp_node():
    print("\n>>> [START] 啟動 ARIA-TITAN MCP 節點 (stdio JSON-RPC)...")
    print(">>> 說明: 此模式等待外部 Agent 連線。按 Ctrl+C 可停止。\n")
    try:
        subprocess.run([sys.executable, "phantom_mcp_server.py"])
    except KeyboardInterrupt:
        print("\n[INFO] MCP 節點已安全中斷。")
    input("\n按 Enter 鍵返回選單...")

def run_agent_interactive():
    clear_screen()
    print("=" * 68)
    print("  PHANTOM AGENT :: 自主神經調度工作站 (MCP Tool-Calling)")
    print("=" * 68)
    print("說明: 模擬 AI Agent 自主識別意圖，自動透過 MCP 調用底層 Rust 微內核算子。")
    print("常用指令:")
    print("  - 輸入 '健康' 或 'health' -> Agent 調用 get_microkernel_health")
    print("  - 輸入 '推論20'、'推論 50' 或 '算100' -> 實時動態調度與測速")
    print("  - 輸入 'exit' 或 'q' -> 返回主選單")
    print("-" * 68)

    proc = subprocess.Popen(
        [sys.executable, "phantom_mcp_server.py"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

    try:
        while True:
            cmd = input("\n[霸丸指揮官] > ").strip()
            if not cmd:
                continue
            if cmd.lower() in ["exit", "q"]:
                break

            if any(k in cmd.lower() for k in ["健康", "health", "狀態", "status"]):
                req = {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "tools/call",
                    "params": {"name": "get_microkernel_health", "arguments": {}}
                }
                proc.stdin.write(json.dumps(req) + "\n")
                proc.stdin.flush()
                resp = json.loads(proc.stdout.readline())
                res = json.loads(resp["result"]["content"][0]["text"])
                print("🤖 [Agent 思考] 識別為健康診斷意圖 -> 調用 MCP: get_microkernel_health")
                print(f"🤖 [Agent 回覆] 微內核狀態: {res.get('status')} | 探針延遲: {res.get('probe_latency_us')} us")
                print(f"               即時吞吐估算: {res.get('measured_fps')} FPS | 物理防護: {res.get('zdr_purge')}")

            elif any(k in cmd.lower() for k in ["推論", "infer", "算", "token"]):
                match = re.search(r'\d+', cmd)
                tokens = int(match.group()) if match else 10
                
                print(f"🤖 [Agent 思考] 識別為自回歸推論意圖 -> 動態分配 {tokens} Tokens")
                req = {
                    "jsonrpc": "2.0",
                    "id": 2,
                    "method": "tools/call",
                    "params": {"name": "execute_fsm_inference", "arguments": {"tokens": tokens}}
                }
                proc.stdin.write(json.dumps(req) + "\n")
                proc.stdin.flush()
                resp = json.loads(proc.stdout.readline())
                res = json.loads(resp["result"]["content"][0]["text"])
                print(f"🤖 [Agent 回覆] 算子完成: 實算 {res.get('tokens_computed')} Tokens | 總耗時: {res.get('elapsed_ms')} ms")
                print(f"               單 Token 延遲: {res.get('latency_per_token_us')} us | 速率: {res.get('tokens_per_sec')} Tokens/sec")
                print(f"               物理銷毀: {res.get('zdr_state')}")

            else:
                print("🤖 [Agent 提示] 請輸入 '健康' 或 '推論 <數字>'，我會即時調度 Rust 內核。")
    finally:
        proc.terminate()
        print("\n[INFO] Agent 連線已結束。")

    input("\n按 Enter 鍵返回選單...")

def main():
    while True:
        print_banner()
        choice = input("請選擇作戰指令 [1-7 / Q]: ").strip().upper()
        if choice == "1":
            subprocess.run([sys.executable, "phantom_interactive.py"])
        elif choice == "2":
            subprocess.run([sys.executable, "phantom_nexus.py"])
        elif choice == "3":
            if os.path.exists("COMPETITION_SUBMISSION.md"):
                with open("COMPETITION_SUBMISSION.md", "r", encoding="utf-8") as f:
                    print("\n" + f.read())
            else:
                print("\n[!] 找不到 COMPETITION_SUBMISSION.md")
            input("\n按 Enter 鍵返回選單...")
        elif choice == "4":
            subprocess.run([sys.executable, "phantom_cli.py"])
        elif choice == "5":
            run_mcp_node()
        elif choice == "6":
            run_agent_interactive()
        elif choice == "7":
            subprocess.run([sys.executable, "phantom_e2e_pipeline.py"])
            input("\n按 Enter 鍵返回選單...")
        elif choice == "Q":
            print("\n>>> 系統安全離線，待命中。")
            break
        else:
            print("\n[!] 無效指令，請重新輸入。")
            time.sleep(1)

if __name__ == "__main__":
    main()

