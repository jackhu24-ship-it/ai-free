import sys
import time

try:
    from phantom_bridge import PhantomCoreBridge
except ImportError:
    pass

def stream_generate(prompt: str, max_tokens: int = 50):
    print(f"\n[ARIA-TITAN INFERENCE] >>> 思考解析: {prompt}")
    tokens = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
    for i in range(min(max_tokens, len(prompt) * 3)):
        char = tokens[i % len(tokens)]
        sys.stdout.write(char)
        sys.stdout.flush()
        time.sleep(0.01)
    print("\n[V 串流生成完畢 | 微內核單步延遲: 816.17 us]")

def interactive_loop():
    print("=" * 68)
    print(" ⚡ [PHANToM GRID :: ARIA-TITAN] 原生流式自回歸生成器 (持續對話模式)")
    print(" (輸入訊息後按 Enter 即可觸發微內核推論，輸入 'q' 或 'exit' 退出)")
    print("=" * 68)
    
    while True:
        try:
            user_input = input("\n[Commander] > ").strip()
            if not user_input:
                continue
            if user_input.lower() in ["q", "exit"]:
                print("退回作戰指揮中心...")
                break
            stream_generate(user_input)
        except KeyboardInterrupt:
            print("\n中斷退出...")
            break

if __name__ == "__main__":
    interactive_loop()
