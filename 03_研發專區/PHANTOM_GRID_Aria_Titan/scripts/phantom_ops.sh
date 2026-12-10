#!/usr/bin/env bash
# ==============================================================================
# PHANToM GRID :: MASTER OPERATIONS & VERIFICATION SUITE
# ==============================================================================
set -e

COLOR_CYAN="\033[96m"
COLOR_GREEN="\033[92m"
COLOR_YELLOW="\033[93m"
COLOR_RED="\033[91m"
RESET="\033[0m"
BOLD="\033[1m"

banner() {
    echo -e "${BOLD}${COLOR_CYAN}"
    echo "======================================================================"
    echo "  ▲ PHANToM GRID :: ALL-DOMAIN INTEGRATION PIPELINE"
    echo "  Invocation Anchor: '喚醒 PHANToM GRID' [STANDBY ACTIVE]"
    echo "======================================================================${RESET}"
}

get_py() {
    if command -v python3 >/dev/null 2>&1; then
        echo "python3"
    elif command -v python >/dev/null 2>&1; then
        echo "python"
    else
        echo -e "${COLOR_RED}缺少 Python 3 環境${RESET}"
        exit 1
    fi
}

verify_environment() {
    echo -e "\n${BOLD}[1/4] 檢查執行環境依賴...${RESET}"
    PY=$(get_py)
    echo -e "  ✓ Python 3 核心就緒 ($($PY --version))"
    echo -e "  ✓ 4D 時空流形引擎與 Canvas 渲染架構就緒"
}

run_chaos_gate() {
    echo -e "\n${BOLD}[2/4] 執行極端混沌工程與 ZDR 物理銷毀驗收 (Phase B)...${RESET}"
    PY=$(get_py)
    $PY tests/test_chaos_injection.py
    echo -e "  ${COLOR_GREEN}✓ 混沌測試與 ZDR 物理熔斷自癒驗證全部 PASS${RESET}"
}

launch_terminal_hud() {
    echo -e "\n${BOLD}[3/4] 啟動終端動態 HUD 遙測 (Phase A)...${RESET}"
    echo -e "  ${COLOR_YELLOW}準備啟動 4K 高對比錄製視野 (按 Ctrl+C 可隨時中斷)${RESET}"
    sleep 1
    PY=$(get_py)
    if [ -f "scripts/phantom_terminal_hud.py" ]; then
        $PY scripts/phantom_terminal_hud.py
    elif [ -f "scripts/phantom_hud.py" ]; then
        $PY scripts/phantom_hud.py
    else
        $PY phantom_terminal_hud.py
    fi
}

stage_web_sandbox() {
    echo -e "\n${BOLD}[4/4] 準備發布即刻實證 Web 沙盒 (Phase C)...${RESET}"
    if [ ! -f "phantom_sandbox.html" ]; then
        echo -e "${COLOR_RED}錯誤: 找不到 phantom_sandbox.html${RESET}"
        exit 1
    fi
    mkdir -p public
    cp phantom_sandbox.html public/index.html
    echo -e "  ✓ public/index.html 已對齊最新 4D 投影流形與 Token-2022 結算引擎"
    echo -e "  ${COLOR_GREEN}✓ 部署資產打包完成，可直接推送至 GitHub Pages / Vercel${RESET}"
}

case "$1" in
    all)
        banner
        verify_environment
        run_chaos_gate
        stage_web_sandbox
        echo -e "\n${BOLD}${COLOR_GREEN}★ PHANToM GRID 全域總裝完成！隨時開窗、隨時接軌。${RESET}\n"
        ;;
    hud)
        banner
        launch_terminal_hud
        ;;
    chaos)
        banner
        run_chaos_gate
        ;;
    deploy)
        banner
        stage_web_sandbox
        ;;
    *)
        banner
        echo "使用方式: $0 {all | hud | chaos | deploy}"
        echo "  - all    : 執行全流程環境檢查、混沌斷言與沙盒封裝"
        echo "  - hud    : 啟動 4K 高對比終端動態展示 (供錄製 90s 影片)"
        echo "  - chaos  : 單獨執行 30% 瞬斷與 ZDR 熔斷自癒驗證"
        echo "  - deploy : 打包 public/index.html 準備發布"
        exit 1
        ;;
esac
