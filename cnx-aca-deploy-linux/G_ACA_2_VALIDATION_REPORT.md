---
© 2026 Carlonoscopen, LLC. All rights reserved.
PROPRIETARY AND CONFIDENTIAL — Internal use only.
Unauthorized disclosure, reproduction, or distribution is prohibited.

Document:    G-ACA-2 — Validation Report
Class:       VR (Validation Record)
Version:     1.0
Date:        2026-04-05
Status:      Validation record
Owner:       Carlonoscopen, LLC
Gate/Phase:  G-ACA-2
---

# G-ACA-2 — Validation Report

**Gate:** G-ACA-2 (Core ACA + Mesh Complete)
**Date:** 2026-04-05
**Environment:** Python 3.12.3, pytest 9.0.2, Linux (CPU-only)
**Result:** 61 passed, 3 skipped, 0 failed
**Duration:** 0.98s
**G-ACA-1 regression:** None (33/33 + 3 skipped — identical)

---

## Phase 2 Mesh Validation — Category-by-Category

### Category 1: Single-Node Vector (`TestMesh01`) — 4/4 PASSED

| Test | Result |
|---|---|
| `test_vector_through_mesh_success` | PASSED |
| `test_vector_mesh_meta_present` | PASSED |
| `test_vector_contract_preserved` | PASSED |
| `test_vector_below_threshold_skips_mesh` | PASSED |

Covers: mesh-routed vector similarity with 256 vectors (above 64
threshold), mesh_meta with partitions/node_id/aggregation, frozen
contract shape preserved, sub-threshold workloads bypass mesh.

### Category 2: Single-Node Matrix (`TestMesh02`) — 3/3 PASSED

| Test | Result |
|---|---|
| `test_matmul_through_mesh_success` | PASSED |
| `test_matmul_mesh_meta_present` | PASSED |
| `test_matmul_below_threshold_skips_mesh` | PASSED |

Covers: mesh-routed 256×256 matmul (above 128 threshold),
block_reassemble aggregation, sub-threshold bypass.

### Category 3: Mesh Disabled (`TestMesh03`) — 3/3 PASSED

| Test | Result |
|---|---|
| `test_vector_direct_when_disabled` | PASSED |
| `test_matmul_direct_when_disabled` | PASSED |
| `test_fallback_symmetry_contract` | PASSED |

Covers: mesh_enabled=False produces direct ACA results with no
mesh_meta, contract shape identical to enabled path.

### Category 4: Node Loss (`TestMesh04`) — 2/2 PASSED

| Test | Result |
|---|---|
| `test_vector_fallback_on_node_failure` | PASSED |
| `test_matmul_fallback_on_node_failure` | PASSED |

Covers: simulated node unreachable → coordinator falls back to
direct ACA, fallback_used=True, mesh_fallback_reason set.

### Category 5: Coordinator Failure (`TestMesh05`) — 1/1 PASSED

| Test | Result |
|---|---|
| `test_vector_direct_on_coordinator_unavailable` | PASSED |

Covers: coordinator.is_available=False → direct ACA execution,
success via fallback.

### Category 6: GPU Unavailable (`TestMesh06`) — 1/1 PASSED

| Test | Result |
|---|---|
| `test_mesh_uses_cpu_when_no_gpu` | PASSED |

Covers: mesh execution on CPU-only environment succeeds. GPU
fallback within mesh is handled by the existing ACA tier system.

### Category 7: Session Stability (`TestMesh07`) — 3/3 PASSED

| Test | Result |
|---|---|
| `test_adapter_state_preserved_after_mesh` | PASSED |
| `test_non_mesh_adapter_unaffected` | PASSED |
| `test_sequential_mesh_calls_stable` | PASSED |

Covers: adapter state unchanged after mesh execution, non-mesh
adapters isolated from mesh adapters, sequential mesh calls
produce identical results (determinism).

### Category 8: Numerical Equivalence (`TestMesh08`) — 3/3 PASSED

| Test | Result |
|---|---|
| `test_vector_mesh_equals_direct` | PASSED |
| `test_matmul_mesh_equals_direct` | PASSED |
| `test_matmul_mesh_equals_numpy` | PASSED |

Covers: mesh vector result matches direct ACA result within 1e-10
tolerance (indices identical, scores allclose), mesh matmul result
matches direct ACA and raw numpy matmul within 1e-10 tolerance.

### Additional Validation — 8/8 PASSED

| Test | Category | Result |
|---|---|---|
| `test_log_entry_mesh_nested` | Logging | PASSED |
| `test_log_entry_no_mesh_when_disabled` | Logging | PASSED |
| `test_vector_threshold_frozen` | Config | PASSED |
| `test_matrix_threshold_frozen` | Config | PASSED |
| `test_below_vector_threshold_not_partitionable` | Config | PASSED |
| `test_below_matrix_threshold_not_partitionable` | Config | PASSED |
| `test_vector_partition_deterministic` | Determinism | PASSED |
| `test_matrix_partition_deterministic` | Determinism | PASSED |

---

## Design Freeze Compliance

| Constraint | Status |
|---|---|
| Mesh result contract (§1) — normal/degraded/partial shapes | ✅ Implemented and tested |
| Partial results non-final, non-authoritative (§1.3) | ✅ Implemented in coordinator |
| Caller contract (result, mode) frozen (§1.4) | ✅ Verified — mesh_meta is additive only |
| Partition thresholds frozen: ≥64 vectors, ≥128×128 matrix (§2.2) | ✅ Constants validated |
| Partition determinism (§2.4) | ✅ Same input → same boundaries |
| Logging nested under "mesh" key, 5 fields max (§3) | ✅ Validated |
| Primary log schema unchanged (§3.2 rule 4) | ✅ Confirmed |
| Rollback posture (§6) | ✅ G-ACA-1 checkpoint integrity preserved |

## Acceptance Criteria (Proposal §4.2)

| # | Criterion | Status |
|---|---|---|
| 1 | At least one eligible workload runs through single-node mesh | ✅ Vector + matrix |
| 2 | Mesh result numerically equivalent to direct ACA | ✅ Within 1e-10 |
| 3 | Fallback explicit and safe in all degraded cases | ✅ 4 fallback scenarios tested |
| 4 | ACA remains compute-only | ✅ No semantic/governance logic |
| 5 | CNX authority fully preserved | ✅ All through hre_aca_adapter |
| 6 | Logging bounded with minimal mesh metadata | ✅ Nested, 5 fields max |
| 7 | Result useful with one node | ✅ Single-node validated |
| 8 | Multi-node language future-oriented | ✅ Out of scope, not implemented |

---

## G-ACA-1 Regression Check

All 36 G-ACA-1 tests re-executed: 33 passed, 3 skipped. Zero regression.

---

## Conclusion

All 8 mesh validation categories pass. All design freeze constraints
are satisfied. The mesh implementation is additive from the G-ACA-1
checkpoint with zero regression.

**Freeze label: ACA Mesh — Single-Node Baseline**

## Supersession Note

This document records a historical checkpoint state. The program
has since completed through PHASE_8_ENTERPRISE_BASELINE_FROZEN.
For current program state, see `docs/pnm_program/master/ACA_PNM_MASTER_DOCUMENTATION.md`.
This file is retained for traceability and rollback chain integrity.
