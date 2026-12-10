02_模組專區_Level2_CommonModules\cad_modules\
│
├── autocad_pinout_engine\                                   # 【MOD-CAD-01：接插件引腳空腳過濾與縮放】
│   └── SPEC_CAD_PINOUT_ENGINE.md                            # 👈 這份才是 MOD-CAD-01 的專屬四圖一表！
│
└── autocad_multipoint_harness_router\                       # 【MOD-CAD-02：總成圖同編號連連看與填小格子】
    ├── SPEC_CAD_MULTIPOINT_ROUTER.md                        # 👈 🌟 這份才是我們正在做的「AutoCAD 連連看四圖一表」！
    │
    └── diagrams\                                            # 👈 剛剛補齊的 4 張專屬架構圖資抽屜
    │    ├── fig1_system_topology.mmd                         # 圖一：系統總體架構與拓撲圖 (選集/空腳過濾)
    │    ├── fig2_sequence_lifecycle.mmd                      # 圖二：全生命週期時序互動流向圖 (COM 直控/連連看)
    │    ├── fig3_state_damping_fsm.mmd                       # 圖三：動態數值與阻尼狀態轉移圖 (正交繞線/縮放)
    │    └── fig4_boundary_guard_fence.mmd                    # 圖四：安全邊界、COM 熔斷與幾何防護隔離圖 (表一矩陣)
    │
    ├── multipoint_router_spec.py                            # 軌道 B: 電氣網表合約、正交走線邊界與單元格契約
    ├── multipoint_router_runner.py                          # 軌道 A: 四階段狀態機 Runner ✕ COM 直控派發中樞
    ├── multipoint_wire_pack.lsp                             # AutoCAD 2021 原生 AutoLISP 串接與填格腳本
    ├── test_router_closure.py                               # Step 3: 五大工程閉環測試 (分組/正交/複製/縮放/ZDR)
    └── run_test_task.py                                     # Step 4: 任務級黑盒雙場景驗收 (常規連連看 ✕ 混沌故障注入)