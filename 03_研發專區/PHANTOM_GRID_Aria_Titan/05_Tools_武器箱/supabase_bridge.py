# -*- coding: utf-8 -*-
"""
PHANTOM GRID :: Aria Titan Supabase 連線橋接工具
雙向對接 PostgreSQL 資料庫與 Realtime 廣播
"""
import os
import sys
import json
import urllib.request
import urllib.error

class SupabaseBridge:
    def __init__(self, url=None, key=None):
        self.url = (url or os.environ.get("SUPABASE_URL", "")).rstrip("/")
        self.key = key or os.environ.get("SUPABASE_PUBLISHABLE_KEY", "")

    def is_configured(self):
        return bool(self.url and self.key)

    def insert_telemetry(self, metric_name, metric_value, unit="ms", node_name="CLI_TITAN"):
        if not self.is_configured():
            return False, "Supabase credentials not configured"
        
        endpoint = f"{self.url}/rest/v1/aria_telemetry"
        payload = [{
            "node_name": node_name,
            "metric_name": metric_name,
            "metric_value": metric_value,
            "unit": unit,
            "status": "NORMAL"
        }]
        
        headers = {
            "apikey": self.key,
            "Authorization": f"Bearer {self.key}",
            "Content-Type": "application/json",
            "Prefer": "return=minimal"
        }
        
        req = urllib.request.Request(endpoint, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req) as resp:
                return True, f"Telemetry inserted successfully (HTTP {resp.status})"
        except urllib.error.HTTPError as e:
            return False, f"HTTP Error {e.code}: {e.read().decode('utf-8', errors='replace')}"
        except Exception as e:
            return False, str(e)

if __name__ == "__main__":
    bridge = SupabaseBridge()
    print("Supabase Configured:", bridge.is_configured())
