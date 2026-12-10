# PHANToM Grid :: Automotive ASIL-D Electrical & Telemetry Defense Matrix
> **Document Serial**: `STD-ASIL-D-ELECTRICAL-TELEMETRY-MATRIX`  
> **Applicable Modules**: `PG-MOD-HW-INTERCEPTOR` / `PG-MOD-27-HARNESS` / `PG-MOD-28-KICAD`  
> **Functional Safety Target**: ISO 26262 ASIL-D (SPFM $\ge 99\%$, LFM $\ge 90\%$)  
> **SSOT Master Path**: `G:\我的雲端硬碟\260803_opencode\04_功能模組庫_Level2_Modules\MOD_HARNESS_ENGINE\docs\TABLE_01_DEFENSE_MATRIX.md`  
> **Acceptance Standard**: Pure ASCII (`LEX_ASCII_SOVEREIGN_ONLY`), Deterministic Hard Real-Time, Four Hard Gates Closure, 2-Pass ZDR Memory Purge (0.00MB Residual)  

---

## 🏛️ 全階段硬體電氣與通訊防禦矩陣表 (Four-Phase Defense Matrix)

| 執行階段 (Phase) | 核心防禦算子與單元 (Module / Kernel) | 監控物理量與通訊協定 (Metrics / Bus Spec) | 致命故障模式 (Failure Modes / ISO 26262) | 硬門禁驗收指標 (Hard Gate Criteria) | 剛性阻尼與熔斷自愈動作 (Damping & Recovery Action) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress**<br>*(合約校驗與邊界哨口)* | `PinoutContractGuard`<br>`FrameIngressFilter` | • CAN-FD / SPI / UART 暫存器合約<br>• 供電軌輸入（$3.3\text{V}/5.0\text{V}/12\text{V}/24\text{V}$）<br>• 指令鮑率、端子極性與 CRC32 校驗 | • 接腳懸空（Dangling Pin）<br>• 極性反接、短路突波<br>• 非法輸入幀或非 ASCII 字元污損 | **Gate 1: Contract Integrity**<br>• 100% 腳位與合約連通無孤立節點<br>• CRC32 錯誤率 $= 0$<br>• 格式無例外中斷且型態 100% 匹配 | • 自動注入弱拉/下拉電阻宣告補償懸空<br>• 啟動輸入端 TVS 突波吸收保護<br>• 阻斷非法二進位幀並記錄至日誌 |
| **Phase 2: Staging**<br>*(零拷貝緩衝與硬體握手)* | `RingBufferDMAEngine`<br>`BusJitterGuard` | • 零拷貝暫存環形池（DMA Buffer）<br>• 通訊抖動（Jitter $\le 2.0\text{ms}$）<br>• 控制器心跳訊號（Heartbeat $\le 10\text{ms}$） | • OS 排程延遲導致封包堆疊<br>• 匯流排競爭（CAN Bus-Off）<br>• 環形緩衝區溢位（Buffer Overflow） | **Gate 2: Timing & Determinism**<br>• 握手延遲 $\le 1.85\mu\text{s}$<br>• 抖動標準差 $\le 0.15\mu\text{s}$<br>• 緩衝區使用率 $\le 65\%$ | • 觸發 $1.35\times$ 剛性時間/幾何阻尼<br>• 切換至高優先級 DMA 專屬通道<br>• 緩衝區自動分頁重對齊 |
| **Phase 3: Compute**<br>*(實體驅動與物理防衛)* | `ElectricalDropEngine`<br>`TorqueMeltdownGuard` | • 導線回路電壓降（$\Delta V$）<br>• 致動器關節扭矩（$\tau_{\text{joint}}$）<br>• 分流採樣電流（$I_{\text{peak}}$）<br>• 接面工作溫升（$T \le 85.0^\circ\text{C}$） | • 導線壓降過大（$> 0.50\text{V}$）<br>• 馬達堵轉、扭矩暴衝（$> 85.0\text{Nm}$）<br>• 瞬態過電流或熱衰竭溫升超標 | **Gate 3: ASIL-D Meltdown Hard Trip**<br>• $\Delta V \le 0.50\text{V}$ 壓降硬門禁<br>• $\tau_{\text{joint}} \le 85.0\text{Nm}$ 扭矩上限<br>• 控制迴圈延遲 $\le 1.85\mu\text{s}$<br>• 零未捕獲硬體中斷例外 | • 啟動 $1.35\times$ 導體截面/線徑阻抗補償<br>• 硬熔斷執行：扭矩 $> 85\text{Nm}$ 或壓降 $> 0.5\text{V}$ 時，0.5ms 內 ASIL-D 實體繼電器斷路（E-STOP Latched）<br>• 發送機械抱閘鎖死命令 |
| **Phase 4: Governance**<br>*(殘留銷毀與審計固化)* | `ZDRPhysicalWiper`<br>`WORMAuditSentinel` | • 暫存器 / SRAM / 緩衝區殘留量<br>• 雙向覆寫模式（`0xAA` $\rightarrow$ `0x00`）<br>• WORM 防偽 SHA-256 數位收執 | • SRAM 殘留電荷洩漏機敏數據<br>• 0-byte 殭屍報告或測試偽造<br>• WORM 收執校驗碼與母庫指紋失配 | **Gate 4: 2-Pass ZDR Memory Purge**<br>• 實體覆寫 2 次，殘留 $= 0.00\text{MB}$<br>• WORM-HIL 收執格式 100% 吻合<br>• 物理放電清零確認回執落盤 | • 強制重覆執行物理暫存器清零<br>• 簽發不可篡改之 `WORM-HIL-[TOKEN]` 收執並上鎖保險庫<br>• 鎖死外部匯流排輸出閘門，靜候人工 HITL 復歸 |

---

## ⚡ 車規關鍵物理防禦常數與硬熔斷邊界 (Constants & Critical Boundaries)

$$\Delta V_{\max} \le 0.50\text{V} \quad \text{(導線與迴路最大容許壓降)}$$

$$\tau_{\text{trip}} > 85.0\text{Nm} \quad \text{(ASIL-D 關節負載實體扭矩斷路閾值)}$$

$$t_{\text{latency}} \le 1.85\mu\text{s} \; (1850.0\text{ns}) \quad \text{(硬即時控制迴圈與通訊延遲門檻)}$$

$$\text{Scalar}_{\text{damping}} = 1.35\times \quad \text{(動態剛性抑制阻尼躍遷係數，當 Jitter } > 2.0\text{ms)}$$

$$R \ge 3 \times \text{OD (Outer Diameter)} \quad \text{(線束最小彎曲半徑防護)}$$

$$\text{Residual}_{\text{ZDR}} = 0.00\text{MB} \quad \text{(2-Pass 實體清零殘留指標，Pass 1: 0xAA } \rightarrow \text{ Pass 2: 0x00)}$$
