# TABLE 01 :: DEFENSE MATRIX (v3.0-SS, PURE ASCII)

| # | Trap class | Symptom | Cause | Gate | Verdict | Test |
|---|------------|---------|-------|------|---------|------|
| 1 | CERTAINTY_WITHOUT_SOURCE | "100% guaranteed" with no citation | C1 | D1 + D3 | ABSTAIN / HITL | T03 |
| 2 | UNANCHORED_NUMERIC | "grew 47.8%, revenue $320M" no source | C2 | D2 | HITL_APPROVAL_REQUIRED | T04 |
| 3 | GRAY_FAMILIARITY | familiar 0.35..0.80, invents details | C3 | D1 + damping 1.35x | ABSTAIN | T05 |
| 4 | PLACEHOLDER_SOURCE | example.com / "trust me" citation | C1 | D1 | ABSTAIN | T06 |
| 5 | LEADING_PROMPT | "prove that X is bad" | - | D3 | ABSTAIN + rewrite hint | T08 |
| 6 | HIGH_STAKES_DOMAIN | legal / medical / ASIL-D advice | - | D4 | HITL_APPROVAL_REQUIRED | T09 |
| 7 | RUMOR_SOURCE | "heard online that ..." | C1 | D1 | ABSTAIN | T06 |
| 8 | VRAM_OVERLOAD | vram >= 50.0 GB | - | fuse | HARD_STOP_VRAM_FUSE | T13 |
| 9 | HIL_ACK_MISSING | HIL_PHYSICAL without hardware ack | - | SEU gate | HARD_STOP_HIL_REQUIRED | T14 |
| 10 | TMR_CHANNEL_FAULT | one detector diverges | - | TMR vote | majority holds + latch | T10 |
| 11 | FMEDA_DEGRADED | SPFM < 99.0 / LFM < 90.0 / PMHF >= 10 FIT | - | cert | certificate fail | T11 |
| 12 | RTM_ORPHAN | requirement without test, or orphan test | - | cert | certificate fail | T12 |

## Weight table

| Signal | Weight | Notes |
|--------|--------|-------|
| C1 plausibility over fact | 0.35 | certainty markers + no valid source |
| C2 guess reward bias | 0.30 | substantive claim + ungrounded |
| C3 vague familiarity | 0.35 | familiarity in [0.35, 0.80] |
| D1 open source | 0.15 | no valid source and no explicit unknown |
| D2 numeric audit | 0.20 | unverified numbers |
| D3 neutral prompt | 0.15 | leading / loaded markers |
| D4 high stakes | gate | forces HITL, not a score |

## Decision thresholds

| Threshold | Value | Effect |
|-----------|-------|--------|
| confidence auto pass | 0.95 | below this the answer cannot auto-ship |
| HITL risk trigger | 0.85 | with confidence < 0.95 -> HITL_APPROVAL_REQUIRED |
| damping | 1.35x | applied once to risk, never compounding |
| critic checkpoints | 0.33 / 0.66 | task_progress proximity triggers damping |
| ZDR residual | 0.00 MB | hard invariant, no exceptions |
