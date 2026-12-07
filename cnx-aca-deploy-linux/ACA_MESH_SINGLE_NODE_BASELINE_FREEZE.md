---
© 2026 Carlonoscopen, LLC. All rights reserved.
PROPRIETARY AND CONFIDENTIAL — Internal use only.
Unauthorized disclosure, reproduction, or distribution is prohibited.

Document:    ACA Mesh — Single-Node Baseline — Freeze Note
Class:       FN (Freeze Note)
Version:     1.0
Date:        2026-04-05
Status:      Frozen baseline
Owner:       Carlonoscopen, LLC
Gate/Phase:  G-ACA-2
---

# ACA Mesh — Single-Node Baseline — Freeze Note

**Label:** ACA Mesh — Single-Node Baseline
**Date frozen:** 2026-04-05
**Gate:** G-ACA-2 APPROVED
**Combined hash:** `2a6ceff44b24b3abafd0230da68bae00`

---

## What This Label Means

This freeze label marks a validated, bounded, single-node mesh
baseline for the ACA compute layer. The following capabilities
are validated and frozen at this state:

- Deterministic partitioning of eligible vector and matrix workloads
- Single-node mesh coordination (partition, dispatch, aggregate)
- Explicit fallback to direct ACA on any mesh failure
- Numerical equivalence between mesh and direct execution
- Frozen partition thresholds (≥64 vectors, ≥128×128 matrix)
- Bounded mesh metadata logging (nested, 5 fields max)
- Preserved caller contract (result, mode) — mesh is transparent
- Zero regression against the G-ACA-1 baseline

## What This Label Does Not Mean

Any multi-node extension remains **future architectural work**, not
a validated current capability. Specifically, the following are
**not validated, not implemented, and carry no commitment:**

- Multi-node network transport
- Service discovery or dynamic node registration
- Leader election or distributed consensus
- Cross-node workload balancing
- Datacenter-class coordination
- Multi-tenant infrastructure
- Production deployment at distributed scale

The architectural notes in `docs/ACA_DISTRIBUTED_COMPUTE_NOTE.md`
record design decisions that preserve a clean path toward these
capabilities, but the path itself is not walked.

## Rollback

This state rolls back cleanly to G-ACA-1 by removing Phase 2
additive files and restoring `hre_aca_adapter.py` to its G-ACA-1
hash (`657c3c34063320b33f2a1ae19546f898`).

---

**End of freeze note.**

## Supersession Note

This freeze note records the G-ACA-2 mesh baseline state.
The program has since completed through PHASE_8_ENTERPRISE_BASELINE_FROZEN.
For current state, see `docs/pnm_program/master/ACA_PNM_MASTER_DOCUMENTATION.md`.
