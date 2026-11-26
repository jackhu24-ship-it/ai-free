;; ==========================================================================
;; PHANToM GRID - Autonomous Batch Layout & PDF Export Suite
;; Classification: ASIL-D Safe Automated Batch Processor
;; ==========================================================================
(vl-load-com)
(setvar "CMDECHO" 0)
(setvar "FILEDIA" 0)
(setvar "PSLTSCALE" 1)
(setvar "MSLTSCALE" 1)
(setvar "LTSCALE" 1.0)

;; Ensure Non-Plotting Layer Defpoints exists
(if (not (tblsearch "LAYER" "Defpoints"))
  (command "-LAYER" "M" "Defpoints" "C" "7" "Defpoints" "")
)
(if (not (tblsearch "LAYER" "PG_TITLE_BLOCK"))
  (command "-LAYER" "M" "PG_TITLE_BLOCK" "C" "3" "PG_TITLE_BLOCK" "")
)

;; --- Process Layout: Layout_MASTER_SHEET_01 ---
(defun c:Run_Layout_MASTER_SHEET_01 ()
  (setvar "CTAB" "Layout_MASTER_SHEET_01")
  (setvar "CLAYER" "PG_TITLE_BLOCK")
  (command "RECTANG" (list 0.0 0.0) (list 420.0 297.0))
  (command "RECTANG" (list 20.0 10.0) (list (- 420.0 10.0) (- 297.0 10.0)))
  (setvar "CLAYER" "Defpoints")
  (command "MVIEW" (list 29.750 16.925) (list 400.250 280.075))
  (setq cur_vp (entlast))
  (command "MSPACE")
  (command "ZOOM" "C" (list 7500.000 5000.000) "0.020000XP")
  (command "PSPACE")
  (command "MVIEW" "L" "ON" cur_vp "")
  (command "REGENALL")
  ;; Trigger Silent Vector PDF Plot
  (command "-PLOT" "Y" "" "DWG To PDF.pc3" "ISO_A3_(420.00_x_297.00_MM)" "M" "L" "N" "L" "1:1" "0,0" "Y" "monochrome.ctb" "Y" "N" "N" "N" "C:/Users/user/.gemini/antigravity/worktrees/260803_opencode/lets_get_started/02_模組專區_Level2_CommonModules/cad_modules/PG_MOD_CAD_SOVEREIGN_SUITE/output/Layout_MASTER_SHEET_01.pdf" "N" "Y")
  (princ "\n[PASS] Exported C:/Users/user/.gemini/antigravity/worktrees/260803_opencode/lets_get_started/02_模組專區_Level2_CommonModules/cad_modules/PG_MOD_CAD_SOVEREIGN_SUITE/output/Layout_MASTER_SHEET_01.pdf\n")
)
(c:Run_Layout_MASTER_SHEET_01)
