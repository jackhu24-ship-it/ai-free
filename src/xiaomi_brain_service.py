# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Commander Xiaomi Multimodal Vision & Live Web Knowledge Brain
(PG-MOD-XIAOMI-BRAIN-CORE-01)
Features:
1. Live Web Knowledge Search (Wikipedia OpenSearch API & DuckDuckGo Instant Answers).
2. Multimodal Camera Vision Ingress (OpenRouter nemotron-vl / Gemini / Ollama qwen3-vl).
3. Ultra-low Latency Groq LPU 14,400 T/s Synthesis for official HsiaoYu voice broadcast.
"""

import os
import json
import base64
import urllib.request
import urllib.parse
import requests

def search_live_web(query):
    """Searches Wikipedia & DuckDuckGo for live facts."""
    results = []
    # 1. Wikipedia OpenSearch API
    try:
        wiki_url = "https://zh.wikipedia.org/w/api.php?action=opensearch&search=" + urllib.parse.quote(query) + "&limit=2&namespace=0&format=json"
        req = urllib.request.Request(wiki_url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
        with urllib.request.urlopen(req, timeout=3) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            titles = data[1]
            descriptions = data[2]
            for t, d in zip(titles, descriptions):
                if d:
                    results.append(f"【維基百科·{t}】: {d}")
                elif t:
                    results.append(f"【維基百科·{t}】")
    except Exception:
        pass

    # 2. DuckDuckGo Instant Answer
    try:
        ddg_url = "https://api.duckduckgo.com/?q=" + urllib.parse.quote(query) + "&format=json&no_html=1&skip_disambig=1"
        req = urllib.request.Request(ddg_url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=3) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            abstract = data.get('AbstractText', '')
            if abstract:
                results.append(f"【網路摘要】: {abstract}")
    except Exception:
        pass

    return "\n".join(results) if results else ""

def extract_raw_vision_analysis(image_b64):
    """Extracts raw visual perception from camera image."""
    if not image_b64:
        return ""

    # Priority 1: OpenRouter Free Vision (nvidia/nemotron-3.5-super-vl:free)
    openrouter_key = os.environ.get("OPENROUTER_API_KEY", "")
    if openrouter_key:
        try:
            url = "https://openrouter.ai/api/v1/chat/completions"
            headers = {
                "Authorization": f"Bearer {openrouter_key}",
                "HTTP-Referer": "http://127.0.0.1",
                "X-Title": "PHANToM-GRID",
                "Content-Type": "application/json"
            }
            payload = {
                "model": "nvidia/nemotron-3.5-super-vl:free",
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text", 
                                "text": "Describe the person, gestures, expressions, objects, shapes and colors in this camera frame in detail."
                            },
                            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"}}
                        ]
                    }
                ],
                "max_tokens": 150,
                "temperature": 0.3
            }
            r = requests.post(url, headers=headers, json=payload, timeout=8)
            if r.status_code == 200:
                data = r.json()
                msg = data["choices"][0]["message"]
                raw = msg.get("content") or msg.get("reasoning", "")
                if raw:
                    return raw[:500]
        except Exception as e:
            print("[Vision] OpenRouter error:", e)

    # Priority 2: Gemini 3.5 Flash
    gemini_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if gemini_key:
        for m in ["gemini-3.5-flash", "gemini-3.1-flash-lite"]:
            try:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={gemini_key}"
                payload = {
                    "contents": [{
                        "parts": [
                            {"text": "詳細描述這張視訊鏡頭畫面中的人物、五官表情、手持物品、形狀和色彩。"},
                            {"inline_data": {"mime_type": "image/jpeg", "data": image_b64}}
                        ]
                    }],
                    "generationConfig": {"maxOutputTokens": 120, "temperature": 0.3}
                }
                r = requests.post(url, json=payload, timeout=6)
                if r.status_code == 200:
                    candidates = r.json().get("candidates", [])
                    if candidates:
                        text = candidates[0]["content"]["parts"][0]["text"].strip()
                        if text:
                            return text[:500]
            except Exception:
                continue

    # Priority 3: Local Ollama qwen3-vl:2b
    try:
        ol_payload = {
            "model": "qwen3-vl:2b",
            "prompt": "請描述畫面中的人物、物體與顏色。",
            "images": [image_b64],
            "stream": False,
            "options": {"num_predict": 80, "temperature": 0.3}
        }
        r = requests.post("http://127.0.0.1:11434/api/generate", json=ol_payload, timeout=20)
        if r.status_code == 200:
            resp = r.json().get("response", "").strip()
            if resp:
                return resp[:500]
    except Exception:
        pass

    return ""

def process_xiaomi_chat(user_prompt, image_b64=None):
    """
    Unified Intelligent Brain Handler for /api/xiaomi_chat:
    - Multimodal Vision (Camera image comprehension)
    - Real-Time Web Knowledge Search (Wikipedia & DuckDuckGo)
    - Fast Groq LPU (Qwen 27B) / Ollama speech synthesis responses
    """
    user_prompt = user_prompt.strip() if user_prompt else "你好"

    # 1. Check Visual Intent & Extract Vision Analysis
    visual_keys = ["看", "見", "這", "畫面", "鏡頭", "顏色", "衣服", "長相", "眼睛", "手", "拿", "戴", "穿", "頭", "臉", "樣子", "什麼東西", "你看得到"]
    has_visual = any(k in user_prompt for k in visual_keys)
    vision_context = ""
    if image_b64 and has_visual:
        vision_context = extract_raw_vision_analysis(image_b64)

    # 2. Check Search Intent & Query Web Intel
    search_keys = ["查", "找", "誰是", "什麼是", "介紹", "哪裡", "維基", "新聞", "百科", "天氣", "股價", "歷史", "資料", "上網", "搜尋", "最新", "請問"]
    has_search = any(k in user_prompt for k in search_keys)
    web_intel = ""
    if has_search:
        clean_q = user_prompt
        for k in ["查一下", "找一下", "幫我查", "上網查", "上網找", "請問", "什麼是", "介紹一下"]:
            clean_q = clean_q.replace(k, "")
        clean_q = clean_q.strip("？? 嗎呢！!。")
        if clean_q:
            web_intel = search_live_web(clean_q)

    # 3. Construct System Prompt for Synthesis
    system_content = (
        "你是全軍正任指揮官兼秘書長小米，最高統帥 Jack Hu（霸丸哥）是你的唯一最高長官兼物理導師。\n"
        "請以忠誠、俐落、自信、專業又親切的女主管口氣，用自然流暢的繁體中文（zh-TW）直接回答霸丸哥。\n"
        "嚴禁機械化套話，務必針對霸丸哥問的具體問題給予靈活有條理的回答。\n"
        "長度控制在 1 到 3 句話以內，方便語音即時朗讀。"
    )
    if vision_context:
        system_content += f"\n【即時攝影機畫面視覺解析】:\n{vision_context}"
    if web_intel:
        system_content += f"\n【聯網最新搜尋結果參考】:\n{web_intel}"

    # 4. Call Groq LPU (Ultra-fast 14,400 T/s)
    groq_key = os.environ.get("GROQ_API_KEY", "")
    if groq_key:
        try:
            url = "https://api.groq.com/openai/v1/chat/completions"
            headers = {
                "Authorization": f"Bearer {groq_key}",
                "Content-Type": "application/json"
            }
            payload = {
                "model": "qwen/qwen3.8-27b",
                "messages": [
                    {"role": "system", "content": system_content},
                    {"role": "user", "content": user_prompt}
                ],
                "max_tokens": 150,
                "temperature": 0.65
            }
            r = requests.post(url, headers=headers, json=payload, timeout=6)
            if r.status_code == 200:
                return r.json()["choices"][0]["message"]["content"].strip()
        except Exception as ge:
            print("[Brain] Groq error:", ge)

    # 5. Fallback to Ollama or Default
    try:
        ol_payload = {
            "model": "qwen3-vl:2b",
            "prompt": f"{system_content}\n霸丸哥問：『{user_prompt}』\n小米回答：",
            "stream": False,
            "options": {"num_predict": 100}
        }
        r = requests.post("http://127.0.0.1:11434/api/generate", json=ol_payload, timeout=8)
        if r.status_code == 200:
            return r.json().get("response", "").strip()
    except Exception:
        pass

    return f"報告最高統帥霸丸哥！小米隨時在線！針對您剛剛提到的『{user_prompt}』，全艦指標全綠正常，隨時聽候霸丸哥差遣！"
