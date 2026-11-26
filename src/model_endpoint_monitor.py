#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Five-Agent AI OS 【PROJ-25 混合雲模型端點可用率與延遲探測監控腳本 2.0】：model_endpoint_monitor.py
========================================================================================
職責：
  定期與即時探測四大端點 (Groq LPU, Google AI Studio, OpenRouter Free, 本地 Ollama) 之可用性與延遲 SLA (Heartbeat & Latency SLA)
  支援單次快速探測、常駐 Daemon 輪詢模式，並與 HybridAgentRouter 深度整合實現主動預先降級。
"""

from __future__ import annotations

import os
import sys

# 設定 Windows 終端與日誌編碼安全
if sys.platform.startswith("win"):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

import json
import time
import logging
import argparse
from typing import Dict, Any, List, Optional
import urllib.request
import urllib.error
from pathlib import Path

# 路徑與日誌配置
BASE_DIR = Path(__file__).resolve().parent.parent
LOG_DIR = BASE_DIR / "01_Memory"
LOG_DIR.mkdir(parents=True, exist_ok=True)
LOG_FILE = LOG_DIR / "health_monitor.log"
CONFIG_PATH = BASE_DIR / "00_System" / "model_router_config.json"

# 設定 Logger
logger = logging.getLogger("EndpointMonitor")
logger.setLevel(logging.INFO)
if not logger.handlers:
    file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    file_handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(message)s"))
    stream_handler = logging.StreamHandler(sys.stdout)
    stream_handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(message)s"))
    logger.addHandler(file_handler)
    logger.addHandler(stream_handler)


def sanitize_cell(val: Any) -> str:
    """CWE-1236 試算表公式注入防護"""
    s_val = str(val)
    if s_val.startswith(("=", "+", "-", "@")):
        return f"'{s_val}"
    return s_val


class EndpointMonitor:
    """
    PROJ-25 4-Tier 模型端點可用性與 SLA 延遲探測監控器
    """

    def __init__(self, config_path: Optional[Path] = None):
        self.config_path = config_path or CONFIG_PATH
        self.config = self._load_config()
        self.failure_counters: Dict[str, int] = {}

    def _load_config(self) -> Dict[str, Any]:
        """安全載入系統設定檔"""
        if not self.config_path.exists():
            return {}
        try:
            with open(self.config_path, "r", encoding="utf-8", errors="replace") as f:
                return json.load(f)
        except Exception as e:
            logger.warning(f"⚠️ 設定檔載入異常: {e}")
            return {}

    def probe_groq(self, timeout: float = 5.0) -> Dict[str, Any]:
        """探測 Groq LPU API 端點"""
        groq_cfg = self.config.get("endpoints", {}).get("groq", {})
        base_url = groq_cfg.get("base_url", "https://api.groq.com/openai/v1").rstrip("/")
        api_key = os.getenv(groq_cfg.get("api_key_env", "GROQ_API_KEY"), "")
        if not api_key:
            return {"name": "Groq LPU (Tier-1)", "status": "UNCONFIGURED", "http_code": None, "latency_ms": 0.0, "error": "MISSING_KEY"}

        target_url = f"{base_url}/models"
        headers = {"User-Agent": "AI-OS-Monitor/2.0", "Authorization": f"Bearer {api_key}"}
        start_t = time.perf_counter()
        try:
            req = urllib.request.Request(target_url, headers=headers)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                lat = round((time.perf_counter() - start_t) * 1000, 2)
                return {"name": "Groq LPU (Tier-1)", "status": "HEALTHY", "http_code": resp.status, "latency_ms": lat, "error": None}
        except Exception as e:
            lat = round((time.perf_counter() - start_t) * 1000, 2)
            return {"name": "Groq LPU (Tier-1)", "status": "UNAVAILABLE", "http_code": None, "latency_ms": lat, "error": str(e)}

    def probe_google(self, timeout: float = 5.0) -> Dict[str, Any]:
        """探測 Google AI Studio API 端點"""
        gemini_cfg = self.config.get("endpoints", {}).get("google_ai_studio", {})
        base_url = gemini_cfg.get("base_url", "https://generativelanguage.googleapis.com/v1beta").rstrip("/")
        api_key = os.getenv(gemini_cfg.get("api_key_env", "GEMINI_API_KEY")) or \
                  os.getenv(gemini_cfg.get("alt_api_key_env", "GOOGLE_API_KEY"), "")
        if not api_key:
            return {"name": "Google AI Studio (Tier-2)", "status": "UNCONFIGURED", "http_code": None, "latency_ms": 0.0, "error": "MISSING_KEY"}

        target_url = f"{base_url}/models?key={api_key}"
        headers = {"User-Agent": "AI-OS-Monitor/2.0"}
        start_t = time.perf_counter()
        try:
            req = urllib.request.Request(target_url, headers=headers)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                lat = round((time.perf_counter() - start_t) * 1000, 2)
                return {"name": "Google AI Studio (Tier-2)", "status": "HEALTHY", "http_code": resp.status, "latency_ms": lat, "error": None}
        except Exception as e:
            lat = round((time.perf_counter() - start_t) * 1000, 2)
            return {"name": "Google AI Studio (Tier-2)", "status": "UNAVAILABLE", "http_code": None, "latency_ms": lat, "error": str(e)}

    def probe_openrouter(self, timeout: float = 6.0) -> Dict[str, Any]:
        """探測雲端 OpenRouter API 端點可用性"""
        openrouter_cfg = self.config.get("endpoints", {}).get("openrouter", {})
        base_url = openrouter_cfg.get("base_url", "https://openrouter.ai/api/v1").rstrip("/")
        api_key = os.getenv(openrouter_cfg.get("api_key_env", "OPENROUTER_API_KEY"), "")
        if not api_key:
            return {"name": "Cloud OpenRouter (Tier-3)", "status": "UNCONFIGURED", "http_code": None, "latency_ms": 0.0, "error": "MISSING_KEY"}

        target_url = f"{base_url}/auth/key"
        headers = {"User-Agent": "AI-OS-Monitor/2.0", "Authorization": f"Bearer {api_key}"}
        start_t = time.perf_counter()
        try:
            req = urllib.request.Request(target_url, headers=headers)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                lat = round((time.perf_counter() - start_t) * 1000, 2)
                return {"name": "Cloud OpenRouter (Tier-3)", "status": "HEALTHY", "http_code": resp.status, "latency_ms": lat, "error": None}
        except Exception as e:
            lat = round((time.perf_counter() - start_t) * 1000, 2)
            return {"name": "Cloud OpenRouter (Tier-3)", "status": "UNAVAILABLE", "http_code": None, "latency_ms": lat, "error": str(e)}

    def probe_ollama(self, timeout: float = 3.0) -> Dict[str, Any]:
        """探測本地 Ollama 服務狀態與模型清單"""
        ollama_cfg = self.config.get("endpoints", {}).get("ollama", {})
        clean_url = ollama_cfg.get("tags_url", "http://127.0.0.1:11434/api/tags")
        start_t = time.perf_counter()
        try:
            req = urllib.request.Request(clean_url, headers={"User-Agent": "AI-OS-Monitor/2.0"})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                lat = round((time.perf_counter() - start_t) * 1000, 2)
                data = json.loads(resp.read().decode("utf-8"))
                model_count = len(data.get("models", []))
                return {
                    "name": "Local Ollama (Tier-4)",
                    "status": "HEALTHY",
                    "http_code": 200,
                    "latency_ms": lat,
                    "models_loaded": model_count,
                    "error": None
                }
        except Exception as e:
            lat = round((time.perf_counter() - start_t) * 1000, 2)
            return {
                "name": "Local Ollama (Tier-4)",
                "status": "UNAVAILABLE",
                "http_code": None,
                "latency_ms": lat,
                "models_loaded": 0,
                "error": str(e)
            }

    def evaluate_sla(self, latency_ms: float) -> str:
        """SLA 延遲等級三色評定"""
        if latency_ms < 500:
            return "🟢 極速 (<500ms)"
        elif latency_ms < 1500:
            return "🟡 正常 (500~1500ms)"
        else:
            return "🔴 遲緩 (>1500ms)"

    def run_probe_cycle(self) -> List[Dict[str, Any]]:
        """執行一次四大水庫端點探測循環"""
        results = [
            self.probe_groq(),
            self.probe_google(),
            self.probe_openrouter(),
            self.probe_ollama()
        ]

        logger.info("=" * 75)
        logger.info("📡 【PROJ-25 4-Tier 商業免費水庫 Heartbeat & SLA 探測報告】")
        for res in results:
            sla = self.evaluate_sla(res["latency_ms"]) if res["status"] == "HEALTHY" else "⛔ 離線"
            status_icon = "🟢" if res["status"] == "HEALTHY" else "🔴"

            logger.info(
                f"{status_icon} [{res['name']:28s}] 狀態: {res['status']:12s} | "
                f"延遲: {res['latency_ms']:7.2f}ms ({sla:14s}) | 錯誤: {res.get('error') or '無'}"
            )

            ep_name = res["name"]
            if res["status"] == "UNAVAILABLE":
                self.failure_counters[ep_name] = self.failure_counters.get(ep_name, 0) + 1
                if self.failure_counters[ep_name] >= 3:
                    logger.error(f"🚨 [CRITICAL ALERT] {ep_name} 連續中斷 3 次！路由器將自動剔除並降級！")
            else:
                self.failure_counters[ep_name] = 0

        logger.info("=" * 75)
        return results

    def start_daemon(self, interval_sec: int = 60):
        """以常駐 Daemon 模式定時執行探測"""
        logger.info(f"🚀 端點探測常駐守護進程啟動 (探測間隔: 每 {interval_sec} 秒)...")
        try:
            while True:
                self.run_probe_cycle()
                time.sleep(interval_sec)
        except KeyboardInterrupt:
            logger.info("🛑 收到終止訊號，監控常駐進程已安全關閉。")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="PROJ-25 4-Tier 端點可用率與延遲探測監控器")
    parser.add_argument("--daemon", action="store_true", help="以常駐模式執行")
    parser.add_argument("--interval", type=int, default=60, help="探測週期 (秒)，預設 60 秒")
    args = parser.parse_args()

    monitor = EndpointMonitor()
    if args.daemon:
        monitor.start_daemon(interval_sec=args.interval)
    else:
        monitor.run_probe_cycle()
