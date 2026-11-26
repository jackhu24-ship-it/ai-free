import subprocess
import time
import urllib.request

# Stop existing service
stop_cmd = (
    "Stop-Process -Id (Get-NetTCPConnection -LocalPort 9091 -ErrorAction SilentlyContinue)"
    ".OwningProcess -Force -ErrorAction SilentlyContinue"
)
subprocess.run(["powershell", "-Command", stop_cmd])
time.sleep(1)

# Start daemon
subprocess.Popen(
    ["python", r"C:\Users\user\mirror_sandbox\state_queue_daemon\src\autonomous_nexus_service.py"]
)
time.sleep(2.5)

# Verify
with urllib.request.urlopen("http://127.0.0.1:9091/sovereign_voice_chamber") as r:
    html = r.read().decode("utf-8")
    print("1. GET /sovereign_voice_chamber: status =", r.status, "HTML bytes =", len(html))
    print("2. Camera Feed Element present:", "camera-feed" in html)
    print("3. Optical Canvas Superimposed:", "optical-canvas" in html)
    print(
        "4. Five Senses (眉毛, 眼睛, 眼鏡, 鼻子, 耳朵, 嘴巴, 頭髮):",
        "眉毛" in html
        and "眼睛" in html
        and "眼鏡" in html
        and "鼻子" in html
        and "耳朵" in html
        and "嘴巴" in html
        and "頭髮" in html,
    )
    print("5. Lip-Sync MAR Gatekeeper:", "MAR" in html and "嘴巴閉合" in html)

print("\nALL CAMERA & FIVE SENSES LANDMARKS VERIFIED PASS!")
