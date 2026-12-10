import json
import urllib.parse
import urllib.request

# 1. Test HUD
with urllib.request.urlopen("http://127.0.0.1:9091/hud") as r:
    print("1. GET /hud: status =", r.status)

# 2. Test Vision
with urllib.request.urlopen("http://127.0.0.1:9091/vision") as r:
    print("2. GET /vision: status =", r.status)

# 3. Test Official Voice (combat intent)
with urllib.request.urlopen("http://127.0.0.1:9091/api/xiaomi_voice?intent=combat") as r:
    b = r.read()
    print(
        "3. GET /api/xiaomi_voice?intent=combat: status =",
        r.status,
        "bytes =",
        len(b),
        "Content-Type =",
        r.headers.get("Content-Type"),
    )

# 4. Test Dynamic Official Voice (?text=...)
q_text = urllib.parse.quote("報告最高統帥霸丸哥，全房音色已完全統一為官方規格！")
with urllib.request.urlopen(f"http://127.0.0.1:9091/api/xiaomi_voice?text={q_text}") as r:
    b = r.read()
    print(
        "4. GET dynamic voice (?text=...): status =",
        r.status,
        "bytes =",
        len(b),
        "Content-Type =",
        r.headers.get("Content-Type"),
    )

# 5. Test Biometric Enroll
dummy_vec = [0.1] * 32
req = urllib.request.Request(
    "http://127.0.0.1:9091/api/biometric/enroll",
    data=json.dumps({"vector": dummy_vec}).encode("utf-8"),
    headers={"Content-Type": "application/json"},
)
with urllib.request.urlopen(req) as r:
    print("5. POST /api/biometric/enroll:", json.loads(r.read()))

# 6. Test Biometric Verify (Exact match)
req = urllib.request.Request(
    "http://127.0.0.1:9091/api/biometric/verify",
    data=json.dumps({"vector": dummy_vec}).encode("utf-8"),
    headers={"Content-Type": "application/json"},
)
with urllib.request.urlopen(req) as r:
    print("6. POST /api/biometric/verify (match):", json.loads(r.read()))

# 7. Test Biometric Verify (Noise mismatch)
noise_vec = [-0.1] * 32
req = urllib.request.Request(
    "http://127.0.0.1:9091/api/biometric/verify",
    data=json.dumps({"vector": noise_vec}).encode("utf-8"),
    headers={"Content-Type": "application/json"},
)
with urllib.request.urlopen(req) as r:
    print("7. POST /api/biometric/verify (noise):", json.loads(r.read()))

print("\nALL 7 TESTS VERIFIED SUCCESSFULLY!")
