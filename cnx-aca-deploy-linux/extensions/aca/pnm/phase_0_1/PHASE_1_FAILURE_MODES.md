---
© 2026 Carlonoscopen, LLC. All rights reserved.
PROPRIETARY AND CONFIDENTIAL — Internal use only.
Unauthorized disclosure, reproduction, or distribution is prohibited.

Document:    Phase 1 — Failure-Mode Report
Class:       VR (Validation Record)
Version:     1.0
Date:        2026-04-06
Status:      Validation record
Owner:       Carlonoscopen, LLC
Gate/Phase:  PHASE_1_MATH_KERNEL_FROZEN
---

# Phase 1 — Failure-Mode Report

## 1. Purpose

This report documents all known failure modes, invalid states,
refusal triggers, and degenerate conditions in the Phase 1
mathematical kernel. It is a required output per the RSP
Phase 1 specification.

---

## 2. Refusal Conditions (from §13.3)

All six refusal conditions from the Internal Developer Handoff
are implemented and tested. Each triggers a `RefusalError` with
a logged reason and structured details.

| # | Condition | Trigger | Behavior |
|---|---|---|---|
| R-1 | Exact mode, byte equality not guaranteed | Reconstruction error > 1e-10 | RefusalError: `exact_mode_reconstruction_not_byte_equal` |
| R-2 | Reconstruction error exceeds threshold | εₓ > configured threshold (default 1e-3) | RefusalError: `reconstruction_error_exceeds_threshold` |
| R-3 | Coherence below minimum | C < configured minimum (default -0.5) | RefusalError: `coherence_below_minimum_admissible` |
| R-4 | Drift exceeds maximum bound | ‖X_current − X_reference‖₂ > threshold (default 0.5) | RefusalError: `drift_exceeds_maximum_bound` |
| R-5 | Source provenance missing | `metadata.provenance` is empty string | RefusalError: `source_provenance_missing` |
| R-6 | Unsupported representation version | `metadata.version` not in supported set | RefusalError: `unsupported_representation_version` |

---

## 3. Invalid State Conditions

| Condition | Detection | Behavior |
|---|---|---|
| Negative rho | `is_valid()` returns False | `validate_state_integrity` raises RefusalError: `invalid_state_structure` |
| Sphere projection not unit norm | ‖uᵢ‖ outside (0.999, 1.001) for non-zero vectors | `is_valid()` returns False → RefusalError |
| Sphere projection wrong shape | `uᵢ.shape != (3,)` | `is_valid()` returns False → RefusalError |
| NaN in input state | Detected by explicit guard in `from_cartesian` | RefusalError: `nan_in_input_state` |
| Inf in input state | Detected by explicit guard in `from_cartesian` | RefusalError: `inf_in_input_state` |
| NaN produced during dynamics | Detected by post-step validation | RefusalError: `nan_produced_during_step` |

---

## 4. Degenerate Input Conditions

| Condition | Handling | Tested |
|---|---|---|
| All-zero state X = (0,0,0,0,0) | r₁=0, r₂=0, h=0 → sphere projections are zero vectors, rho=0. State is structurally valid but degenerate. Coherence undefined (zero dot products). | Yes |
| Single-channel zero (r₁=0 or r₂=0) | Affected sphere projection uses zero numerator with non-zero denominator → valid unit vector. | Yes |
| Large magnitude inputs | Handled correctly — polar conversion and projections are scale-invariant after normalization. | Yes (via random inputs) |
| Negative amplitude after dynamics | `max(0.0, ...)` clamp in `step()` prevents negative r₁, r₂. | Yes (implicit in stability tests) |

---

## 5. Integration Failure Modes

| Condition | Impact | Mitigation |
|---|---|---|
| Euler integration error accumulation | First-order Euler accumulates O(dt) error per step. Over long runs (>1000 steps), drift may become significant. | Acceptable for Phase 1 scope. Reconstruction error metric tracks this per step. Document as known limitation. |
| Large dt with fast dynamics | Large time steps combined with high ω values can produce phase jumps > π per step, causing aliasing. | Phase 1 default dt=0.01 with ω=1.0 is well within safe range. Document as known limitation. |
| Amplitude divergence | If a > b·r for extended periods, amplitude grows unboundedly. | Default params (a=0.1, b=0.05) reach stable equilibrium at r=a/b=2.0. Document as configuration-dependent. |

---

## 6. Reconstruction Failure Modes

| Condition | Impact | Mitigation |
|---|---|---|
| u3 accuracy degradation | Reconstruction recovers r₁, r₂, h from u3. Accumulated numerical error in u3 propagates to all recovered components. | Reconstruction error metric monitors this. Refusal triggers if error exceeds threshold. |
| Phase angle wrapping | φ₁ and φ₂ are recovered via atan2. Phase wrapping is handled correctly by atan2, but Δφ can accumulate beyond [-π, π]. | Resonance metric uses cos(Δφ) which is wrapping-invariant. No failure, but Δφ raw value may be large. |

---

## 7. Known Limitations

| Limitation | Severity | Phase to Address |
|---|---|---|
| Euler integration is first-order | Low (Phase 1 scope is short runs) | Future if needed |
| Coherence interpretation thresholds are provisional | Low (internal control only) | Phase 6 (TMTE) |
| Validity tolerance (0.999–1.001) is not configurable | Low | Future enhancement |
| No codec — encode/decode paths not yet implemented | Expected (Phase 2 scope) | Phase 2 |

---

**End of failure-mode report.**
