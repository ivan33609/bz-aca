---
© 2026 Carlonoscopen, LLC. All rights reserved.
PROPRIETARY AND CONFIDENTIAL — Internal use only.

Document:    Phase 6 — Validation Report
Class:       VR (Validation Record)
Date:        2026-04-06
Owner:       Carlonoscopen, LLC
Gate/Phase:  PHASE_6_TMTE_POLICY_FROZEN
---

# Phase 6 — Validation Report

**Phase 6 result:** 21 passed, 0 failed
**Combined:** 221 passed, 3 skipped (GPU), 0 failed

## Acceptance Criteria

| Criterion | Status | Evidence |
|---|---|---|
| All decisions explainable | ✅ | test_reason_not_empty, test_exact_reason_mentions_exact, test_decision_includes_state_features |
| TMTE outperforms static policy | ✅ | test_tmte_avoids_unnecessary_full_decode, test_tmte_cost_savings_over_static |
| No unlogged escalations | ✅ | test_fallback_is_logged — every decision in trace |
| Deterministic fallback | ✅ | test_deterministic — same inputs same output |

## Test Categories (21 tests)

| Category | Tests | Passed |
|---|---|---|
| Decision engine | 4 | 4 |
| Cost model | 5 | 5 |
| Score traces | 4 | 4 |
| Fallback | 2 | 2 |
| Explainability | 3 | 3 |
| Determinism | 1 | 1 |
| Benchmark vs static | 2 | 2 |

## Evidence Boundary

### Validated
- TMTE selects optimal action from {keep_phase, partial, full_decode}
- Exact requirement forces full decode (hard constraint)
- Score traces include Q, L, M, R, J for all 3 actions per decision
- Fallback escalation when quality below threshold (logged, not silent)
- Deterministic: same state + same query → same decision
- TMTE achieves ≤ materialization cost vs always-full-decode over 20-query batch
- All decisions include coherence, resonance, rho, reason string

### Known limitations
- Cost model weights are hand-tuned defaults (not learned)
- Cost model uses relative normalized costs (not real latency measurements)

### Not validated
- HRE integration with TMTE decisions (Phase 7)
- Production workload decision quality
- Learned/adaptive policy weights
