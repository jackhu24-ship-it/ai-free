# 🏛️ Official Rules & Competition Requirements Guide (Official Rules and Requirements)
> **Official Tournament Name**：Google - The Gemma 4 Developer Agent Competition  
> **Tournament Code**：Competition 15  
> **Official Portal**：[https://www.kaggle.com/competitions/gemma-4-developer-agent-competition](https://www.kaggle.com/competitions/gemma-4-developer-agent-competition)  
> **Total Prize Pool**：$110,000 USD  
> **Focus Domain**：Autonomous Coding Agent & SWE-Bench  
> **Command Lead**：Xiao-Liu (Agent 32) ✕ Xiao-Kai (Agent 04) ✕ Xiao-Ke (Agent 24)  
> **Supreme Sovereign Architect**：🎖️ Jack Hu (Ba-Wan) (Solo HITL Sovereign Architect)

---

## 🎖️ I. Eligibility & Hard Invariants (Eligibility & Invariants)

1. **100% Free Entry Invariant ($0.00 / Zero Cost)**：
   - This tournament is completely free and open to developers worldwide, with zero entry fees, no subscriptions, and no paywalls!
2. **100% Solo Participation Invariant (Solo Compliant)**：
   - Official rules explicitly permit Solo Participants to compete individually, claiming all honors and prizes as a single architect!
3. **Official Account Binding**：
   - Authorized via Commander Jack Hu's Google identity on Kaggle, leveraging 30 hours/week free GPU compute directly!
4. **Official Rules Compliance**：
- **100% Free Entry ($0.00)**: No fee or paywall required.
- **Solo Participation**: Eligible for single-person entry (Solo Compliant).
- **Environment**: Kaggle Notebook, strictly offline during test evaluation rerun.
- **Hardware Quota**: Single GPU (T4 / P100) or CPU, max 9 hours execution time.
- **Bonus Track**: $10,000 USD dedicated prize for lightweight models (Gemma E2B / E4B).
- **License**: Code must be open-sourced under an OSI-approved license (Apache 2.0 / MIT).

---

## 📐 II. Official Evaluation Metric & Scoring Standard (Evaluation Metric)

- **Official Evaluation Metric**：`SWE Unit Test Pass Rate & Patch Validity`
- **Mathematical Formulation**：
$$\text{Score} = \frac{1}{N} \sum_{i=1}^{N} \mathbb{I}(\text{PatchValid}(P_i) \land \text{UnitTestsPass}(R_i + P_i))$$
Where $N$ is the number of unseen evaluation GitHub issues, $P_i$ is the agent-generated git patch, and $R_i$ is the target repository baseline.

---

## 📦 III. Dataset Specifications & Submission Schema (Data & Submission Specifications)

- **Test Input Specifications**：
  - Path: `/kaggle/input/gemma-4-developer-agent-competition/tasks.jsonl (contains issue descriptions, repo commit hashes, and base worktrees across fastapi, rich, requests, httpx).`
- **Output Deliverable Format**：
  - Format: `submission.json containing task_id and patch mapped per task.`
- **Runtime Environment Constraints**：
  - Platform: Kaggle Notebook (Code Competition)
  - Internet: Offline (Internet Access Disabled)
  - Hardware Limits: Single GPU / CPU, strictly adhering to platform quota and 50GB VRAM circuit breaker!

---

## 🚀 IV. Fast-Track Official Registration Guide (Fast-Track Registration)

1. **Official Registration URL**：[https://www.kaggle.com/competitions/gemma-4-developer-agent-competition](https://www.kaggle.com/competitions/gemma-4-developer-agent-competition)
2. **Three-Step Registration Procedure**：
   - Step 1: Open the official Kaggle competition page in browser.
   - Step 2: Click 'Join Competition' or 'Understand and Accept Rules' on top right.
   - Step 3: Accept the official terms to complete instant $0.00 Free Solo registration!
