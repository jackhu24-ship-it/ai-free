# -*- coding: utf-8 -*-
"""OpenAI-compatible LLM adapter: oMLX (Mac) first, Ollama fallback."""
import time
import requests

DEFAULT_ENDPOINTS = [
    {"name": "omlx", "base_url": "http://127.0.0.1:8000/v1"},
    {"name": "ollama_fallback", "base_url": "http://127.0.0.1:11434/v1"},
]


def probe_endpoint(base_url: str, timeout: float = 2.0) -> dict:
    t0 = time.perf_counter()
    try:
        r = requests.get(base_url.rstrip("/") + "/models", timeout=timeout)
        ok = r.status_code == 200
        models = [m.get("id") for m in r.json().get("data", [])][:12] if ok else []
    except Exception as exc:
        return {"reachable": False, "error": type(exc).__name__, "models": []}
    return {"reachable": ok, "latency_ms": round((time.perf_counter() - t0) * 1000, 2), "models": models}


def probe_chain(endpoints=None, timeout: float = 2.0) -> dict:
    chain = endpoints or DEFAULT_ENDPOINTS
    results = []
    chosen = None
    for ep in chain:
        info = probe_endpoint(ep["base_url"], timeout=timeout)
        info["name"] = ep["name"]
        info["base_url"] = ep["base_url"]
        results.append(info)
        if info["reachable"] and chosen is None:
            chosen = info
    return {"chosen": chosen, "probed": results}


def complete(prompt: str, model: str = "qwen2.5:3b", base_url: str = None,
             timeout: float = 90, max_tokens: int = 96, temperature: float = 0.2) -> dict:
    chain = probe_chain(timeout=2.0) if not base_url else {"chosen": {"base_url": base_url, "name": "explicit"}}
    target = chain.get("chosen")
    if not target:
        raise RuntimeError("no live OpenAI-compatible endpoint (oMLX 8000 / Ollama 11434)")
    url = target["base_url"].rstrip("/") + "/chat/completions"
    t0 = time.perf_counter()
    resp = requests.post(url, json={
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
        "max_tokens": max_tokens,
        "temperature": temperature,
    }, timeout=timeout)
    resp.raise_for_status()
    data = resp.json()
    elapsed = round((time.perf_counter() - t0) * 1000, 2)
    text = (data.get("choices") or [{}])[0].get("message", {}).get("content", "")
    return {
        "endpoint": target["name"],
        "base_url": target["base_url"],
        "model": data.get("model", model),
        "text": text.strip(),
        "tokens": (data.get("usage") or {}).get("total_tokens"),
        "latency_ms": elapsed,
    }
