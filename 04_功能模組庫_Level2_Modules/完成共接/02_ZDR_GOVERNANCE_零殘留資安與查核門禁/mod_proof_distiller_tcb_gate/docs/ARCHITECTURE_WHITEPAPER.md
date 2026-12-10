# PG-MOD-87-PROOF-DISTILLER (`MOD_PROOF_DISTILLER_TCB_GATE`) :: 四圖一表架構白皮書

> **模組番號**：`PG-MOD-87-PROOF-DISTILLER`（別名 `MOD_PROOF_DISTILLER_TCB_GATE`）
> **核心理念**：神經符號分離（92% AI 搜索 × 極小確定性 TCB 內核驗證）＋ 德布魯因準則（de Bruijn Criterion）＋ Curry-Howard 失敗型別合約 ＋ 8% 統帥主權硬門禁。

---

## 一、系統拓撲圖 (`01_topology.mmd`)
```mermaid
graph TD
    U[Commander 8pct Spec Baseline] --> P1[Phase 1: SHA-256 Spec Lock]
    AI[AI 92pct Proof Search] --> P2[Phase 2: Track B TCB Kernel]
    P1 --> P2
    subgraph TCB_KERNEL [Minimal Trusted Computing Base]
        K1[Axiom Whitelist & Keyword Guard]
        K2[Proof DAG Cycle & Compression]
        K3[Curry-Howard Type Contract Gate]
        K4[50GB VRAM Fuse & 1.35x Damping]
    end
    P2 --> K1
    P2 --> K2
    P2 --> K3
    P2 --> K4
    K1 --> P3[Phase 3: 3-Box Decision Brief]
    K2 --> P3
    K3 --> P3
    K4 --> P3
    P3 -->|Confidence >= 0.95 & Clean| PASS[PASS_AUTO_APPROVED]
    P3 -->|Violation or < 0.95| HITL[HITL_APPROVAL_REQUIRED_8PCT_GATE]
    PASS --> P4[Phase 4: Pre-ZDR Distill + 3-Pass ZDR + WORM]
    HITL --> P4
```

## 二、生命週期時序圖 (`02_sequence.mmd`)
```mermaid
sequenceDiagram
    participant C as Commander (8pct Gate)
    participant A as Track A Runner
    participant B as Track B TCB Kernel
    participant H as HUD 9091 Telemetry

    C->>A: Submit Spec Baseline + AI Proof Trace
    A->>B: verify_spec_baseline(SHA-256)
    A->>B: audit_axioms_and_keywords(Whitelist)
    A->>B: analyze_proof_dag(Kahn Cycle Check + Key Lemmas)
    A->>B: verify_type_contract(Curry-Howard Gate)
    B-->>A: TCBVerdict(passed, confidence, damping, reasons)
    A->>A: Build 3-Box Brief & Pre-ZDR Zero-PII Rule
    A->>B: execute_3pass_zdr_wipe(0xAA -> 0x55 -> 0x00)
    B-->>A: residual_mb = 0.00
    A-->>H: Emit hud_telemetry_payload (WORM Receipt)
    A-->>C: Return ProofDistillerResult
```

## 三、狀態機與剛性阻尼轉移圖 (`03_state_damping.mmd`)
```mermaid
stateDiagram-v2
    [*] --> INGRESS_LOCK
    INGRESS_LOCK --> TCB_AUDIT
    TCB_AUDIT --> HARD_STOP_VRAM_FUSE: VRAM >= 50.0 GB
    TCB_AUDIT --> HITL_8PCT_GATE: Drift / Smuggling / Cycle / Contract Fail (1.35x Damping)
    TCB_AUDIT --> PASS_AUTO_APPROVED: Clean & Confidence >= 0.95
    PASS_AUTO_APPROVED --> ZDR_WIPE_WORM
    HITL_8PCT_GATE --> ZDR_WIPE_WORM
    HARD_STOP_VRAM_FUSE --> ZDR_WIPE_WORM
    ZDR_WIPE_WORM --> [*]
```

## 四、縱深防禦隔離圖 (`04_safety_boundaries.mmd`)
```mermaid
graph LR
    subgraph UNTRUSTED [Untrusted 92pct AI Output]
        RAW[Raw Proof / Candidate Code]
    end
    subgraph ISOLATED_TCB [Deterministic TCB Kernel]
        HASH[SHA-256 Spec Lock]
        AX[Axiom Whitelist]
        DAG[Kahn Termination Check]
        TC[Type Contract Gate]
    end
    subgraph SOVEREIGN_8PCT [8pct Sovereign Boundary]
        BRIEF[3-Box Brief]
        ZDR[3-Pass ZDR 0.00 MB]
        WORM[WORM SHA-256 Receipt]
    end
    RAW --> HASH --> AX --> DAG --> TC --> BRIEF --> ZDR --> WORM
```

## 五、全維度防禦與不變量對照表 (`TABLE_01_DEFENSE_MATRIX.md`)

| 防禦層級 | 威脅向量 | 確定性執行機制 | 硬紅線門檻 | 處置動作 |
| :--- | :--- | :--- | :--- | :--- |
| L1 起點定錨 | 定義漂移 (Definition Drift) | 基礎命題 SHA-256 基線比對 | 64 位元精確吻合 | 觸發 1.35x 阻尼並鎖入 8% HITL 閘門 |
| L2 公理把關 | 公理偷渡 (`sorry`/`unsafe`/隱藏公理) | 禁詞掃描 ＋ `#print axioms` 白名單差集 | 0 未授權公理 | 觸發 1.35x 阻尼並鎖入 8% HITL 閘門 |
| L3 停機檢查 | 無限遞迴作弊 (`def fake := fake`) | Kahn 拓撲排序 ＋ 自迴圈偵測 | DAG 0 環路 | 觸發 1.35x 阻尼並鎖入 8% HITL 閘門 |
| L4 型別合約 | 多 AI 接力幻覺漂移 | Curry-Howard 欄位型別與數值不變量檢核 | 0 合約違規 | 打回重算並呈報 8% HITL 閘門 |
| L5 硬體熔斷 | VRAM 暴衝失控 | 審計前顯存邊界檢查 | `< 50.0 GB` | `HARD_STOP_VRAM_FUSE` 立即停機 |
| L6 零殘留 | 機密與推導草稿殘留 | 軍規 3-Pass ZDR (`0xAA->0x55->0x00`) | 精確 `0.00 MB` | 簽發不可篡改 WORM SHA-256 收執 |
