# 🛡️ PHANToM GRID 研發踩坑與故障復盤日誌 (Postmortem & Pitfall Log)

## [PITFALL-001] 終端腳本偽完成與自毀掩蓋故障
- **時間**: 2026-10-14
- **模組**: 00/01 檔案拓撲落盤
- **現象**: 終端機顯示綠色成功訊息且 git status 顯示 working tree clean，但實體檔案未建立。
- **根因**:
  1. PowerShell Here-String (`@" ... "@`) 在複製貼上時發生字串黏著或引號未閉合，導致命令中途失敗。
  2. 暫存執行腳本於末端呼叫 `Remove-Item -Force` 自我刪除，掩蓋了腳本本身的未執行狀態。
  3. Git 未檢測到任何新檔案，誤判為「乾淨狀態」。
- **防禦規範 (Rule 55.1)**:
  1. 嚴禁一鍵建檔腳本使用暫存自毀邏輯。
  2. 所有落盤指令必須強制執行 `Test-Path` 與 `Get-Content` 進行磁碟物理驗收。

---

## [PITFALL-002] CPU 模擬環境觸發微秒級 SRAM 看門狗抱閘
- **時間**: 2026-10-14
- **模組**: 02_基底元素庫 / triton_sram_fusion_kernel.py
- **現象**: Level 5 驗收測試報錯 `AssertionError: Latency=616.0us | Status=TRIPPED`。
- **根因**:
  1. 片上 SRAM 硬體看門狗閾值設定為車規級 $50.0\text{ }\mu\text{s}$。
  2. Python CPU 解釋器執行 512 點逐點迴圈與浮點開方耗時達 616.0 微秒，造成看門狗防禦性熔斷。
- **防禦規範 (Rule 55.2)**:
  1. 純 CPU 模擬驗收環境應設定環境適應閾值（1000.0us）或使用向量化批次切片。
  2. GPU 實機部署模式下維持 50.0us 硬熔斷門禁。