# SPEC-AI-PROVENANCE: PG-MOD-AI-PROVENANCE-GATE 規範白皮書

## 一、 模組概覽
- **模組代號**：PG-MOD-AI-PROVENANCE-GATE
- **領域**：EDGE_PHYSICS / ZDR_GOVERNANCE
- **Tier**：SS-TIER
- **合規**：Pure ASCII (Sec 3.4.24)
- **狀態**：PROVENANCE-READY

## 二、 四圖一表白皮書

### 圖一：系統總體拓撲圖 (diagrams/01_topology.mmd)
請參閱 diagrams/01_topology.mmd

### 圖二：全生命週期時序圖 (diagrams/02_sequence.mmd)
請參閱 diagrams/02_sequence.mmd

### 圖三：動態數值與阻尼狀態圖 (diagrams/03_state_damping.mmd)
請參閱 diagrams/03_state_damping.mmd

### 圖四：安全邊界與顯存熔斷圖 (diagrams/04_security_boundary.mmd)
請參閱 diagrams/04_security_boundary.mmd

### 表一：全階段資源調配與防禦矩陣表

| 執行階段 | 核心組件 | 算力與顯存預算 | 安全防禦與阻尼機制 | 門禁驗收指標 |
| :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | runner._phase1_ingress | CPU / Host RAM <= 64 MB | 邊界長度檢查、NaN/Inf 過濾、50GB VRAM 水位探測 | 超過 50GB 立即觸發熔斷 |
| **Phase 2: Staging** | runner._phase2_staging | Pinned GPU Buffer <= 128 MB | 鏡像沙盒隔離區分配，禁止跨執行緒指標共享 | 零記憶體洩漏 |
| **Phase 3: Compute** | burstiness_triton.py | GPU SRAM / Tensor Core | 困惑度變異數 + 序列特徵融合；短文本啟用 1.35x 剛性阻尼 | 單區塊算子延遲 <= 1.85 us |
| **Phase 4: Governance** | zdr_audit.py | Host Audit Ring | 2-Pass ZDR (0xAA -> 0x00) 物理覆寫並簽發收執 | 殘留位元組驗證為 0x00 |

## 三、_tensor 簽名規格
- `log_probs`: torch.Tensor [Batch, Seq_Len], dtype=torch.float32, device=cuda
- `seq_scores`: torch.Tensor [Batch], dtype=torch.float32, device=cuda
- `valid_lengths`: torch.Tensor [Batch], dtype=torch.int32, device=cuda
- `out_ai_prob`: torch.Tensor [Batch], dtype=torch.float32, device=cuda