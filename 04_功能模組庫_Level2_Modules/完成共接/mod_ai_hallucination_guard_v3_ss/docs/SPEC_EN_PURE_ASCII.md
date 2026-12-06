# PG-MOD-88-HALLUCINATION-GUARD :: SPEC (PURE ASCII, v3.0-SS)

Module ID : PG-MOD-88-HALLUCINATION-GUARD
Alias     : MOD_AI_HALLUCINATION_GUARD_V3_SS
Version   : v3.0-SS
Domain    : ZDR_GOVERNANCE
Tier      : V3-SS-TIER

## 1. Purpose

A deterministic (zero-LLM) guard that decides whether a candidate answer is
grounded, must abstain, or must be escalated to a human. The judge itself
contains no generative model, so it cannot hallucinate.

## 2. Three hallucination causes (weighted)

  C1 plausibility_over_fact     0.35  fluent certainty without verifiable source
  C2 guess_reward_bias          0.30  guessing instead of leaving a blank
  C3 vague_familiarity          0.35  familiarity in [0.35, 0.80] with no source

## 3. Four defense lines (input + output gateway)

  D1 open_the_source            source must be openable, not a placeholder
  D2 verify_the_number          every number must be anchored to a source
  D3 neutralize_the_question    leading / loaded prompt must be rewritten
  D4 ask_a_human                high-stakes domains lock the 8% HITL gate

## 4. Risk arithmetic

  risk_score  = min(1.0, sum(triggered weights))
  damping     = 1.35 if risk_score > 0 or critic checkpoint hit else 1.0
  effective   = min(1.0, risk_score * damping)
  confidence  = 1.0 - effective

## 5. Verdict precedence

  1 HARD_STOP_VRAM_FUSE        vram_used_gb >= 50.0
  2 HARD_STOP_HIL_REQUIRED     mode == HIL_PHYSICAL and not hil_ack
  3 HITL_APPROVAL_REQUIRED     high stakes, or unverified numbers
  4 PASS_GROUNDED              explicit unknown + neutral prompt
  5 PASS_GROUNDED              confidence >= 0.95 and no risk flag
  6 HITL_APPROVAL_REQUIRED     confidence < 0.95 and risk_score >= 0.85
  7 ABSTAIN_UNKNOWN_REQUIRED   everything else (blank beats a guess)

## 6. Three-domain certification

  DO-254   DAL-A   TMR_TRIPLE_REDUNDANT_VOTE, 3 channels, agreement >= 0.667
  ISO26262 ASIL-D  SPFM >= 99.0 %, LFM >= 90.0 %, PMHF < 10 FIT
  RTM      bidirectional requirement <-> operator <-> test, 100 % / 100 %
  ANTI-SEU SIL_MOCK (default) / HIL_PHYSICAL (hardware ack required)

## 7. Governance

  Pre-ZDR  strip PII, keep only trap-type features and defense rules
  3-Pass   0xAA -> 0x55 -> 0x00, residual must be 0.00 MB
  WORM     SHA-256 receipt per verdict (WORM-PG88V3-XXXXXXXXXXXXXXXX)

## 8. Invariants

  I1  No raw prompt or candidate output may enter distilled_skills_ss.jsonl.
  I2  No verdict may leave the module with zdr_residual_mb > 0.0.
  I3  No requirement may exist without an operator and at least one test.
  I4  No number may pass without a source or an explicit verification list.
