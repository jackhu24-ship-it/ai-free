;;; ====================================================================
;;; MOD_AUTOCAD_COMPONENT_ENGINE - Batch Block Insertion & Attribute Engine
;;; 全軍代號: PG-MOD-36-COMPONENT
;;; 架構師: 🎖️ Jack Hu (霸丸哥)
;;; 指揮官: 👩‍💼 小米 (Commander Xiaomi)
;;; ====================================================================

(defun c:BATCH-INSERT-PARTS ( / blockName insertPt scaleFactor count i ptX ptY)
  (vl-load-com)
  (setq blockName (getstring "\nEnter Standard Block Name to Insert: "))
  (setq count (getint "\nEnter total insertion count: "))
  (setq scaleFactor (getreal "\nEnter scale factor <1.0>: "))
  
  (if (not scaleFactor) (setq scaleFactor 1.0))
  
  (setq i 0)
  (while (< i count)
    ;; 計算規律排列座標 (橫向間距 100 單位)
    (setq ptX (* i 100.0))
    (setq ptY 0.0)
    (setq insertPt (list ptX ptY 0.0))
    
    ;; 檢查圖塊是否存在並插入
    (if (tblsearch "BLOCK" blockName)
      (progn
        (command "_.-INSERT" blockName insertPt scaleFactor scaleFactor 0.0)
        (princ (strcat "\nSuccessfully inserted " blockName " at (" (rtos ptX 2 2) ", " (rtos ptY 2 2) ")")))
      (progn
        (princ (strcat "\nError: Block definition [" blockName "] not found in current drawing."))
        (setq i count) ; 中止迴圈
      )
    )
    (setq i (1+ i))
  )
  (princ "\n--- Batch Insertion Complete ---")
  (princ)
)

(princ "\n[MOD_AUTOCAD_COMPONENT_ENGINE] Batch LISP Loaded Successfully. Type BATCH-INSERT-PARTS to run.")
(princ)
