import sys
import subprocess
from pathlib import Path

cli_path = Path(__file__).resolve().parent.parent / "02_模組專區_Level2_CommonModules" / "cad_modules" / "MOD_AUTOCAD_ROUTING" / "src" / "cli.py"
if not cli_path.exists():
    # Fallback to G drive
    cli_path = Path(r"G:\我的雲端硬碟\260803_opencode\04_功能模組庫_Level2_Modules\MOD_AUTOCAD_ROUTING\src\cli.py")

cmd = [sys.executable, str(cli_path)] + sys.argv[1:]
res = subprocess.run(cmd)
sys.exit(res.returncode)
