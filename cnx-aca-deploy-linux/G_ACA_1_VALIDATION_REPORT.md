---
© 2026 Carlonoscopen, LLC. All rights reserved.
PROPRIETARY AND CONFIDENTIAL — Internal use only.
Unauthorized disclosure, reproduction, or distribution is prohibited.

Document:    G-ACA-1 — Validation Report
Class:       VR (Validation Record)
Version:     1.0
Date:        2026-04-05
Status:      Validation record
Owner:       Carlonoscopen, LLC
Gate/Phase:  G-ACA-1
---

# G-ACA-1 — Validation Report

**Gate:** G-ACA-1 (Fork Provisioned)
**Date:** 2026-04-05
**Environment:** Python 3.12.3, pytest 9.0.2, Linux (CPU-only)
**Result:** 33 passed, 3 skipped, 0 failed
**Duration:** 0.79s

---

## Category-by-Category Summary

### 1. CNX-Integrated Mode (`test_aca_integrated.py`) — 8/8 PASSED

| Test | Result |
|---|---|
| `test_preflight_passes` | PASSED |
| `test_vector_similarity_success` | PASSED |
| `test_vector_similarity_contract_shape` | PASSED |
| `test_vector_similarity_deterministic` | PASSED |
| `test_matmul_success` | PASSED |
| `test_matmul_contract_shape` | PASSED |
| `test_health` | PASSED |
| `test_unavailable_when_preflight_fails` | PASSED |

Covers: adapter entry through `hre_aca_adapter.py`, preflight gating,
both compute operations, contract shape, determinism, fallback on
unavailability.

### 2. Standalone Mode (`test_aca_standalone.py`) — 8/8 PASSED

| Test | Result |
|---|---|
| `test_preflight_passes` | PASSED |
| `test_vector_similarity_success` | PASSED |
| `test_vector_similarity_contract_shape` | PASSED |
| `test_vector_similarity_deterministic` | PASSED |
| `test_matmul_success` | PASSED |
| `test_matmul_contract_shape` | PASSED |
| `test_health` | PASSED |
| `test_unavailable_when_preflight_fails` | PASSED |

Covers: standalone entry through `aca_standalone_entry.py`, same
contract, same behavior, same fallback. Invariant #12 satisfied.

### 3. Caller Contract (`test_aca_contract.py`) — 10/10 PASSED

| Test | Result |
|---|---|
| `test_integrated_vector_contract` | PASSED |
| `test_standalone_vector_contract` | PASSED |
| `test_integrated_matmul_contract` | PASSED |
| `test_standalone_matmul_contract` | PASSED |
| `test_vector_results_match_between_modes` | PASSED |
| `test_matmul_results_match_between_modes` | PASSED |
| `test_unavailable_contract_integrated` | PASSED |
| `test_unavailable_contract_standalone` | PASSED |
| `test_status_values_are_bounded` | PASSED |
| `test_mode_values_are_bounded` | PASSED |

Covers: frozen contract shape in both modes, cross-mode numerical
equivalence for both operations, unavailable contract shape in both
modes, bounded status and mode value sets. Invariant #11 satisfied.

### 4. Degraded Modes (`test_aca_degraded.py`) — 5/5 PASSED

| Test | Result |
|---|---|
| `test_cpu_fallback_on_gpu_failure` | PASSED |
| `test_cpu_fallback_on_gpu_matmul_failure` | PASSED |
| `test_adapter_unavailable_on_preflight_failure` | PASSED |
| `test_adapter_unavailable_matmul` | PASSED |
| `test_cpu_mode_always_works` | PASSED |

Covers: GPU→CPU fallback with numerical equivalence preserved,
adapter returns safe unavailable result on preflight failure,
CPU baseline always works. Invariants #2, #3, #4 satisfied.

### 5. GPU Tier (`test_aca_gpu.py`) — 2/2 PASSED, 3 SKIPPED

| Test | Result |
|---|---|
| `test_available_mode_returns_valid_tier` | PASSED |
| `test_gpu_flag_is_boolean` | PASSED |
| `test_gpu_vector_similarity_numerical_equivalence` | SKIPPED (no GPU) |
| `test_gpu_matmul_numerical_equivalence` | SKIPPED (no GPU) |
| `test_gpu_contract_shape` | SKIPPED (no GPU) |

Covers: GPU detection returns valid types, GPU flag is well-typed.
Hardware-dependent tests skip cleanly — skip is not failure.
Invariant #4 satisfied (GPU is optional and environment-dependent).

---

## Invariant Coverage

| # | Invariant | Validated By |
|---|---|---|
| 1 | Compute-only | Architecture — no semantic logic in any ACA module |
| 2 | Optional by default | `test_adapter_unavailable_*`, `test_unavailable_*` |
| 3 | Fallback preserves correctness | `test_cpu_fallback_on_gpu_*` |
| 4 | CPU is the baseline | `test_cpu_mode_always_works`, GPU skip behavior |
| 5 | Routing is deterministic | `test_*_deterministic` |
| 6 | Logging is bounded/metadata-only | `aca_operation_logger.py` — no payload fields |
| 7 | Validation is isolated | All tests use synthetic data, no live sessions |
| 8 | CNX access through adapter | `test_aca_integrated.py` — all via `HREACAAdapter` |
| 9 | Standalone is bounded compute | `aca_standalone_entry.py` — thin wrapper only |
| 10 | No semantic authority in ACA | Architecture — adapter delegates, does not decide |
| 11 | Caller contract frozen | `test_aca_contract.py` — 10 contract tests |
| 12 | No mode divergence | `test_*_results_match_between_modes` |

---

## Conclusion

All five validation categories pass. The ACA fork is provisioned
at the correct standard with full contract symmetry between modes.
G-ACA-1 is complete and ready for baseline freeze.

## Supersession Note

This document records a historical checkpoint state. The program
has since completed through PHASE_8_ENTERPRISE_BASELINE_FROZEN.
For current program state, see `docs/pnm_program/master/ACA_PNM_MASTER_DOCUMENTATION.md`.
This file is retained for traceability and rollback chain integrity.
