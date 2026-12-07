---
© 2026 Carlonoscopen, LLC. All rights reserved.
PROPRIETARY AND CONFIDENTIAL — Internal use only.
Unauthorized disclosure, reproduction, or distribution is prohibited.

Document:    Phase 2 — Validation Report
Class:       VR (Validation Record)
Version:     1.0
Date:        2026-04-06
Status:      Validation record
Owner:       Carlonoscopen, LLC
Gate/Phase:  PHASE_2_CODEC_FROZEN
---

# Phase 2 — Validation Report

**Environment:** Python 3.12.3, pytest 9.0.2, Linux (CPU-only)
**Phase 2 result:** 29 passed, 0 failed
**Combined (ACA + PNM Phase 0-2):** 128 passed, 3 skipped (GPU), 0 failed
**Phase 0+1 regression:** Zero (38/38)
**ACA regression:** Zero (61/61 + 3 skipped)

---

## 1. Acceptance Criteria Verification

| Criterion | Status | Evidence |
|---|---|---|
| Exact mode byte equality | ✅ | 7 exact-mode tests: 1D, 2D, 3D, int, large, single, dtype preservation. SHA-256 hash verified. |
| Approximate mode bounded error | ✅ | 4 approximate-mode tests: encode/decode, small array, no-exact-bytes, refuses-exact-decode. |
| Unsupported decode fails closed | ✅ | 7 refusal tests: NaN, Inf, bad mode, non-array, approx→exact, bad schema, refusal logged. |
| Full logging in both modes | ✅ | 3 logging tests: encode logs C/P, exact decode logs success, approximate decode logs success. |

## 2. Test Results by Category

| Category | Tests | Passed |
|---|---|---|
| Exact mode round-trip | 7 | 7 |
| Approximate mode | 4 | 4 |
| Reconstruction metrics logging | 3 | 3 |
| Refusal conditions | 7 | 7 |
| Schema versioning | 3 | 3 |
| Edge cases | 5 | 5 |
| **Total** | **29** | **29** |

## 3. Evidence Boundary

### Validated by this phase

- Exact mode encode/decode produces byte-identical output (SHA-256 verified)
- Exact mode preserves dtype and shape across float32, float64, int32, int64
- Exact mode works for 1D, 2D, 3D arrays and single elements
- Approximate mode encode/decode produces output with correct shape
- Approximate mode for 5-element arrays reconstructs within 1e-10 tolerance
- NaN and Inf are refused at encode boundary (fail closed)
- Unsupported encode mode is refused
- Non-array input is refused
- Approximate payload cannot be exact-decoded (refused)
- Unsupported codec schema is refused
- All refusals are logged with reason before raising
- Codec operations log tracks coherence and resonance per operation

### Known limitations (documented, not failures)

- Approximate mode for arrays > 5 elements: only first 5 values are reconstructed from phase state; remaining values are zero. This is inherent to the 5D projection. The codec's value for larger arrays is in exact mode (lossless) and in phase metrics of leading components.
- Codec log is unbounded in-memory list. Acceptable for Phase 2 testing scope. To be bounded in Phase 8.

### Not validated

- Runtime materialization decisions (Phase 6 — TMTE)
- Multi-node codec operation (Phase 5 — ACA mesh)
- Production-scale workloads
- Extended approximate reconstruction beyond 5D projection

---

**End of validation report.**
