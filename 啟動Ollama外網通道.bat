@echo off
chcp 65001 >nul
echo =====================================================================
echo  👑 PHANTOMGRID 本機大腦 (Ollama) 外網安全穿透通道
echo  🛡️ ASIL-D 安全加固 · 經由 Token Router 認證閘門 (Port 8000)
echo  🔑 外網調用需攜帶: Authorization: Bearer phantom-sec-token-2026
echo =====================================================================
echo 正在為您啟動安全穿透通道 (轉發至 Port 8000 安全守門員)...
"C:\Program Files (x86)\cloudflared\cloudflared.exe" tunnel --url http://localhost:8000 --http-host-header localhost
pause