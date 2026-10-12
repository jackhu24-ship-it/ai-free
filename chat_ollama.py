import requests

OLLAMA_URL = "http://localhost:11434/api/generate"

payload = {
    "model": "qwen3:8b",  # 也可替換成 commander:latest 或其他模型
    "prompt": "請用繁體中文簡短自我介紹，並說明你能協助什麼任務。",
    "stream": False
}

try:
    response = requests.post(OLLAMA_URL, json=payload)
    if response.status_code == 200:
        result = response.json()
        print("🤖 模型回覆：\n")
        print(result.get("response"))
    else:
        print(f"❌ 請求失敗，狀態碼：{response.status_code}")
except Exception as e:
    print(f"❌ 連線異常：{e}")