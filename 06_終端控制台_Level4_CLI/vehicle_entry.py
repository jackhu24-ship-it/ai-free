import sys
import subprocess
from pathlib import Path

cli_path = Path(__file__).resolve().parent.parent / "04_功能模組庫_Level2_Modules" / "MOD_45_VEHICLE_INTERFACE" / "cli.py"
if not cli_path.exists():
    cli_path = Path(r"G:\我的雲端硬碟\260803_opencode\04_功能模組庫_Level2_Modules\MOD_45_VEHICLE_INTERFACE\cli.py")

cmd = [sys.executable, str(cli_path)] + sys.argv[1:]
res = subprocess.run(cmd)
sys.exit(res.returncode)
