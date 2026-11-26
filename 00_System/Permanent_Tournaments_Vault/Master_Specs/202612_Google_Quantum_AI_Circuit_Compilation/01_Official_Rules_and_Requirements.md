# 🏛️ Official Rules & Competition Requirements Guide (Official Rules and Requirements)
> **Official Tournament Name**：Google Quantum AI - Verifiable Quantum Circuit Compilation  
> **Tournament Code**：Competition 17  
> **Official Portal**：[https://www.kaggle.com/competitions/google-quantum-ai-circuit-compilation](https://www.kaggle.com/competitions/google-quantum-ai-circuit-compilation)  
> **Total Prize Pool**：$150,000 USD  
> **Focus Domain**：Fault-Tolerant Quantum Circuit Compilation & Equivalence Verification  
> **Command Lead**：Xiao-Ke (Agent 24) ✕ Xiao-Liu (Agent 32) ✕ Xiao-Yan (Agent 28)  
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
- **100% Free Entry ($0.00)**: No fee or registration barrier.
- **Solo Participation**: Eligible for single-person entry.
- **Environment**: Kaggle Notebook, offline verification pass.
- **Equivalence Invariant**: Any compilation introducing logical deviation (> 1e-9 error or phase distortion) results in 0 score for that instance.
- **Open Science Clause**: Code and compilation pipelines must be released under open-source license upon winning.

---

## 📐 II. Official Evaluation Metric & Scoring Standard (Evaluation Metric)

- **Official Evaluation Metric**：`Total T-Gate & Qubit Reduction Ratio with 100% Equivalence Proof`
- **Mathematical Formulation**：
$$\text{Score} = \frac{1}{|C|} \sum_{c \in C} \left( \alpha \frac{\text{T\_count}_{\text{orig}}(c)}{\text{T\_count}_{\text{opt}}(c)} + \beta \frac{\text{Qubits}_{\text{orig}}(c)}{\text{Qubits}_{\text{opt}}(c)} \right) \cdot \mathbb{I}(\text{Equivalent}(c_{\text{opt}}, c))$$
Where $C$ is the set of benchmark circuits (Fusion, DQI, FeMoCo), and Equivalence is strictly verified via stabilizer tableau / Z3 SMT.

---

## 📦 III. Dataset Specifications & Submission Schema (Data & Submission Specifications)

- **Test Input Specifications**：
  - Path: `/kaggle/input/google-quantum-ai-circuit-compilation/circuits/ (OpenQASM 3.0 / Qualtran circuit definitions).`
- **Output Deliverable Format**：
  - Format: `Directory of compiled circuits compiled_circuits/ and verification certificate log.`
- **Runtime Environment Constraints**：
  - Platform: Kaggle Notebook (Code Competition)
  - Internet: Offline (Internet Access Disabled)
  - Hardware Limits: Single GPU / CPU, strictly adhering to platform quota and 50GB VRAM circuit breaker!

---

## 🚀 IV. Fast-Track Official Registration Guide (Fast-Track Registration)

1. **Official Registration URL**：[https://www.kaggle.com/competitions/google-quantum-ai-circuit-compilation](https://www.kaggle.com/competitions/google-quantum-ai-circuit-compilation)
2. **Three-Step Registration Procedure**：
   - Step 1: Open the official Kaggle competition page in browser.
   - Step 2: Click 'Join Competition' or 'Understand and Accept Rules' on top right.
   - Step 3: Accept the official terms to complete instant $0.00 Free Solo registration!
