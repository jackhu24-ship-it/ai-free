# SPECIFICATION WHITE PAPER: PG-MOD-77 ROLE-LEVEL TOOL BINDING & DETERMINISTIC IMMUTABILITY SENTINEL

> **Document Version**: `v1.0.0-SOVEREIGN-SPEC-FIRST`  
> **Classification**: PHANToM Grid Central Sovereign Architecture Specification  
> **Module ID**: `PG-MOD-77-ROLE-GATE-SENTINEL` (`MOD_77_ROLE_GATE_SENTINEL`)  
> **Domain**: `ZDR_GOVERNANCE` / `ORCHESTRATOR`  
> **Approved By**: Supreme Sovereign Jack Hu ✕ Commander Xiaomi  

---

## 1. Executive Summary & Problem Formulation
In multi-agent collaborative engineering pipelines, prompt-based constraints are inherently probabilistic and susceptible to context drift, hallucination, or adversarial jailbreaks. When an evaluation or auditing agent unintentionally modifies source code or specifications, the integrity of the verification pipeline is irreversibly compromised.

`PG-MOD-77-ROLE-GATE-SENTINEL` converts probabilistic boundaries into deterministic physical gates by operating across two complementary architectural planes:
1. **Tool Binding Layer (API Schema Interceptor)**: Physically modifies the tool registry exposed to LLM agents based on role whitelist policies. Disallowed tools (e.g., `write_code`, `patch_file`, `git_push`) are excluded from JSON schemas, causing unauthorized invocations to fail closed.
2. **Handoff State Machine Layer (Deterministic Git & RAM Disk Sentinel)**: Executes deterministic Python/Rust verification wrappers before and after task transitions. Any file modification during read-only verification phases triggers scoped rollback and logs a security violation without requiring human intervention.

---

## 2. Core Operational Pillars

### 2.1 Four-Phase Role Whitelist Policy
- **Phase 1 (Architecture & Specification)**: Read-only codebase access; write operations strictly constrained to `docs/` and specification white papers.
- **Phase 2 (Dual-Track Implementation)**: Read/write permissions locked inside the target module folder (`04_功能模組庫_Level2_Modules/MOD_XX_*/`). Hard-blocked from root configurations, git commit/push, and central routing registries.
- **Phase 3 (Blackbox Verification & Test Task Audit)**: Pure read-only filesystem access. Test output, temporary binaries, and coverage reports forced into volatile RAM Disk (`R:\` or Memory-Mapped Temp Sandbox). Any untracked file or modification in the codebase triggers immediate rollback.
- **Phase 4 (Customs Clearance & Sovereign Landing)**: Exclusively managed by Commander Xiaomi. Responsible for WORM audit hash generation, Git signed commit, and SSOT `handoff.md` registration.

### 2.2 Scoped Path Rollback Invariant
To prevent destructive side-effects, rollbacks must never execute global wipeouts (`git clean -fd .`). All verification and checkout commands are strictly bounded to the target module path:
$$\text{Target Scope} = \text{Path}(\text{04\_功能模組庫\_Level2\_Modules/MOD\_XX\_*/})$$
Any unauthorized mutation outside this scope raises a `SECURITY_CROSS_TAMPERING_ALARM`.

### 2.3 RAM Disk Sensing & 3-Pass ZDR DoD Cleansing
1. Detects `R:\phantom_gate_tmp\` availability.
2. If absent, provisions a volatile memory-backed directory via Python `tempfile.TemporaryDirectory`.
3. Post-execution, executes 3-Pass ZDR overwrite pattern:
   $$\text{Pass 1: } \mathtt{0xAA} \longrightarrow \text{Pass 2: } \mathtt{0x55} \longrightarrow \text{Pass 3: } \mathtt{0x00}$$
   Guaranteeing zero residual artifacts ($0.00\,\text{MB}$).

---

## 3. Full-Chain Data Contract & Operator Alignment Table

| Phase & Role | Target Entity | Tool Whitelist | Hard Blocked Tools | Target Scope Boundary | Violation Response | Residual Policy |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Architecture Spec** | Deep Causal Officer (小深) | `read_file`, `list_dir`, `search_code`, `write_doc` | `write_code`, `delete_file`, `exec_shell`, `git_commit` | `docs/*.md`, `SPEC_WHITE_PAPER.md` only | Schema Rejection (ToolNotFound) | 0.00 MB in RAM |
| **Phase 2: Core Impl** | Kernel & Assembly Pioneers (小克 / 小開) | `read_file`, `write_file`, `patch_file`, `cargo`, `python` | `git_push`, `delete_repo`, `root_config_edit` | Bounded to `04_功能模組庫_Level2_Modules/MOD_XX_*/` | Scoped File Quarantine | Workspace Local |
| **Phase 3: Verification** | Chief Engineering Commander (小馬) | `read_file`, `run_pytest`, `git_status`, `git_diff`, `calc_sha256` | `write_file`, `patch_file`, `delete_file`, `sed`, `awk` | Read-Only across repository; Temp forced to `R:\phantom_gate_tmp\` | Instant Scoped Rollback (`git checkout -- <scoped>`) | 3-Pass ZDR (0.00MB) |
| **Phase 4: Customs Signing** | Commander Xiaomi (海關署長) | `git_commit`, `pawn_sync`, `zdr_verify`, `registry_elevate` | Arbitrary unlogged file mutations | Central Root Registry & `handoff.md` | Audit Alarm & Rollback | WORM Signed Sealed |
