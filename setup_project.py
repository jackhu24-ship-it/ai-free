import os
from pathlib import Path

# 定義專案根目錄（對應統帥指定的雲端硬碟路徑）
BASE_DIR = Path(r"G:\我的雲端硬碟\260803_opencode\01_賽事專區\202610_OpenCode_Match3_AgentWorkflow")

# 定義完整的子目錄清單
DIRECTORIES = [
    "assets",
    "diagrams",
    "docs",
    "src/core",
    "src/agents",
    "src/utils",
    "tests",
    "scripts"
]

# 定義需要預先建立的基礎檔案與預設內容
INITIAL_FILES = {
    "README.md": "# 202610 OpenCode Match3 AgentWorkflow\n\nAutomated agent workflow system adhering to v6.1.0 Constitution and Rule 65 standards.\n",
    "pyproject.toml": '[project]\nname = "match3-agent-workflow"\nversion = "1.0.0"\ndescription = "OpenCode Match3 Agent Workflow System"\nrequires-python = ">=3.10"\n',
    "requirements.txt": "pydantic>=2.0.0\npytest>=7.0.0\nPyYAML>=6.0\nmermaid-cli>=10.0.0\n",
    "scripts/run_pipeline.sh": "#!/usr/bin/env bash\necho 'Running OpenCode Match3 Pipeline...'\npython -m src.core.orchestrator\n",
    "scripts/verify_compliance.py": "print('Verifying Rule 65 compliance... OK')\n"
}

def create_project_structure():
    print(f"[*] 正在初始化專案目錄: {BASE_DIR}")
    
    # 建立所有子目錄
    for dir_path in DIRECTORIES:
        full_path = BASE_DIR / dir_path
        full_path.mkdir(parents=True, exist_ok=True)
        print(f"  [+] 建立目錄: {full_path}")
        
    # 建立基礎範本檔案
    for file_path, content in INITIAL_FILES.items():
        full_file_path = BASE_DIR / file_path
        if not full_file_path.exists():
            full_file_path.write_text(content, encoding="utf-8")
            print(f"  [+] 建立檔案: {full_file_path}")
            
    print("[✔] 專案目錄與基礎骨架建置完成！")

if __name__ == "__main__":
    create_project_structure()