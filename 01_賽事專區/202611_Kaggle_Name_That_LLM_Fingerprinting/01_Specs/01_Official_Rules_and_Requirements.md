# 🏛️ Official Rules & Competition Requirements Guide (Official Rules and Requirements)
> **Official Tournament Name**：Name That LLM: Language Model Output Fingerprinting Challenge  
> **Tournament Code**：Competition 18  
> **Official Portal**：[https://www.kaggle.com/competitions/name-that-llm](https://www.kaggle.com/competitions/name-that-llm)  
> **Total Prize Pool**：$50,000 USD  
> **Focus Domain**：Authorship Attribution & Stylometric Model Fingerprinting  
> **Command Lead**：Xiaomi (Agent 02) ✕ Xiao-Wei (Agent 25) ✕ Xiao-Kai (Agent 04)  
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
- **Solo Participation**: Strictly allows solo single-person entry.
- **18 Candidate Models**:
  - OpenAI: `gpt-5.5`, `gpt-5.6-luna`, `gpt-5.6-sol`, `gpt-5.6-terra`, `gpt-6-astra`
  - Google: `gemini-3.1-pro-preview`, `gemini-3.6-flash`, `gemini-3.7-flash`, `gemini-3.8-flash`
  - Anthropic: `claude-fable-5`, `claude-opus-4-6`, `claude-opus-4-8`, `claude-opus-5`, `claude-sonnet-5`
  - Qwen: `qwen3.8-max`
  - ZAI: `glm-5.3`, `glm-5.3-flash`
  - Moonshot AI: `kimi-k3`
- **Format**: Code competition submitting Kaggle notebook.
- **Environment**: Offline during scoring rerun, 9 hours GPU/CPU runtime limit.
- **Submission Output**: Must write `submission.parquet` to working root.

---

## 📐 II. Official Evaluation Metric & Scoring Standard (Evaluation Metric)

- **Official Evaluation Metric**：`Balanced Accuracy across 18 Candidate Frontier LLMs`
- **Mathematical Formulation**：
$$\text{Balanced Accuracy} = \frac{1}{18} \sum_{k=1}^{18} \frac{\left| \{ i : y_i = k \land \hat{y}_i = k \} \right|}{\left| \{ i : y_i = k \} \right|}$$
Where $y_i$ is true authoring LLM and $\hat{y}_i$ is predicted model label for test passage $i$.

---

## 📦 III. Dataset Specifications & Submission Schema (Data & Submission Specifications)

- **Test Input Specifications**：
  - Path: `/kaggle/input/competitions/name-that-llm/test.csv (contains id and passage with 40-250 words text).`
- **Output Deliverable Format**：
  - Format: `submission.parquet with columns id and model (matching one of 18 candidate labels).`
- **Runtime Environment Constraints**：
  - Platform: Kaggle Notebook (Code Competition)
  - Internet: Offline (Internet Access Disabled)
  - Hardware Limits: Single GPU / CPU, strictly adhering to platform quota and 50GB VRAM circuit breaker!

---

## 🚀 IV. Fast-Track Official Registration Guide (Fast-Track Registration)

1. **Official Registration URL**：[https://www.kaggle.com/competitions/name-that-llm](https://www.kaggle.com/competitions/name-that-llm)
2. **Three-Step Registration Procedure**：
   - Step 1: Open the official Kaggle competition page in browser.
   - Step 2: Click 'Join Competition' or 'Understand and Accept Rules' on top right.
   - Step 3: Accept the official terms to complete instant $0.00 Free Solo registration!
