# 📁 PHANTOM GRID :: PG-MOD-OMNI-HAND 實體檔案結構樹狀圖規格書 (00_FILE_STRUCTURE_TREE.md)
> **模組代號**：`PG-MOD-OMNI-HAND` (萬能操控之手)  
> **最高統帥**：👑 **Jack Hu (霸丸哥)**  
> **主管中樞**：👩‍💼 **全軍正任指揮官兼秘書長 小米**  
> **基準根目錄**：`03_研發專區/PHANTOM_GRID_Omni_Hand/`  
> **法定立憲原則**：本檔案為全專案實體檔案結構唯一真理源，嚴禁私自增刪任何檔案。

---

## 🌲 完整 10 大抽屜與專屬測試大抽屜樹狀圖

```text
03_研發專區/PHANTOM_GRID_Omni_Hand/
├── 01_Specs/                                        # [抽屜 1: 白皮書、檔案結構與契約規範]
│   ├── 00_FILE_STRUCTURE_TREE.md                   # 本檔案：實體目錄結構真理源與校驗指針
│   ├── SPEC_OMNI_HAND_MASTER.md                     # 四圖一表總綱規格書 (立項唯一真理源)
│   ├── SPEC_CHANNEL_L1_NATIVE.md                    # L1 原生協議 (Socket/COM/API) 契約
│   ├── SPEC_CHANNEL_L2_MCP.md                       # L2 FastMCP 統一服務契約與 Tool Schema
│   ├── SPEC_CHANNEL_L3_HEADLESS.md                  # L3 無頭子行程管線與環境隔離契約
│   └── SPEC_CHANNEL_L4_VISION_FALLBACK.md           # L4 視覺引導與座標校準托底契約
│
├── 02_Architecture/                                 # [抽屜 2: 施工圖紙與拓撲藍圖]
│   ├── fig1_super_hand_flowchart.mmd                # 全域四階驅動架構流程圖
│   ├── fig2_dispatch_sequence.mmd                   # 任務分發與故障降級時序圖
│   ├── fig3_state_transition.mmd                    # 通道探測與狀態機轉移圖
│   ├── fig4_isolation_defense.mmd                   # 邊界防禦與沙盒隔離拓撲圖
│   └── table1_driver_matrix.md                      # 全域軟體相容性與驅動矩陣表
│
├── 03_Drivers_L1_Native/                            # [抽屜 3: L1 原生直連驅動器]
│   ├── __init__.py
│   ├── maya_commandport_driver.py                   # Maya 2024+ commandPort Socket 直連器
│   ├── blender_py_driver.py                         # Blender bpy 內核直連控制器
│   ├── autocad_com_driver.py                        # AutoCAD COM / .NET 向量直連器
│   ├── office_com_driver.py                         # Excel / PowerPoint 自動化 COM 接口
│   └── docker_engine_driver.py                      # Docker Engine Socket 原生容器驅動
│
├── 04_Gateway_L2_MCP/                               # [抽屜 4: L2 MCP 協議網關]
│   ├── __init__.py
│   ├── fastmcp_server_master.py                     # 全軍超級手 FastMCP 聚合服務中樞
│   ├── tools_filesystem_mcp.py                      # 檔案系統與金庫讀寫標準 MCP 工具
│   ├── tools_database_mcp.py                        # PostgreSQL / SQLite 結構化查驗工具
│   ├── tools_git_ops_mcp.py                         # Git 雙簽提交與分支治理 MCP 工具
│   └── tools_media_render_mcp.py                    # 影音與 3D 渲染標準調用 MCP 工具
│
├── 05_Headless_L3_CLI/                              # [抽屜 5: L3 無頭批次流水線]
│   ├── __init__.py
│   ├── ffmpeg_headless_pipeline.py                  # FFmpeg 60FPS / 1440P 無頭轉碼管道
│   ├── blender_background_runner.py                 # Blender -b 靜默算圖農場發動機
│   ├── mayapy_standalone_runner.py                  # mayapy 獨立背景批次執行器
│   └── subproc_sanitizer.py                         # Windows 符號防撕裂子行程防禦器
│
├── 06_Fallback_L4_VisionGUI/                        # [抽屜 6: L4 視覺與座標托底]
│   ├── __init__.py
│   ├── screen_vlm_locator.py                        # 多模態螢幕特徵與按鈕座標識別器
│   ├── precision_input_controller.py                # 像素級無感防抖鍵鼠控制器 (PyAutoGUI)
│   └── legacy_app_adapter.py                        # 30 年老舊無介面工業軟體擬態適配器
│
├── 07_Arbitration_Orchestrator/                     # [抽屜 7: 智能調度與自動降級中樞]
│   ├── __init__.py
│   ├── omni_hand_router.py                          # 軟體特徵動態探測與最佳通道路由 (L1->L2->L3->L4)
│   ├── session_keepalive_manager.py                 # 長連線 Session 保活與自動重連管理器
│   └── auto_failover_handler.py                     # 崩潰自動捕獲與無縫降級自我修復器
│
├── 08_Audit_and_Safety/                             # [抽屜 8: 海關安檢與物理熔斷]
│   ├── __init__.py
│   ├── vram_memory_circuit_breaker.py               # 50GB 顯存/記憶體硬熔斷守門
│   ├── zdr_process_scrubber.py                      # 執行完畢行程殘留物理置零 (0.00MB)
│   └── worm_audit_logger.py                         # 一次寫入多次讀取 (WORM) 審計日誌
│
├── 09_Showcase_Demos/                               # [抽屜 9: 三大實戰旗艦展示範例]
│   ├── demo_01_auto_maya_lighting.py                # 實戰一：自然語言命 Maya 自動布光與建模
│   ├── demo_02_auto_cinema_4k.py                    # 實戰二：一鍵驅動好萊塢引擎產出 4K 影片
│   └── demo_03_auto_cad_schematic.py                # 實戰三：一鍵調用 AutoCAD 自動排版接插件
│
├── 10_Releases_and_Handoff/                         # [抽屜 10: 發布包與全軍接力定錨]
│   ├── match_manifest.yaml                          # 萬能超級手交付清單宣告 (門禁互鎖)
│   ├── README.md                                    # 專案頂級使用說明與架構手冊
│   └── handoff.md                                   # 里程碑接力與真理定錨憑證
│
└── 🧪 tests/                                       # 🌟🌟🌟【全軍一級專屬測試大抽屜】🌟🌟🌟
    ├── __init__.py
    ├── conftest.py                                  # 全域測試環境配置與 Mock 夾具庫
    ├── 01_unit_closure/                             # [沙盒 A：極速單元閉環延遲 < 5ms]
    │   ├── test_l1_maya_socket.py
    │   ├── test_l1_blender_bpy.py
    │   ├── test_l1_autocad_com.py
    │   ├── test_l2_fastmcp_gateway.py
    │   ├── test_l3_headless_subproc.py
    │   └── test_l4_vision_coordinates.py
    ├── 02_integration_e2e/                          # [端到端跨通道自動切換與降級驗收]
    │   ├── test_e2e_channel_auto_fallback.py
    │   ├── test_e2e_maya_to_cinema_pipeline.py
    │   └── test_e2e_cad_pinout_export.py
    ├── 03_chaos_challenge/                          # [沙盒 B：1,500 次混沌壓測與 50GB 熔斷]
    │   ├── test_chaos_network_jitter.py
    │   ├── test_chaos_process_crash_kill.py
    │   ├── test_vram_meltdown_50gb.py
    │   └── test_zdr_zero_remnant_audit.py
    ├── 04_fixtures_and_mocks/                       # [測試假數據與軟體模擬環境]
    │   ├── mock_maya_server.py
    │   ├── mock_autocad_app.py
    │   └── sample_screen_frames/
    └── run_all_tests.py                             # [全軍一鍵式總裝全綠驗收啟動器 (Exit 0 門禁)]
```
