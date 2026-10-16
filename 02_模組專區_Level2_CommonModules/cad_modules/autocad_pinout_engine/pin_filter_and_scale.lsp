;; ======================================================================
;; AutoCAD 2021 原生 AutoLISP 腳本: CHAOS_499 (S=1.8750)
;; 由 PHANToM Grid :: PG-MOD-CAD-01-PINOUT 自動編譯生成
;; ======================================================================
(defun c:DrawPinoutAuto ()
  (setvar "CMDECHO" 0)
  (setq old_osmode (getvar "OSMODE"))
  (setvar "OSMODE" 0)
  (princ "\n[PHANToM Grid] 正在繪製接插件排版圖元...")

  ;; 建立 ACI 專用標準圖層
  (command "-LAYER" "M" "PINOUT_PIN" "C" 3 "" "")
  (command "-LAYER" "M" "PINOUT_PWR" "C" 1 "" "")
  (command "-LAYER" "M" "PINOUT_GND" "C" 8 "" "")
  (command "-LAYER" "M" "PINOUT_SIG" "C" 4 "" "")
  (command "-LAYER" "M" "PINOUT_TEXT" "C" 2 "" "")

  ;; Pin 1: VCC
  (command "-LAYER" "S" "PINOUT_PIN" "")
  (command "CIRCLE" (list 9.375 90.625 0.0) 1.688)
  (command "-LAYER" "S" "PINOUT_PWR" "")
  (command "LINE" (list 11.063 90.625 0.0) (list 24.375 90.625 0.0) "")
  (command "-LAYER" "S" "PINOUT_TEXT" "")
  (command "TEXT" (list 28.125 88.281 0.0) 4.688 0.0 "Pin 1: VCC")
  ;; Pin 2: GND
  (command "-LAYER" "S" "PINOUT_PIN" "")
  (command "CIRCLE" (list 9.375 85.862 0.0) 1.688)
  (command "-LAYER" "S" "PINOUT_GND" "")
  (command "LINE" (list 11.063 85.862 0.0) (list 24.375 85.862 0.0) "")
  (command "-LAYER" "S" "PINOUT_TEXT" "")
  (command "TEXT" (list 28.125 83.519 0.0) 4.688 0.0 "Pin 2: GND")
  ;; Pin 3: SIG
  (command "-LAYER" "S" "PINOUT_PIN" "")
  (command "CIRCLE" (list 9.375 81.100 0.0) 1.688)
  (command "-LAYER" "S" "PINOUT_SIG" "")
  (command "LINE" (list 11.063 81.100 0.0) (list 24.375 81.100 0.0) "")
  (command "-LAYER" "S" "PINOUT_TEXT" "")
  (command "TEXT" (list 28.125 78.756 0.0) 4.688 0.0 "Pin 3: SIG")

  (setvar "OSMODE" old_osmode)
  (setvar "CMDECHO" 1)
  (princ "\n✔ 接插件 CHAOS_499 (3 pins) 繪製完畢！")
  (princ)
)
(princ "\n載入成功！請在命令列鍵入 DrawPinoutAuto 啟動排版繪製。\n")
(princ)