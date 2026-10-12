import sys
import time
from aria_inference import PhantomInferenceEngine
from text_pipeline import MiniVocabTokenizer

def start_terminal_chat():
    banner = """
===============================================================
  PHANTOM GRID :: ARIA-TITAN INTERACTIVE TERMINAL CLI (v1.0)
  Backend: Rust FFI Core | Security: ASIL-D / ZDR
===============================================================
輸入文字並按 Enter 與引擎對話。
輸入 'exit' 或 'quit' 安全結束並銷毀記憶體。
---------------------------------------------------------------"""
    print(banner)

    tokenizer = MiniVocabTokenizer()
    weight_file = "aria_titan_weights.bin"

    with PhantomInferenceEngine() as engine:
        print(f"[*] 載入權重配置: {weight_file} ...")
        engine.load_model(weight_file)
        print("[+] 引擎初始化就緒！請開始輸入：\n")

        while True:
            try:
                user_input = input("User >> ").strip()
                if not user_input:
                    continue
                if user_input.lower() in ["exit", "quit", "q"]:
                    print("\n[*] 正在退出並執行 ZDR 物理覆寫銷毀...")
                    break

                # 1. 文字編碼為 Token IDs
                prompt_ids = tokenizer.encode(user_input)
                
                # 2. 執行自回歸生成
                t0 = time.perf_counter()
                out_ids = engine.generate(prompt_ids, max_new_tokens=10, temperature=0.6)
                latency = (time.perf_counter() - t0) * 1000

                # 3. 解碼生成內容
                gen_ids = out_ids[len(prompt_ids):]
                reply_text = tokenizer.decode(gen_ids)

                print(f"Aria >> {reply_text}  ({latency:.1f}ms)\n")

            except KeyboardInterrupt:
                print("\n[*] 收到中斷信號，正在退出...")
                break
            except Exception as e:
                print(f"[!] 發生異常: {e}\n")

    print("[*] 終端已安全關閉。")

if __name__ == "__main__":
    start_terminal_chat()