---
© 2026 Carlonoscopen, LLC. All rights reserved.
PROPRIETARY AND CONFIDENTIAL — Internal use only.
Unauthorized disclosure, reproduction, or distribution is prohibited.

Document:    Phase 2 — Failure-Mode Report
Class:       VR (Validation Record)
Version:     1.0
Date:        2026-04-06
Status:      Validation record
Owner:       Carlonoscopen, LLC
Gate/Phase:  PHASE_2_CODEC_FROZEN
---

# Phase 2 — Failure-Mode Report

## 1. Encode Refusal Conditions

| Condition | Trigger | Behavior |
|---|---|---|
| NaN in input | Any NaN in numpy array | ValueError — fail closed |
| Inf in input | Any Inf in numpy array | ValueError — fail closed |
| Non-array input | Input is not np.ndarray | ValueError — fail closed |
| Unsupported mode | Mode not in ("exact", "approximate") | ValueError — fail closed |

## 2. Decode Refusal Conditions

| Condition | Trigger | Behavior |
|---|---|---|
| Unsupported codec schema | `codec_schema` not in SUPPORTED_SCHEMAS | RefusalError — logged and raised |
| Exact decode of approximate payload | `payload.mode != "exact"` | RefusalError — logged and raised |
| Missing exact bytes | `_exact_bytes is None` in exact mode | RefusalError — logged and raised |
| Hash mismatch after decode | SHA-256 of decoded bytes ≠ stored hash | RefusalError — logged and raised |
| Low coherence in approximate decode | Triadic coherence below threshold | RefusalError via validate_state_integrity |

## 3. Known Limitations

| Limitation | Severity | Resolution Phase |
|---|---|---|
| Approximate reconstruction limited to first 5 elements | Medium | Future (extended projection) |
| Codec log unbounded | Low | Phase 8 (Enterprise) |
| No streaming encode/decode | Low | Future if needed |

---

**End of failure-mode report.**
