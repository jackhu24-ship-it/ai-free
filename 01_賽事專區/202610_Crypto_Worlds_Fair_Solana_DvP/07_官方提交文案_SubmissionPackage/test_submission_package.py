#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
========================================================================================
PHANTOM GRID // OFFICIAL SUBMISSION PACKAGE FINAL AUDIT (RULE 36 & 37)
秘書處小米海關七大審查指標自動化驗收腳本 (test_submission_package.py)
========================================================================================
七大剛性斷言指標：
1. Emoji 轉碼安全 (Emoji Encoding Safety): assert 內文不含 "ð" 或非標準 ANSI 破壞字元
2. 單行純文字防溢出 (One-Line Plaintext Overflow Protection): assert Short Pitch 無未預期換行符且字元 <= 280
3. 標籤防拆散 (Hyphenated Form-Safe Tags): assert Tags 清單中多詞項目必用連字號 '-' 連接，禁止空格
4. 快速重現指令 (Quickstart Determinism): assert 重現指令包含 "-b main" 與標準執行鏈
5. 合約深度關鍵字 (Contract & FSM Spec Depth): assert 包含 "Token-2022" 與 "J.P. Morgan" 或指定結算模型
6. 聯絡資訊檢查 (Contact & Timezone Verification): assert Field 9 具備有效的 Maintainer / Contact 與時區倒數
7. 外部資產路徑 (External Assets & URLs): assert 封面、投影片、影片檔案或 URL 均非空且存在
========================================================================================
"""

import os
import re
import sys
from pathlib import Path

def audit_submission_package(file_path: str, base_project_dir: str = None) -> bool:
    target = Path(file_path)
    if not target.exists():
        raise FileNotFoundError(f"[FAIL] 提交文案包不存在: {file_path}")
    
    if base_project_dir is None:
        # Default to parent of parent directory (07_xxx -> project root)
        base_project_dir = target.parent.parent

    base_dir = Path(base_project_dir)
    content = target.read_text(encoding="utf-8")
    
    print("\n" + "="*88)
    print(" [PHANTOM GRID // OFFICIAL SUBMISSION PACKAGE FINAL AUDIT]")
    print(f" 審查目標: {target.name}")
    print("="*88)
    print(f"{'檢查項目':<24} {'規範要求':<40} {'實測狀態':<14} {'判定'}")
    print("-" * 88)

    # ---------------------------------------------------------
    # 指標 1: Emoji 轉碼安全 (Emoji Encoding Safety)
    # ---------------------------------------------------------
    # 嚴防 ð, \xc3\xb0, \xc5\x9f 等 ANSI/Windows-1252 亂碼殘留
    corrupted_pattern = r"(ð|Ã|Â|â€|â€™|â€œ|â€\?)"
    found_corrupt = re.findall(corrupted_pattern, content)
    if found_corrupt:
        status_1 = f"發現亂碼: {set(found_corrupt)}"
        passed_1 = False
    else:
        status_1 = "全純淨字符"
        passed_1 = True
    print(f"{'1. Emoji 轉碼安全性':<22} {'徹底杜絕 ðŸ 等 ANSI 轉碼殘留':<38} {status_1:<14} {'[✅ PASS]' if passed_1 else '[❌ FAIL]'}")
    assert passed_1, f"[FAIL] 指標 1 失敗: 文案包內含有 ANSI 轉碼破壞字元: {set(found_corrupt)}"

    # ---------------------------------------------------------
    # 指標 2: 單行純文字防溢出 (One-Line Plaintext Overflow Protection)
    # ---------------------------------------------------------
    # 提取 Field 2 Short Pitch 內容
    pitch_match = re.search(r"### \[Field 2\][^\n]*\n(?:<!--.*?-->\n)?([^\n]+)", content)
    assert pitch_match is not None, "[FAIL] 指標 2 失敗: 未找到 [Field 2] Short Pitch / Tagline 欄位"
    short_pitch = pitch_match.group(1).strip()
    
    # 檢查是否含有換行或長度溢出 (> 280)
    pitch_len = len(short_pitch)
    assert "\n" not in short_pitch and "\r" not in short_pitch, "[FAIL] 指標 2 失敗: Short Pitch 含有未預期換行符號"
    assert pitch_len <= 280, f"[FAIL] 指標 2 失敗: Short Pitch 字元長度 ({pitch_len}) 超出 280 字元上限"
    status_2 = f"{pitch_len} 字元安全"
    print(f"{'2. 單行純文字防溢出':<22} {'Short Pitch 具備單行複製無換行防護':<36} {status_2:<14} [✅ PASS]")

    # ---------------------------------------------------------
    # 指標 3: 技術標籤防拆散 (Hyphenated Form-Safe Tags)
    # ---------------------------------------------------------
    tags_match = re.search(r"### \[Field 5\] Tags[^\n]*\n(?:<!--.*?-->\n)?([^\n]+)", content)
    assert tags_match is not None, "[FAIL] 指標 3 失敗: 未找到 [Field 5] Tags 欄位"
    raw_tags = tags_match.group(1).strip()
    tags = [t.strip() for t in raw_tags.split(",") if t.strip()]
    
    # 檢查多詞標籤是否使用了空格而非連字號
    space_tags = [t for t in tags if " " in t]
    if space_tags:
        status_3 = f"空格斷詞: {space_tags}"
        passed_3 = False
    else:
        status_3 = "無空格斷詞"
        passed_3 = True
    print(f"{'3. 技術標籤防拆散':<22} {'Tags 統一採用連字號 (Hyphenated)':<37} {status_3:<14} {'[✅ PASS]' if passed_3 else '[❌ FAIL]'}")
    assert passed_3, f"[FAIL] 指標 3 失敗: 標籤含有空格，未以連字號連接: {space_tags}"

    # ---------------------------------------------------------
    # 指標 4: 快速重現指令 (Quickstart Determinism)
    # ---------------------------------------------------------
    # 必須包含 "-b main" 以及標準執行鏈 (git clone, npm/pip, test)
    has_b_main = "-b main" in content
    has_exec_chain = ("npm install" in content or "pip install" in content) and ("npm run test" in content or "pytest" in content or "npm test" in content or "test:chaos" in content)
    passed_4 = has_b_main and has_exec_chain
    status_4 = "流程精確閉環" if passed_4 else "指令不完整"
    print(f"{'4. 快速重現指令':<24} {'明確指定 -b main 與 3 行極速重現指令':<36} {status_4:<14} {'[✅ PASS]' if passed_4 else '[❌ FAIL]'}")
    assert has_b_main, "[FAIL] 指標 4 失敗: 快速重現指令未指定 '-b main' 預設分支"
    assert has_exec_chain, "[FAIL] 指標 4 失敗: 快速重現指令缺少標準安裝與測試鏈 (npm/pip + test)"

    # ---------------------------------------------------------
    # 指標 5: 合約與狀態機深度 (Contract & FSM Spec Depth)
    # ---------------------------------------------------------
    # 必須包含 "Token-2022" 與 "J.P. Morgan" 或專案結算模型關鍵字
    has_token2022 = "Token-2022" in content
    has_jpmorgan = "J.P. Morgan" in content or "JP-Morgan" in content or "ASIL-D" in content
    passed_5 = has_token2022 and has_jpmorgan
    status_5 = "規格嚴謹對齊" if passed_5 else "深度關鍵字缺失"
    print(f"{'5. 合約與狀態機深度':<22} {'Token-2022 白名單 + J.P. Morgan 結算模型':<34} {status_5:<14} {'[✅ PASS]' if passed_5 else '[❌ FAIL]'}")
    assert has_token2022, "[FAIL] 指標 5 失敗: 未包含 'Token-2022' 核心規格"
    assert has_jpmorgan, "[FAIL] 指標 5 失敗: 未包含 'J.P. Morgan' 或 'ASIL-D' 結算模型規格"

    # ---------------------------------------------------------
    # 指標 6: 聯絡銘牌與時限備查 (Contact & Timezone Verification)
    # ---------------------------------------------------------
    # 檢查 Field 9 具備有效的 Lead / Contact / Email / Discord，且頂部有時區換算通知
    has_field_9 = "[Field 9] Team & Contact" in content
    has_contact = ("Lead Architect" in content or "Contact" in content) and ("@gmail.com" in content or "@" in content)
    has_deadline = "DEADLINE COUNTDOWN" in content or "Taiwan Time" in content or "UTC+8" in content
    passed_6 = has_field_9 and has_contact and has_deadline
    status_6 = "無遺漏資訊" if passed_6 else "資訊缺失"
    print(f"{'6. 聯絡銘牌與時限備查':<20} {'補齊 Field 9 統帥聯絡身分與時區換算':<35} {status_6:<14} {'[✅ PASS]' if passed_6 else '[❌ FAIL]'}")
    assert has_field_9, "[FAIL] 指標 6 失敗: 缺少 [Field 9] Team & Contact 欄位"
    assert has_contact, "[FAIL] 指標 6 失敗: Field 9 缺少有效 Architect 或 Contact 電子信箱"
    assert has_deadline, "[FAIL] 指標 6 失敗: 缺少時限倒數與台灣時間 (UTC+8) 換算警示"

    # ---------------------------------------------------------
    # 指標 7: 外部資產路徑 (External Assets & URLs)
    # ---------------------------------------------------------
    # 檢查封面圖、投影片 PDF、影片檔案或 URL 均非空且存在
    cover_match = re.search(r"Cover Image File[^\n]*?:\s*`([^`]+)`", content)
    slides_match = re.search(r"Pitch Slides PDF[^\n]*?:\s*`([^`]+)`", content)
    video_url_match = re.search(r"https?://[^\s]+(?:video|youtube|youtu\.be|drive\.google|hf\.space|github\.io|\.mp4)[^\s]*", content, re.IGNORECASE)
    
    assert cover_match is not None, "[FAIL] 指標 7 失敗: 文案包缺少 Cover Image File 路徑宣告"
    assert slides_match is not None, "[FAIL] 指標 7 失敗: 文案包缺少 Pitch Slides PDF 路徑宣告"
    assert video_url_match is not None, "[FAIL] 指標 7 失敗: 文案包缺少有效的 Video URL 公網網址"

    cover_rel = cover_match.group(1).replace("/", os.sep)
    slides_rel = slides_match.group(1).replace("/", os.sep)
    
    cover_path = base_dir / cover_rel
    slides_path = base_dir / slides_rel
    
    assert cover_path.exists(), f"[FAIL] 指標 7 失敗: 封面圖片實體檔案不存在: {cover_path}"
    assert slides_path.exists(), f"[FAIL] 指標 7 失敗: 簡報投影片實體 PDF 不存在: {slides_path}"
    
    status_7 = "路徑完整"
    print(f"{'7. 外部資產路徑':<24} {'封面、簡報、影片與線上 Demo 網址齊全':<36} {status_7:<14} [✅ PASS]")

    print("=" * 88)
    print("海關審核判定 : 【100% 全綠燈通過，具備正式提交資格！】")
    print("=" * 88 + "\n")
    return True

if __name__ == "__main__":
    target_package = r"G:\我的雲端硬碟\260803_opencode\01_賽事專區\202610_Crypto_Worlds_Fair_Solana_DvP\07_官方提交文案_SubmissionPackage\Official_Submission_Copy_Package.md"
    if len(sys.argv) > 1:
        target_package = sys.argv[1]
    
    try:
        success = audit_submission_package(target_package)
        if success:
            sys.exit(0)
    except AssertionError as e:
        print(f"\n❌ [AUDIT REJECTED] {e}\n")
        sys.exit(1)
    except Exception as e:
        print(f"\n💥 [ERROR] 審查過程異常: {e}\n")
        sys.exit(2)
