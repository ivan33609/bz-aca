---
© 2026 Carlonoscopen, LLC. All rights reserved.
PROPRIETARY AND CONFIDENTIAL — Internal use only.
Unauthorized disclosure, reproduction, or distribution is prohibited.

Document:    Phase 0+1 — Validation Report
Class:       VR (Validation Record)
Version:     1.0
Date:        2026-04-06
Status:      Validation record
Owner:       Carlonoscopen, LLC
Gate/Phase:  PHASE_0_BASELINE_FROZEN + PHASE_1_MATH_KERNEL_FROZEN
---

# Phase 0+1 — Validation Report

**Environment:** Python 3.12.3, pytest 9.0.2, Linux (CPU-only)
**Phase 1 result:** 38 passed, 0 failed
**Combined result (ACA + PNM):** 99 passed, 3 skipped (GPU), 0 failed
**ACA regression:** Zero (61/61 + 3 skipped — identical to G-ACA-2)

---

## 1. Phase 0 Acceptance Verification

| Criterion | Status |
|---|---|
| No unresolved contract ambiguity | ✅ All interfaces defined in PHASE_0_BASELINE_FREEZE.md |
| All core terms defined | ✅ 17-term glossary frozen |
| All subsystem boundaries agreed | ✅ 5 subsystems with scope/does-not columns |
| All non-goals explicit | ✅ 6 non-goals frozen |

## 2. Phase 1 Test Results — Category by Category

### Cartesian ↔ Polar Round-Trip (5/5 PASSED)

| Test | Result |
|---|---|
| `test_round_trip_identity` | PASSED |
| `test_round_trip_negative_values` | PASSED |
| `test_round_trip_zero` | PASSED |
| `test_polar_components_correct` | PASSED |
| `test_rejects_wrong_shape` | PASSED |

### Three-Sphere Projections (3/3 PASSED)

| Test | Result |
|---|---|
| `test_projections_unit_norm` | PASSED |
| `test_degenerate_state_zero_vector` | PASSED |
| `test_sphere3_coupling_view` | PASSED |

### Phase State Construction (2/2 PASSED)

| Test | Result |
|---|---|
| `test_from_cartesian_valid` | PASSED |
| `test_reconstruction_at_construction` | PASSED |

### Metrics (5/5 PASSED)

| Test | Result |
|---|---|
| `test_coherence_bounded` | PASSED |
| `test_resonance_bounded` | PASSED |
| `test_reconstruction_error_zero_at_construction` | PASSED |
| `test_stability_score_positive_for_good_state` | PASSED |
| `test_compute_all_returns_all_metrics` | PASSED |

### Simulator Determinism and Stability (7/7 PASSED)

| Test | Result |
|---|---|
| `test_deterministic_same_seed` | PASSED |
| `test_different_seed_different_results` | PASSED |
| `test_verify_reproducibility` | PASSED |
| `test_step_count_correct` | PASSED |
| `test_metric_trace_extractable` | PASSED |
| `test_stable_transition_no_nan` | PASSED |
| `test_rho_stays_positive` | PASSED |

### Refusal Behavior (9/9 PASSED)

| Test | Result |
|---|---|
| `test_exact_decode_passes_at_construction` | PASSED |
| `test_exact_decode_refuses_on_error` | PASSED |
| `test_approximate_decode_passes_within_threshold` | PASSED |
| `test_approximate_decode_refuses_on_large_error` | PASSED |
| `test_refuses_missing_provenance` | PASSED |
| `test_refuses_unsupported_version` | PASSED |
| `test_refuses_low_coherence` | PASSED |
| `test_drift_check_passes_within_bound` | PASSED |
| `test_drift_check_refuses_excess` | PASSED |

### NaN/Inf Guards (7/7 PASSED)

| Test | Result |
|---|---|
| `test_nan_input_refuses` | PASSED |
| `test_inf_input_refuses` | PASSED |
| `test_neg_inf_input_refuses` | PASSED |
| `test_all_nan_refuses` | PASSED |
| `test_all_inf_refuses` | PASSED |
| `test_nan_in_metrics_does_not_silently_pass` | PASSED |
| `test_extreme_magnitude_handled` | PASSED |

## 3. Phase 1 Acceptance Verification

| Criterion | Status |
|---|---|
| Deterministic seeded runs | ✅ Same seed → identical hash (verified) |
| Stable transition behavior | ✅ 200-step run, no NaN/Inf, rho non-negative |
| Refusal path for invalid decode | ✅ All 6 §13.3 conditions tested |
| Repeatable metrics across runs | ✅ Reproducibility verified via hash |
| All tests green | ✅ 38/38 passed |

## 4. Evidence Boundary

### Validated by this phase

- 5D cartesian ↔ polar round-trip conversion (exact to float precision)
- Three-sphere projections produce unit-norm vectors for non-degenerate inputs
- Degenerate inputs (zero state) produce defined, safe behavior
- NaN and Inf inputs are rejected (fail closed)
- Triadic coherence C matches §8.1 formula
- Phase resonance P matches §8.2 formula
- Reconstruction error εₓ matches §8.3 formula
- Stability score S matches §8.4 formula
- Deterministic seeded simulation is reproducible across runs
- State evolution is stable over 200 steps with default parameters
- All 6 refusal conditions from §13.3 trigger correctly
- Drift detection works within and beyond threshold

### Architecturally supported but not yet validated

- Longer simulation runs (>1000 steps) — Euler error may accumulate
- Non-default dynamics parameters — stability not characterized
- Encode/decode round-trip through codec (Phase 2)
- Runtime materialization decisions (Phase 6)
- Multi-node state distribution (Phase 5)

### Not validated and carries no commitment

- Hardware-tier performance characteristics
- Production workload behavior
- Approximate reconstruction quality under real workloads
- TMTE decision quality
- HRE anchor stability over sessions

---

**End of validation report.**
