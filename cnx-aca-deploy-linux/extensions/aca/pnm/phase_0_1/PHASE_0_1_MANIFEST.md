---
© 2026 Carlonoscopen, LLC. All rights reserved.
PROPRIETARY AND CONFIDENTIAL — Internal use only.
Unauthorized disclosure, reproduction, or distribution is prohibited.

Document:    Phase 0+1 — Delivered Artifact Manifest
Class:       MF (Manifest)
Version:     1.0
Date:        2026-04-06
Status:      Approved checkpoint
Owner:       Carlonoscopen, LLC
Gate/Phase:  PHASE_0_BASELINE_FROZEN + PHASE_1_MATH_KERNEL_FROZEN
---

# Phase 0+1 — Delivered Artifact Manifest

**Total PNM files:** 16
**Tests:** 38 passed, 0 failed
**Combined (ACA + PNM):** 99 passed, 3 skipped, 0 failed

---

## Phase 0 Deliverables

| File | Role |
|---|---|
| `pnm/PHASE_0_BASELINE_FREEZE.md` | Glossary, contracts, subsystem boundaries, non-goals, versioning |

## Phase 1 Source Deliverables

| File | Role |
|---|---|
| `pnm/__init__.py` | PNM package marker |
| `pnm/kernel/__init__.py` | Kernel sub-package marker |
| `pnm/kernel/state_engine.py` | 5D state representation, conversions, dynamics |
| `pnm/kernel/refusal.py` | Fail-closed refusal model (6 conditions) |
| `pnm/metrics/__init__.py` | Metrics sub-package marker |
| `pnm/metrics/coherence.py` | Triadic coherence, resonance, reconstruction error, stability score |
| `pnm/simulator/__init__.py` | Simulator sub-package marker |
| `pnm/simulator/harness.py` | Deterministic seeded simulation harness |
| `pnm/codec/__init__.py` | Codec sub-package marker (empty — Phase 2 scope) |
| `pnm/tests/__init__.py` | Test sub-package marker |
| `pnm/tests/test_phase1_kernel.py` | 38-test validation suite (8 categories) |

## Phase Folder Artifacts

| File | Role |
|---|---|
| `pnm/phase_0_1/PHASE_0_1_SCOPE.md` | Approved scope |
| `pnm/phase_0_1/PHASE_0_1_PEER_REVIEW.md` | Structured peer review findings |
| `pnm/phase_0_1/PHASE_0_1_REWORK_SUMMARY.md` | Rework changes and finding resolution |
| `pnm/phase_0_1/PHASE_0_1_VALIDATION_REPORT.md` | Test results, acceptance, evidence boundary |
| `pnm/phase_0_1/PHASE_0_1_MANIFEST.md` | This file |
| `pnm/phase_0_1/PHASE_0_1_CHECKPOINT.md` | Integrity hashes and rollback guidance |
| `pnm/phase_0_1/PHASE_1_FAILURE_MODES.md` | Known failure modes, refusal triggers, limitations |
| `pnm/phase_0_1/PHASE_0_1_COMPLETION.md` | Formal completion statement |
