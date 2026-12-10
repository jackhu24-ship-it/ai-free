"""把第一批種子技能驗證後寫入 voyager_skill_library/skills.json。

來源皆為本專案實際踩過的坑（人工整理，非自動發現）。重跑具冪等性。
"""
from pathlib import Path

from skill_registry import SkillRegistry

LIB = Path(__file__).resolve().parent / "voyager_skill_library" / "skills.json"

SEEDS = [
    dict(
        name="is_noreply_address",
        description="判斷收件地址是否為 no-reply 類系統地址，避免回信被退信",
        tags=["email", "devpost", "lablab"],
        source="2026-10-20 回信寄到 no-reply@devpost.com / no-reply@lablab.ai 被退信",
        code=(
            "import re\n"
            "def skill(addr):\n"
            "    m = re.search(r'<([^<>]+)>', addr)\n"
            "    a = (m.group(1) if m else addr).strip().lower()\n"
            "    local = a.split('@')[0]\n"
            "    return local in {'no-reply','noreply','do-not-reply','donotreply','mailer-daemon','notifications','no_reply'}\n"
        ),
        cases=[{"args": ["no-reply@devpost.com"], "expected": True},
               {"args": ["LabLab <NO-REPLY@lablab.ai>"], "expected": True},
               {"args": ["support@devpost.com"], "expected": False}],
    ),
    dict(
        name="deadline_level",
        description="依剩餘天數回傳警示等級 EXPIRED/URGENT/WARN/OK",
        tags=["deadline", "tournament"],
        source="賽事截止日追蹤需求（GitLab 10/27、Vultr 11/03）",
        code=(
            "def skill(days):\n"
            "    if days < 0: return 'EXPIRED'\n"
            "    if days <= 3: return 'URGENT'\n"
            "    if days <= 7: return 'WARN'\n"
            "    return 'OK'\n"
        ),
        cases=[{"args": [-1], "expected": "EXPIRED"}, {"args": [3], "expected": "URGENT"},
               {"args": [7], "expected": "WARN"}, {"args": [8], "expected": "OK"}],
    ),
    dict(
        name="effective_visibility",
        description="GitLab 子專案可見度不得大於父群組，回傳實際生效可見度",
        tags=["gitlab", "rule62"],
        source="避坑 Rule 62：群組 Private 鎖死導致專案無法設為 Public",
        code=(
            "def skill(parent, child):\n"
            "    order = {'private': 0, 'internal': 1, 'public': 2}\n"
            "    p, c = parent.lower(), child.lower()\n"
            "    return p if order[c] > order[p] else c\n"
        ),
        cases=[{"args": ["private", "public"], "expected": "private"},
               {"args": ["public", "public"], "expected": "public"},
               {"args": ["internal", "private"], "expected": "private"}],
    ),
    dict(
        name="mmd_has_markdown_fence",
        description=".mmd 原始檔不得含 Markdown 圍欄，否則 Mermaid 渲染失敗",
        tags=["mermaid", "rule58"],
        source="避坑 Rule 58：.md 與 .mmd 語法邊界隔離",
        code=(
            "def skill(text):\n"
            "    return any(line.strip().startswith('```') for line in text.splitlines())\n"
        ),
        cases=[{"args": ["flowchart TD\n  A-->B"], "expected": False},
               {"args": ["```mermaid\nflowchart TD\n```"], "expected": True}],
    ),
    dict(
        name="decode_subprocess_utf8",
        description="以 UTF-8 寬容解碼子行程輸出，避免 Windows CP950 解碼崩潰",
        tags=["windows", "subprocess", "rule61"],
        source="避坑 Rule 61：Windows subprocess 呼叫 ffprobe 的 CP950 編碼崩潰",
        code=(
            "def skill(raw_hex):\n"
            "    return bytes.fromhex(raw_hex).decode('utf-8', errors='replace')\n"
        ),
        cases=[{"args": ["e4b8ade69687"], "expected": "中文"},
               {"args": ["ff41"], "expected": "\ufffdA"}],
    ),
]


def main() -> int:
    reg = SkillRegistry(LIB)
    for s in SEEDS:
        reg.admit(**s)
    print(f"admitted {len(SEEDS)} skills -> {LIB}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
