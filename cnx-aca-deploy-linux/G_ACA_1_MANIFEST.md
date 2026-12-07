---
© 2026 Carlonoscopen, LLC. All rights reserved.
PROPRIETARY AND CONFIDENTIAL — Internal use only.
Unauthorized disclosure, reproduction, or distribution is prohibited.

Document:    G-ACA-1 — Delivered Artifact Manifest
Class:       MF (Manifest)
Version:     1.0
Date:        2026-04-05
Status:      Approved checkpoint
Owner:       Carlonoscopen, LLC
Gate/Phase:  G-ACA-1
---

# G-ACA-1 — Delivered Artifact Manifest

**Gate:** G-ACA-1 (Fork Provisioned)
**Status:** APPROVED
**Date:** 2026-04-05
**Test state:** 33 passed, 3 skipped (GPU-hardware), 0 failed

---

## Delivered File Set

### Root

| File | Role |
|---|---|
| `ACA_ARCHITECTURAL_INVARIANTS.md` | 12 frozen invariants governing all ACA development |
| `FROZEN_BASELINE_REF.md` | Origin traceability to cnx-platform-v2.0.0-rsp-mvp |
| `FORK_STATUS.md` | Gate tracker and progress ledger |
| `G_ACA_1_MANIFEST.md` | This file — delivered artifact inventory |
| `G_ACA_1_VALIDATION_REPORT.md` | Formal validation report for this gate |
| `G_ACA_1_CHECKPOINT.md` | Frozen baseline checkpoint marker |

### docs/

| File | Role |
|---|---|
| `ACA_CNX_STANDARD_CAPABILITY_HANDOFF.md` | Canonical handoff placeholder (finalized at completion) |
| `ACA_HARDWARE_FORWARD_NOTE.md` | FPGA/ASIC architectural pre-consideration |
| `ACA_DISTRIBUTED_COMPUTE_NOTE.md` | Distributed compute path note |

### extensions/aca/

| File | Role |
|---|---|
| `__init__.py` | Package marker |
| `aca_local_server.py` | Bounded numerical compute surface (CPU + GPU tiers) |
| `aca_client.py` | Frozen caller contract interface |
| `hre_aca_adapter.py` | Canonical CNX entry point (invariant #8) |
| `aca_operation_logger.py` | Bounded metadata-only logging (invariant #6) |
| `aca_preflight_check.py` | Preflight validation (health, baseline, contract) |
| `validate_degraded_modes.py` | Degraded-mode validation utilities |
| `live_gpu_validation.py` | GPU tier validation (hardware-dependent) |

### aca_standalone/

| File | Role |
|---|---|
| `__init__.py` | Package marker |
| `aca_standalone_entry.py` | Standalone entry point (imports from extensions/aca) |
| `README.md` | Standalone usage guide |

### tests/aca/

| File | Category | Tests |
|---|---|---|
| `test_aca_integrated.py` | CNX-integrated mode | 8 |
| `test_aca_standalone.py` | Standalone mode | 8 |
| `test_aca_contract.py` | Caller contract symmetry | 10 |
| `test_aca_degraded.py` | Degraded modes | 5 |
| `test_aca_gpu.py` | GPU tier + detection | 5 (3 hardware-gated) |

**Total files:** 22
**Total tests:** 36 (33 passed, 3 skipped)

---

## Build Artifact

| Artifact | Contents |
|---|---|
| `cnx-aca-fork-v1.tar.gz` | Complete fork with both modes, all tests, all docs |

## Supersession Note

This document records a historical checkpoint state. The program
has since completed through PHASE_8_ENTERPRISE_BASELINE_FROZEN.
For current program state, see `docs/pnm_program/master/ACA_PNM_MASTER_DOCUMENTATION.md`.
This file is retained for traceability and rollback chain integrity.
