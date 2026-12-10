import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "02_SourceCode"
for p in (SRC / "track_a_runner", SRC / "memory_and_zdr"):
    sys.path.insert(0, str(p))
