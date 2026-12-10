import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "02_SourceCode" / "track_b_core" / "vultr_sandbox"))
from sandbox_policy import SandboxPolicy, run_sandboxed  # noqa: E402

PY = Path(sys.executable).name.lower().removesuffix(".exe")
POL = SandboxPolicy(allowed=frozenset({PY}), timeout_s=3.0, max_output_bytes=100)


def test_allowed_runs():
    r = run_sandboxed([sys.executable, "-c", "print('hi')"], POL)
    assert r.status == "DONE" and r.exit_code == 0 and r.stdout.strip() == "hi"


@pytest.mark.parametrize("argv", [["rm", "-rf", "/"], ["powershell", "-c", "x"], [], "ls", [1, 2]])
def test_denied(argv):
    assert run_sandboxed(argv, POL).status == "DENIED"


def test_timeout():
    r = run_sandboxed([sys.executable, "-c", "import time; time.sleep(10)"], POL)
    assert r.status == "TIMEOUT"


def test_output_truncated():
    r = run_sandboxed([sys.executable, "-c", "print('x'*1000)"], POL)
    assert r.truncated and len(r.stdout) == 100


def test_no_shell_interpretation():
    r = run_sandboxed([sys.executable, "-c", "import sys; print(sys.argv[1])", "a; echo INJECTED"], POL)
    assert r.stdout.strip() == "a; echo INJECTED"


def test_env_scrubbed(monkeypatch):
    monkeypatch.setenv("SECRET_TOKEN", "leak-me")
    r = run_sandboxed([sys.executable, "-c", "import os; print(os.environ.get('SECRET_TOKEN'))"], POL)
    assert r.stdout.strip() == "None"


def test_dockerfile_non_root():
    df = (Path(__file__).resolve().parents[1] / "06_LiveApp" / "Dockerfile").read_text(encoding="utf-8")
    assert "USER agent" in df and "USER root" not in df
