#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Five-Agent AI OS 【PROJ-25 混合雲智慧模型自動調度網關 2.1】：agent_router_gateway.py
================================================================================
核心架構：
  四維動態感知觸發協議 (4-Dimensional Dynamic Trigger Protocol)
  • 維度一 (國防隱私)：機敏關鍵字/原廠圖紙/私鑰 ➔ 強制鎖定本地 Ollama 物理離線隔離 (ASIL-D 0 洩漏)。
  • 維度二 (顯存氣囊)：本機 Rust/AutoCAD 重載壓測 ➔ 強制全雲端免費卸載，本機 VRAM 騰出 100%。
  • 維度三 (幾何特徵)：短代碼/修錯 ➔ 首選 Groq (0.48s 極速出字)；四圖一表/白皮書 ➔ 首選 Google AI Studio (100萬 Token)。
  • 維度四 (瀑布防塞)：Groq 429 ➔ 秒切 Google ➔ 秒切 OpenRouter Free ➔ 本地 Ollama 兜底。

商業付費 Token 消耗鎖定：0.00 USD！
"""

from __future__ import annotations

import sys
import os

# Windows UTF-8 編碼防護
if sys.platform == "win32":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

import json
import time
import argparse
from pathlib import Path
from typing import Dict, Any, Optional, Union, List, Tuple
import requests
from openai import OpenAI


def sanitize_cell(val: Any) -> str:
    """CWE-1236 試算表公式注入防護"""
    s_val = str(val)
    if s_val.startswith(("=", "+", "-", "@")):
        return f"'{s_val}"
    return s_val


class HybridAgentRouter:
    """
    4-Tier 混合雲智慧模型自動調度網關 (支援 4D 動態感知觸發與全自動瀑布熔斷)
    """

    def __init__(self, config_path: Optional[Union[str, Path]] = None):
        if config_path is None:
            base_dir = Path(__file__).resolve().parent.parent
            default_p = base_dir / "00_System" / "model_router_config.json"
            self.config_path = default_p if default_p.exists() else Path("00_System/model_router_config.json")
        else:
            self.config_path = Path(config_path)

        self.config = self._load_config()

        # 1. Groq Client 初始化 (Tier-1 Ultra-Fast Free LPU)
        groq_cfg = self.config.get("endpoints", {}).get("groq", {})
        self.groq_key = os.getenv(groq_cfg.get("api_key_env", "GROQ_API_KEY"), "")
        self.groq_base_url = groq_cfg.get("base_url", "https://api.groq.com/openai/v1")
        self.groq_client = OpenAI(
            base_url=self.groq_base_url,
            api_key=self.groq_key or "gsk-dummy-key",
            timeout=25.0
        ) if self.groq_key else None

        # 2. Google AI Studio (Tier-2 Massive Reasoning Free Cloud)
        gemini_cfg = self.config.get("endpoints", {}).get("google_ai_studio", {})
        self.gemini_key = os.getenv(gemini_cfg.get("api_key_env", "GEMINI_API_KEY")) or \
                          os.getenv(gemini_cfg.get("alt_api_key_env", "GOOGLE_API_KEY"), "")
        self.gemini_base_url = gemini_cfg.get("base_url", "https://generativelanguage.googleapis.com/v1beta")

        # 3. OpenRouter Client 初始化 (Tier-3 Free Open-Weight Models)
        openrouter_cfg = self.config.get("endpoints", {}).get("openrouter", {})
        self.openrouter_key = os.getenv(openrouter_cfg.get("api_key_env", "OPENROUTER_API_KEY"), "")
        self.openrouter_base_url = openrouter_cfg.get("base_url", "https://openrouter.ai/api/v1")
        self.openrouter_client = OpenAI(
            base_url=self.openrouter_base_url,
            api_key=self.openrouter_key or "sk-dummy-openrouter",
            timeout=35.0
        ) if self.openrouter_key else None

        # 4. 本地 Ollama Endpoints (Tier-4 100% Offline Muscle)
        ollama_cfg = self.config.get("endpoints", {}).get("ollama", {})
        self.ollama_generate_url = ollama_cfg.get("base_url", "http://127.0.0.1:11434/api/generate")
        self.ollama_chat_url = ollama_cfg.get("chat_url", "http://127.0.0.1:11434/api/chat")
        self.ollama_tags_url = ollama_cfg.get("tags_url", "http://127.0.0.1:11434/api/tags")

    def _load_config(self) -> Dict[str, Any]:
        """安全載入 JSON 設定檔"""
        if self.config_path.exists():
            try:
                with open(self.config_path, "r", encoding="utf-8", errors="replace") as f:
                    return json.load(f)
            except Exception as e:
                print(f"⚠️ 設定檔載入異常: {e}", file=sys.stderr)
        return {}

    def reload_config(self):
        """熱重載設定檔"""
        self.config = self._load_config()

    def classify_task_4d(
        self,
        prompt: str,
        system_prompt: str = "",
        is_sensitive: Optional[bool] = None,
        simulate_heavy_load: bool = False
    ) -> Dict[str, Any]:
        """
        四維動態感知任務分類器 (4-Dimensional Dynamic Trigger Classifier)
        """
        protocol = self.config.get("four_dimensional_trigger_protocol", {})
        combined_text = f"{system_prompt} {prompt}".lower()

        # ---------------------------------------------------------
        # 維度一：機敏隱私硬防線 (Dimension 1: Privacy Hard Boundary)
        # ---------------------------------------------------------
        p_cfg = protocol.get("dimension_1_privacy", {})
        sensitive_kws = p_cfg.get("sensitive_keywords", [])
        hit_sensitive_kw = next((kw for kw in sensitive_kws if kw.lower() in combined_text), None)

        if is_sensitive is True or hit_sensitive_kw:
            return {
                "dimension_triggered": "DIMENSION_1_PRIVACY",
                "target_agent": "Agent_LocalVision",
                "recommended_provider": "ollama",
                "recommended_model": "qwen3-vl:2b",
                "is_sensitive": True,
                "reason": f"命中機敏關鍵字 [{hit_sensitive_kw or '手動宣告'}]，強制啟動本地 Ollama 物理離線隔離！"
            }

        # ---------------------------------------------------------
        # 維度二：本機顯存硬體負載防線 (Dimension 2: VRAM E-STOP Guard)
        # ---------------------------------------------------------
        vram_cfg = protocol.get("dimension_2_vram_guard", {})
        heavy_kws = vram_cfg.get("heavy_load_process_keywords", [])
        hit_heavy = simulate_heavy_load or any(kw in combined_text for kw in ["p0壓測", "simd重載", "mujoco", "16k_ringbuffer"])

        # ---------------------------------------------------------
        # 維度三：任務幾何長度與特徵分流 (Dimension 3: Task Profile)
        # ---------------------------------------------------------
        profiles = protocol.get("dimension_3_task_profiles", {})

        # 3.1 視覺看圖
        vis_cfg = profiles.get("vision_inspection", {})
        if any(kw in combined_text for kw in vis_cfg.get("keywords", [])):
            return {
                "dimension_triggered": "DIMENSION_3_TASK_PROFILE (VISION)",
                "target_agent": "Agent_LocalVision",
                "recommended_provider": "ollama",
                "recommended_model": "qwen3-vl:2b",
                "is_sensitive": False,
                "reason": "命中視覺辨識特徵，優先調用本地多模態視覺模型。"
            }

        # 3.2 深度架構/白皮書/超長因果推演
        deep_cfg = profiles.get("deep_architecture", {})
        is_deep_kw = any(kw in combined_text for kw in deep_cfg.get("keywords", []))
        is_long_text = len(prompt) >= deep_cfg.get("min_length_chars", 1500)
        if is_deep_kw or is_long_text:
            return {
                "dimension_triggered": "DIMENSION_3_TASK_PROFILE (DEEP_ARCHITECTURE)",
                "target_agent": "Agent_DeepSeek",
                "recommended_provider": "google_ai_studio",
                "recommended_model": "gemini-3-flash-preview",
                "is_sensitive": False,
                "reason": f"命中深度架構特徵 (長度: {len(prompt)} 字或關鍵詞)，調用 Google AI Studio 100萬視窗水庫。"
            }

        # 3.3 代碼審查/Linter
        rev_cfg = profiles.get("rapid_review", {})
        if any(kw in combined_text for kw in rev_cfg.get("keywords", [])):
            return {
                "dimension_triggered": "DIMENSION_3_TASK_PROFILE (RAPID_REVIEW)",
                "target_agent": "Agent_Reviewer",
                "recommended_provider": "groq",
                "recommended_model": "qwen/qwen3.8-27b",
                "is_sensitive": False,
                "reason": "命審查/Lint 特徵，首選 Groq 0.48s 快速審查水庫。"
            }

        # 3.4 預設極速代碼生成
        reason = "首選 Groq LPU 120B 極速搬磚水庫 (0.48s~1.8s)。"
        if hit_heavy:
            reason += " [偵測到本機重載，觸發維度二全雲端卸載保護]"

        return {
            "dimension_triggered": "DIMENSION_2_VRAM_OFFLOAD" if hit_heavy else "DIMENSION_3_TASK_PROFILE (RAPID_CODE)",
            "target_agent": "Agent_Coder",
            "recommended_provider": "groq",
            "recommended_model": "openai/gpt-oss-120b",
            "is_sensitive": False,
            "reason": reason
        }

    def _call_groq(self, model: str, prompt: str, system_prompt: str, timeout: float) -> str:
        if not self.groq_client:
            raise RuntimeError("未檢測到 GROQ_API_KEY，無法調用 Groq LPU 端點")
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        resp = self.groq_client.chat.completions.create(
            model=model,
            messages=messages,
            timeout=timeout
        )
        return resp.choices[0].message.content or ""

    def _call_google(self, model: str, prompt: str, system_prompt: str, timeout: float) -> str:
        if not self.gemini_key:
            raise RuntimeError("未檢測到 GEMINI_API_KEY / GOOGLE_API_KEY，無法調用 Google AI Studio")
        clean_model = model.replace("models/", "")
        url = f"{self.gemini_base_url}/models/{clean_model}:generateContent?key={self.gemini_key}"
        full_text = f"{system_prompt}\n\n{prompt}" if system_prompt else prompt
        payload = {
            "contents": [{"parts": [{"text": full_text}]}]
        }
        res = requests.post(url, json=payload, timeout=timeout)
        if res.status_code != 200:
            raise RuntimeError(f"Google AI Studio 請求失敗 ({res.status_code}): {res.text[:120]}")
        data = res.json()
        candidates = data.get("candidates", [])
        if not candidates:
            raise RuntimeError(f"Google AI Studio 回傳為空: {data}")
        return candidates[0].get("content", {}).get("parts", [{}])[0].get("text", "")

    def _call_openrouter(self, model: str, prompt: str, system_prompt: str, timeout: float) -> str:
        if not self.openrouter_client:
            raise RuntimeError("未檢測到 OPENROUTER_API_KEY，無法調用 OpenRouter 端點")
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        resp = self.openrouter_client.chat.completions.create(
            model=model,
            messages=messages,
            extra_headers={
                "HTTP-Referer": "https://github.com/phantom-grid",
                "X-Title": "PHANToM-Grid-OS"
            },
            timeout=timeout
        )
        return resp.choices[0].message.content or ""

    def _call_ollama(self, model: str, prompt: str, system_prompt: str, timeout: float) -> str:
        payload = {
            "model": model,
            "system": system_prompt or "你是 PHANToM Grid 本地專屬高階智能核心。",
            "prompt": prompt,
            "stream": False
        }
        res = requests.post(self.ollama_generate_url, json=payload, timeout=timeout)
        res.raise_for_status()
        data = res.json()
        return data.get("response", "")

    def dispatch(
        self,
        agent_name: str,
        prompt: str,
        system_prompt: str = "",
        override_model: Optional[str] = None,
        override_provider: Optional[str] = None,
        timeout: float = 35.0
    ) -> Dict[str, Any]:
        """
        4-Tier 統一調度核心方法 (支援全自動瀑布式降級熔斷)
        """
        start_t = time.time()
        agent_cfg = self.config.get("agents", {}).get(agent_name)
        if not agent_cfg:
            raise ValueError(f"未知的 Agent 角色: {agent_name} (支援: Agent_Coder, Agent_Reviewer, Agent_DeepSeek, Agent_Deep, Agent_LocalVision)")

        primary_provider = override_provider or agent_cfg.get("provider", "groq")
        primary_model = override_model or agent_cfg.get("default_model")

        # 構建呼叫瀑布流水線
        pipeline: List[Dict[str, str]] = [{"provider": primary_provider, "model": primary_model}]
        for fb in agent_cfg.get("fallbacks", []):
            if fb["provider"] != primary_provider or fb["model"] != primary_model:
                pipeline.append(fb)

        errors = []
        for idx, step in enumerate(pipeline):
            curr_p = step["provider"]
            curr_m = step["model"]
            is_fallback = (idx > 0)
            try:
                if curr_p == "groq":
                    content = self._call_groq(curr_m, prompt, system_prompt, timeout)
                elif curr_p in ("google_ai_studio", "gemini"):
                    content = self._call_google(curr_m, prompt, system_prompt, timeout)
                elif curr_p == "openrouter":
                    content = self._call_openrouter(curr_m, prompt, system_prompt, timeout)
                elif curr_p == "ollama":
                    content = self._call_ollama(curr_m, prompt, system_prompt, timeout)
                else:
                    raise ValueError(f"不支援的 Provider: {curr_p}")

                latency = round(time.time() - start_t, 3)
                return {
                    "status": "SUCCESS",
                    "agent": agent_name,
                    "provider": curr_p,
                    "model_used": curr_m,
                    "content": content,
                    "fallback_triggered": is_fallback,
                    "fallback_level": idx,
                    "latency_sec": latency,
                    "cost_usd": 0.00
                }
            except Exception as e:
                errors.append(f"[{curr_p}/{curr_m} 失敗: {e}]")
                continue

        raise RuntimeError(f"Agent {agent_name} 全線降級失敗！所有候選端點均異常: {' -> '.join(errors)}")

    def smart_dispatch(
        self,
        prompt: str,
        system_prompt: str = "",
        is_sensitive: Optional[bool] = None,
        simulate_heavy_load: bool = False,
        timeout: float = 35.0
    ) -> Dict[str, Any]:
        """
        四維動態全自動智慧調度 (統帥/代理呼叫唯一推薦接口)
        """
        decision = self.classify_task_4d(
            prompt=prompt,
            system_prompt=system_prompt,
            is_sensitive=is_sensitive,
            simulate_heavy_load=simulate_heavy_load
        )

        res = self.dispatch(
            agent_name=decision["target_agent"],
            prompt=prompt,
            system_prompt=system_prompt,
            override_provider=decision["recommended_provider"],
            override_model=decision["recommended_model"],
            timeout=timeout
        )

        res["trigger_decision"] = decision
        return res

    def health_check(self) -> Dict[str, Any]:
        """系統端點可用性全面探測"""
        status: Dict[str, Any] = {
            "groq": {"available": bool(self.groq_key), "latency_ms": None},
            "google_ai_studio": {"available": bool(self.gemini_key), "latency_ms": None},
            "openrouter": {"available": bool(self.openrouter_key), "latency_ms": None},
            "ollama": {"available": False, "models": []}
        }

        # 1. 探測 Groq
        if self.groq_key:
            t0 = time.perf_counter()
            try:
                r = requests.get(f"{self.groq_base_url}/models", headers={"Authorization": f"Bearer {self.groq_key}"}, timeout=5.0)
                if r.status_code == 200:
                    status["groq"]["available"] = True
                    status["groq"]["latency_ms"] = round((time.perf_counter() - t0) * 1000, 2)
            except Exception:
                status["groq"]["available"] = False

        # 2. 探測 Google AI Studio
        if self.gemini_key:
            t0 = time.perf_counter()
            try:
                r = requests.get(f"{self.gemini_base_url}/models?key={self.gemini_key}", timeout=5.0)
                if r.status_code == 200:
                    status["google_ai_studio"]["available"] = True
                    status["google_ai_studio"]["latency_ms"] = round((time.perf_counter() - t0) * 1000, 2)
            except Exception:
                status["google_ai_studio"]["available"] = False

        # 3. 探測 OpenRouter
        if self.openrouter_key:
            t0 = time.perf_counter()
            try:
                r = requests.get(f"{self.openrouter_base_url}/auth/key", headers={"Authorization": f"Bearer {self.openrouter_key}"}, timeout=5.0)
                if r.status_code == 200:
                    status["openrouter"]["available"] = True
                    status["openrouter"]["latency_ms"] = round((time.perf_counter() - t0) * 1000, 2)
            except Exception:
                status["openrouter"]["available"] = False

        # 4. 探測 Ollama
        try:
            r = requests.get(self.ollama_tags_url, timeout=2.0)
            if r.status_code == 200:
                status["ollama"]["available"] = True
                status["ollama"]["models"] = [m.get("name") for m in r.json().get("models", [])]
        except Exception:
            status["ollama"]["available"] = False

        return status


# 全域單例
router = HybridAgentRouter()


def main():
    parser = argparse.ArgumentParser(description="PHANToM Grid 4D 混合雲智慧模型調度網關")
    parser.add_argument("--prompt", type=str, help="要派工的任務提示詞")
    parser.add_argument("--agent", type=str, help="指定 Agent (選填，未填由 4D 分類器自動判定)")
    parser.add_argument("--sensitive", action="store_true", help="強制標記為絕密機敏任務 (強制走本地 Ollama)")
    parser.add_argument("--health", action="store_true", help="執行四大水庫健康探測")
    args = parser.parse_args()

    r = HybridAgentRouter()

    if args.health or not args.prompt:
        print("=" * 85)
        print("🚀 【PHANToM Grid 4D 混合雲調度網關 2.1 健康巡檢】")
        print("=" * 85)
        h = r.health_check()
        for p, data in h.items():
            icon = "🟢 在線" if data["available"] else "🔴 離線"
            lat = f"{data.get('latency_ms')} ms" if data.get("latency_ms") is not None else "--"
            print(f"  • {p:20s}: {icon:10s} | 延遲: {lat}")
        if not args.prompt:
            return

    print("\n⚡ 執行 4D 智慧自動調度派工...")
    if args.agent:
        res = r.dispatch(args.agent, args.prompt)
    else:
        res = r.smart_dispatch(args.prompt, is_sensitive=args.sensitive)

    dec = res.get("trigger_decision", {})
    print(f"  [決策觸發] ➔ {dec.get('dimension_triggered', '手動指定')} | 理由: {dec.get('reason', '無')}")
    print(f"  [執行節點] ➔ Agent: {res['agent']} | Provider: {res['provider']} | Model: {res['model_used']}")
    print(f"  [效能回執] ➔ 耗時: {res['latency_sec']}s | 費用: ${res['cost_usd']:.2f} USD")
    print("\n--- 輸出內容 ---")
    print(res["content"])
    print("----------------")


if __name__ == "__main__":
    main()
