---
© 2026 Carlonoscopen, LLC. All rights reserved.
PROPRIETARY AND CONFIDENTIAL — Internal use only.
Unauthorized disclosure, reproduction, or distribution is prohibited.

Document:    G-ACA-2 — Frozen Baseline Checkpoint
Class:       CP (Checkpoint)
Version:     1.0
Date:        2026-04-05
Status:      Approved checkpoint
Owner:       Carlonoscopen, LLC
Gate/Phase:  G-ACA-2
---

# G-ACA-2 — Frozen Baseline Checkpoint

**Gate:** G-ACA-2 (Core ACA + Mesh Complete)
**Freeze label:** ACA Mesh — Single-Node Baseline
**Status:** FROZEN
**Date frozen:** 2026-04-05
**Additive from:** G-ACA-1 (hash: 51f7dcd4132beae7c98a669b1fa73fcd)

---

## Checkpoint State

| Property | Value |
|---|---|
| Combined content hash | `2a6ceff44b24b3abafd0230da68bae00` |
| Total files | 33 (22 G-ACA-1 + 9 Phase 2 + 2 gate docs) |
| Total tests | 64 |
| Tests passed | 61 |
| Tests skipped | 3 (GPU-hardware) |
| Tests failed | 0 |
| G-ACA-1 regression | None |

---

## G-ACA-1 Integrity Verification

The following G-ACA-1 files must retain their original hashes. Only
`hre_aca_adapter.py` and `FORK_STATUS.md` were modified (mesh wiring
and status update respectively). All other G-ACA-1 files are unchanged.

### Unchanged G-ACA-1 Files (verified)

| Hash | File | Match |
|---|---|---|
| `17ae946d565bef79765350eb11e4f5f4` | `ACA_ARCHITECTURAL_INVARIANTS.md` | ✅ |
| `c6744ac3e38f6939eb5902874e4ad322` | `FROZEN_BASELINE_REF.md` | ✅ |
| `99f283a46e61291c53d76ece3c3ea0e0` | `extensions/aca/__init__.py` | ✅ |
| `fdb45c172318a5d9a831d78a4951b856` | `extensions/aca/aca_local_server.py` | ✅ |
| `e8c7b11cfafe5364db907336ff340c5a` | `extensions/aca/aca_client.py` | ✅ |
| `d5b66eb18df652dcc12c03e818b4fb92` | `extensions/aca/aca_operation_logger.py` | ✅ |
| `e8b23c22e0333ba4d6d0afcb328d916b` | `extensions/aca/aca_preflight_check.py` | ✅ |
| `ad5f9182b0dc059503572e1b6ed76c82` | `extensions/aca/validate_degraded_modes.py` | ✅ |
| `c82a5071aebe831d1fb555940b6a802c` | `extensions/aca/live_gpu_validation.py` | ✅ |
| `9160026d2cd87e36d70c87f06b67e3e8` | `aca_standalone/__init__.py` | ✅ |
| `f542fb701930773b3dd9f45dec0139ad` | `aca_standalone/aca_standalone_entry.py` | ✅ |
| `5383b30a619c7ad93f5c4ff653ea2ad9` | `aca_standalone/README.md` | ✅ |
| `a1bb7c0c5151f17721e3b913e16a59a2` | `docs/ACA_CNX_STANDARD_CAPABILITY_HANDOFF.md` | ✅ |
| `e510447bc0ca71b5718832ffbaa8bb1b` | `docs/ACA_HARDWARE_FORWARD_NOTE.md` | ✅ |
| `ff08721d3e91b4ca042af5aeb20f1d29` | `docs/ACA_DISTRIBUTED_COMPUTE_NOTE.md` | ✅ |
| `69c2f05614d95345cd978243b93c9509` | `tests/aca/test_aca_contract.py` | ✅ |
| `b1cda9ac1696d7513a368d95524b7d02` | `tests/aca/test_aca_degraded.py` | ✅ |
| `a458c8d1a784c7d26c51e85a3fc39975` | `tests/aca/test_aca_gpu.py` | ✅ |
| `73ac076faa7ab712e3142ee1317172b3` | `tests/aca/test_aca_integrated.py` | ✅ |
| `71c82d8869f0f905ac8f23de21a66311` | `tests/aca/test_aca_standalone.py` | ✅ |

### Modified G-ACA-1 Files (authorized)

| Hash | File | Change |
|---|---|---|
| `3564ecf35fbb45e85d5c2ac77fc9b162` | `extensions/aca/hre_aca_adapter.py` | Mesh routing added (mesh_enabled=False path unchanged) |
| `a425e7efe8a219e9ab1dc5757421d06d` | `FORK_STATUS.md` | G-ACA-1 marked frozen, progress updated |

### Phase 2 Additive Files

| Hash | File |
|---|---|
| `db3a0b23fecf1c01b188a46c37240d4e` | `extensions/aca/mesh/__init__.py` |
| `5183e1c5ae013598a7611784e387d7b3` | `extensions/aca/mesh/node.py` |
| `1545be055dd90b2370f9f4164d1db6d5` | `extensions/aca/mesh/config.py` |
| `dd87071ef737d7a2327984866e2bcd74` | `extensions/aca/mesh/coordinator.py` |
| `dd02c51a78e4e3e11fb5dc26baa22ce4` | `extensions/aca/mesh/mesh_adapter.py` |
| `781f6648a2b5bdb8e9aa62c24f9cd4cf` | `tests/aca/test_aca_mesh.py` |

### Gate Documents

| Hash | File |
|---|---|
| `903950ccca517f5ce1d251c92c058970` | `G_ACA_1_MANIFEST.md` |
| `c44719016196f3567095626354c42e74` | `G_ACA_1_VALIDATION_REPORT.md` |
| `cd5cab373bf51d4088b68f9f49bb3aff` | `G_ACA_1_CHECKPOINT.md` |
| `dd581b1e444f6dbc417dd3ade7507870` | `G_ACA_2_MANIFEST.md` |
| `5cb41f778644cf440a5e6838158f2c80` | `G_ACA_2_VALIDATION_REPORT.md` |

---

## Rollback Chain

| Target | Hash | Action |
|---|---|---|
| G-ACA-1 | `51f7dcd4132beae7c98a669b1fa73fcd` | Remove mesh/ dir, restore hre_aca_adapter.py, remove mesh test |
| G-ACA-2 | `2a6ceff44b24b3abafd0230da68bae00` | Current state |

Rollback to G-ACA-1 is clean and exact: remove Phase 2 additive
files and restore `hre_aca_adapter.py` to its G-ACA-1 hash.

---

**End of G-ACA-2 checkpoint.**

## Supersession Note

This document records a historical checkpoint state. The program
has since completed through PHASE_8_ENTERPRISE_BASELINE_FROZEN.
For current program state, see `docs/pnm_program/master/ACA_PNM_MASTER_DOCUMENTATION.md`.
This file is retained for traceability and rollback chain integrity.
