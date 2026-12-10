"""Voyager 式技能庫：技能必須先通過「靜態檢查 + 沙盒內測試案例」才准入庫。

誠實界線：種子技能是人工從真實踩坑經驗整理的，不是 LLM 自動發現；
本模組負責的是「驗證、入庫、檢索」，不負責「自動提煉」。
"""
import ast
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "vultr_sandbox"))
from sandbox_policy import SandboxPolicy, run_sandboxed  # noqa: E402

ALLOWED_IMPORTS = {"re", "json", "math", "datetime"}
FORBIDDEN_CALLS = {"exec", "eval", "open", "compile", "__import__", "input"}
_PY = Path(sys.executable).name.lower().removesuffix(".exe")
_POLICY = SandboxPolicy(allowed=frozenset({_PY}), timeout_s=5.0, max_output_bytes=64 * 1024)

_RUNNER = """
import json, sys
src, cases = json.loads(sys.argv[1]), json.loads(sys.argv[2])
ns = {}
exec(src, ns)
fn = ns["skill"]
out = []
for c in cases:
    try:
        out.append({"ok": fn(*c["args"]) == c["expected"]})
    except Exception as e:
        out.append({"ok": False, "err": type(e).__name__})
print(json.dumps(out))
"""


class SkillRejected(Exception):
    pass


def static_check(code: str) -> None:
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        raise SkillRejected(f"syntax_error:{e.msg}") from e
    has_skill = False
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            for a in n.names:
                if a.name.split(".")[0] not in ALLOWED_IMPORTS:
                    raise SkillRejected(f"forbidden_import:{a.name}")
        elif isinstance(n, ast.ImportFrom):
            if (n.module or "").split(".")[0] not in ALLOWED_IMPORTS:
                raise SkillRejected(f"forbidden_import:{n.module}")
        elif isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in FORBIDDEN_CALLS:
            raise SkillRejected(f"forbidden_call:{n.func.id}")
        elif isinstance(n, ast.Attribute) and n.attr.startswith("__"):
            raise SkillRejected(f"forbidden_dunder:{n.attr}")
        elif isinstance(n, ast.FunctionDef) and n.name == "skill":
            has_skill = True
    if not has_skill:
        raise SkillRejected("missing_function:skill")


def verify(code: str, cases: list) -> None:
    if not cases:
        raise SkillRejected("no_test_cases")
    static_check(code)
    r = run_sandboxed([sys.executable, "-c", _RUNNER, json.dumps(code), json.dumps(cases)], _POLICY)
    if r.status != "DONE" or r.exit_code != 0:
        raise SkillRejected(f"sandbox_{r.status.lower()}:{r.reason}")
    try:
        results = json.loads(r.stdout)
    except ValueError as e:
        raise SkillRejected("bad_runner_output") from e
    if len(results) != len(cases) or not all(x["ok"] for x in results):
        raise SkillRejected("test_failed")


class SkillRegistry:
    def __init__(self, path: Path):
        self.path = Path(path)
        self.skills: dict = {}
        if self.path.is_file():
            self.skills = json.loads(self.path.read_text(encoding="utf-8"))

    def admit(self, name: str, description: str, code: str, cases: list,
              tags: list | None = None, source: str = "") -> dict:
        if not name or not name.isidentifier():
            raise SkillRejected("bad_name")
        verify(code, cases)
        entry = {"name": name, "description": description, "tags": tags or [], "source": source,
                 "code": code, "cases": cases, "admitted_at": time.strftime("%Y-%m-%d %H:%M:%S")}
        self.skills[name] = entry
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.skills, ensure_ascii=False, indent=2), encoding="utf-8")
        return entry

    def search(self, keyword: str) -> list:
        k = keyword.lower()
        return [s for s in self.skills.values()
                if k in s["name"].lower() or k in s["description"].lower()
                or any(k in t.lower() for t in s["tags"])]

    def revalidate_all(self) -> dict:
        """重新驗證庫內每個技能（防止庫被竄改或環境變動）。回傳 {name: 'PASS' 或錯誤}。"""
        out = {}
        for n, s in self.skills.items():
            try:
                verify(s["code"], s["cases"])
                out[n] = "PASS"
            except SkillRejected as e:
                out[n] = str(e)
        return out
