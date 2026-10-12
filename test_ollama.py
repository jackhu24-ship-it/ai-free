import requests

def check_ollama():
    try:
        res = requests.get("http://localhost:11434/api/tags", timeout=3)
        if res.status_code == 200:
            models = [m["name"] for m in res.json().get("models", [])]
            print("🟢 Ollama 連線成功！本機現有模型：", models)
        else:
            print("🟡 Ollama 服務回應異常，狀態碼：", res.status_code)
    except Exception as e:
        print("🔴 無法連線至 Ollama 服務，請確認 Ollama 是否已在本機啟動。")

if __name__ == "__main__":
    check_ollama()