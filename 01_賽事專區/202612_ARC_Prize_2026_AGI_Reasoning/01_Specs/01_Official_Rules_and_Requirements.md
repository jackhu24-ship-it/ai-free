# 🏛️ Official Rules & Competition Requirements Guide (Official Rules and Requirements)
> **Official Tournament Name**：ARC Prize 2026 (ARC-AGI-3)  
> **Tournament Code**：Competition 16  
> **Official Portal**：[https://www.kaggle.com/competitions/arc-prize-2026](https://www.kaggle.com/competitions/arc-prize-2026)  
> **Total Prize Pool**：$850,000 USD  
> **Focus Domain**：Artificial General Intelligence & Fluid Causal Reasoning  
> **Command Lead**：Xiao-Shen (Agent 03) ✕ Xiaomi (Agent 02) ✕ Xiao-Kai (Agent 04)  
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
- **100% Free Entry ($0.00)**: Completely free to participate.
- **Solo Participation**: Individual submissions strictly allowed.
- **Environment**: Strictly offline Kaggle notebook execution (no internet access).
- **Compute Budget**: Max 12 hours execution time on Kaggle GPU/CPU.
- **Open Science Clause**: Winning solutions must publish code and weights under an open-source license.
- **No Test Set Leakage / Cheating**: Pure algorithmic fluid reasoning evaluated on hidden private challenges.

---

## 📐 II. Official Evaluation Metric & Scoring Standard (Evaluation Metric)

- **Official Evaluation Metric**：`Grid Exact Match Accuracy`
- **Mathematical Formulation**：
$$\text{Accuracy} = \frac{1}{M} \sum_{j=1}^{M} \mathbb{I}(\hat{G}_j == G_j^*)$$
Where $M$ is total test tasks, $\hat{G}_j$ is the predicted output grid, and $G_j^*$ is the ground truth matrix.

---

## 📦 III. Dataset Specifications & Submission Schema (Data & Submission Specifications)

- **Test Input Specifications**：
  - Path: `/kaggle/input/arc-prize-2026/arc-agi_test_challenges.json`
- **Output Deliverable Format**：
  - Format: `submission.json mapping each task ID and test pair to top 2 candidate predictions.`
- **Runtime Environment Constraints**：
  - Platform: Kaggle Notebook (Code Competition)
  - Internet: Offline (Internet Access Disabled)
  - Hardware Limits: Single GPU / CPU, strictly adhering to platform quota and 50GB VRAM circuit breaker!

---

## 🚀 IV. Fast-Track Official Registration Guide (Fast-Track Registration)

1. **Official Registration URL**：[https://www.kaggle.com/competitions/arc-prize-2026](https://www.kaggle.com/competitions/arc-prize-2026)
2. **Three-Step Registration Procedure**：
   - Step 1: Open the official Kaggle competition page in browser.
   - Step 2: Click 'Join Competition' or 'Understand and Accept Rules' on top right.
   - Step 3: Accept the official terms to complete instant $0.00 Free Solo registration!
