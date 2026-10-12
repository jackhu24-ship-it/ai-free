import time
from aria_inference import PhantomInferenceEngine

# 輕量級展示用字典編碼器（可替換為 huggingface tokenizers / tiktoken）
class MiniVocabTokenizer:
    def __init__(self):
        # 預留特殊 token
        self.pad_token_id = 0
        self.bos_token_id = 1
        self.eos_token_id = 2
        self.unk_token_id = 3
        
        # 基礎詞彙表
        self.vocab = [
            "<pad>", "<s>", "</s>", "<unk>",
            "PHANTOM", "GRID", "ARIA", "TITAN", "System", "Status", "Online",
            "Latency", "is", "verified", "ASIL-D", "active", "secure", "ZDR",
            "Zero-Copy", "Engine", "Initialized", "Ready", "Running", "OK"
        ]
        self.token2id = {w: i for i, w in enumerate(self.vocab)}
        self.id2token = {i: w for i, w in enumerate(self.vocab)}

    def encode(self, text: str):
        words = text.strip().split()
        return [self.token2id.get(w, self.unk_token_id) for w in words]

    def decode(self, token_ids):
        words = []
        for tid in token_ids:
            if tid == self.eos_token_id:
                break
            # 模擬大詞表映射回基礎詞彙
            mapped_id = tid % len(self.vocab)
            words.append(self.id2token.get(mapped_id, "<unk>"))
        return " ".join(words)

def run_text_generation():
    print("=== PHANTOM GRID :: 自然語言推論 Pipeline ===")
    tokenizer = MiniVocabTokenizer()
    
    prompt_text = "PHANTOM GRID System Status"
    input_ids = tokenizer.encode(prompt_text)
    print(f"\n[Prompt 文字]: '{prompt_text}'")
    print(f"[Prompt 編碼]: {input_ids}")

    with PhantomInferenceEngine() as engine:
        engine.load_model("aria_titan_weights.bin")
        
        # 進行自回歸生成
        output_ids = engine.generate(input_ids, max_new_tokens=8, temperature=0.6)
        
        # 解碼回文字
        generated_ids = output_ids[len(input_ids):]
        generated_text = tokenizer.decode(generated_ids)
        
        print("\n" + "="*45)
        print(f"[完整生成結果]:")
        print(f"'{prompt_text} -> {generated_text}'")
        print("="*45)

if __name__ == "__main__":
    run_text_generation()