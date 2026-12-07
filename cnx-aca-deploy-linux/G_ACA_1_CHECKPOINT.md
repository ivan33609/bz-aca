---
© 2026 Carlonoscopen, LLC. All rights reserved.
PROPRIETARY AND CONFIDENTIAL — Internal use only.
Unauthorized disclosure, reproduction, or distribution is prohibited.

Document:    G-ACA-1 — Frozen Baseline Checkpoint
Class:       CP (Checkpoint)
Version:     1.0
Date:        2026-04-05
Status:      Approved checkpoint
Owner:       Carlonoscopen, LLC
Gate/Phase:  G-ACA-1
---

# G-ACA-1 — Frozen Baseline Checkpoint

**Gate:** G-ACA-1 (Fork Provisioned)
**Status:** FROZEN
**Date frozen:** 2026-04-05
**Approved by:** Operator directive

---

## Checkpoint State

| Property | Value |
|---|---|
| Combined content hash | `51f7dcd4132beae7c98a669b1fa73fcd` |
| Total files | 22 (excluding pytest cache) |
| Total tests | 36 |
| Tests passed | 33 |
| Tests skipped | 3 (GPU-hardware) |
| Tests failed | 0 |
| Validation time | 0.79s |
| Python version | 3.12.3 |

---

## Per-File Integrity Hashes

### Root Documents

| Hash | File |
|---|---|
| `17ae946d565bef79765350eb11e4f5f4` | `ACA_ARCHITECTURAL_INVARIANTS.md` |
| `c6744ac3e38f6939eb5902874e4ad322` | `FROZEN_BASELINE_REF.md` |
| `32920d0e456d57bd8e2ff01c7db98409` | `FORK_STATUS.md` |
| `903950ccca517f5ce1d251c92c058970` | `G_ACA_1_MANIFEST.md` |
| `c44719016196f3567095626354c42e74` | `G_ACA_1_VALIDATION_REPORT.md` |

### docs/

| Hash | File |
|---|---|
| `a1bb7c0c5151f17721e3b913e16a59a2` | `ACA_CNX_STANDARD_CAPABILITY_HANDOFF.md` |
| `e510447bc0ca71b5718832ffbaa8bb1b` | `ACA_HARDWARE_FORWARD_NOTE.md` |
| `ff08721d3e91b4ca042af5aeb20f1d29` | `ACA_DISTRIBUTED_COMPUTE_NOTE.md` |

### extensions/aca/

| Hash | File |
|---|---|
| `99f283a46e61291c53d76ece3c3ea0e0` | `__init__.py` |
| `fdb45c172318a5d9a831d78a4951b856` | `aca_local_server.py` |
| `e8c7b11cfafe5364db907336ff340c5a` | `aca_client.py` |
| `657c3c34063320b33f2a1ae19546f898` | `hre_aca_adapter.py` |
| `d5b66eb18df652dcc12c03e818b4fb92` | `aca_operation_logger.py` |
| `e8b23c22e0333ba4d6d0afcb328d916b` | `aca_preflight_check.py` |
| `ad5f9182b0dc059503572e1b6ed76c82` | `validate_degraded_modes.py` |
| `c82a5071aebe831d1fb555940b6a802c` | `live_gpu_validation.py` |

### aca_standalone/

| Hash | File |
|---|---|
| `9160026d2cd87e36d70c87f06b67e3e8` | `__init__.py` |
| `f542fb701930773b3dd9f45dec0139ad` | `aca_standalone_entry.py` |
| `5383b30a619c7ad93f5c4ff653ea2ad9` | `README.md` |

### tests/aca/

| Hash | File |
|---|---|
| `73ac076faa7ab712e3142ee1317172b3` | `test_aca_integrated.py` |
| `71c82d8869f0f905ac8f23de21a66311` | `test_aca_standalone.py` |
| `69c2f05614d95345cd978243b93c9509` | `test_aca_contract.py` |
| `b1cda9ac1696d7513a368d95524b7d02` | `test_aca_degraded.py` |
| `a458c8d1a784c7d26c51e85a3fc39975` | `test_aca_gpu.py` |

---

## Rollback Rule

If any Phase 2 implementation step produces instability, contract
violation, or validation failure that cannot be resolved within
bounded scope, the fork must be reverted to this checkpoint state.

Verification: recompute per-file hashes and confirm against this
document. Combined content hash must match
`51f7dcd4132beae7c98a669b1fa73fcd`.

---

## Phase 2 Entry Condition

Phase 2 (ACA Mesh — Single-Node Baseline) may proceed from this
frozen checkpoint. All Phase 2 additions must be additive and must
not modify any G-ACA-1 file unless explicitly reviewed and approved.

---

**End of G-ACA-1 checkpoint.**

## Supersession Note

This document records a historical checkpoint state. The program
has since completed through PHASE_8_ENTERPRISE_BASELINE_FROZEN.
For current program state, see `docs/pnm_program/master/ACA_PNM_MASTER_DOCUMENTATION.md`.
This file is retained for traceability and rollback chain integrity.
