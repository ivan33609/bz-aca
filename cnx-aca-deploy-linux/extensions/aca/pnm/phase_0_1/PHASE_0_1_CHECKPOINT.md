---
© 2026 Carlonoscopen, LLC. All rights reserved.
PROPRIETARY AND CONFIDENTIAL — Internal use only.
Unauthorized disclosure, reproduction, or distribution is prohibited.

Document:    Phase 0+1 — Checkpoint
Class:       CP (Checkpoint)
Version:     1.0
Date:        2026-04-06
Status:      Approved checkpoint
Owner:       Carlonoscopen, LLC
Gate/Phase:  PHASE_0_BASELINE_FROZEN + PHASE_1_MATH_KERNEL_FROZEN
---

# Phase 0+1 — Checkpoint

## Per-File Integrity Hashes

### Source Files

| Hash | File |
|---|---|
| `79229209f0db470c63e161b2232edf6f` | `pnm/PHASE_0_BASELINE_FREEZE.md` |
| `17fd314abb254fa47b18b7a332b5e273` | `pnm/__init__.py` |
| `ef86c51da5afa5175d813680517d7c73` | `pnm/kernel/__init__.py` |
| `f27e263e45f646e83a0b726911b228ac` | `pnm/kernel/state_engine.py` |
| `f6fadea93870b2e09025b9a006764a39` | `pnm/kernel/refusal.py` |
| `ef86c51da5afa5175d813680517d7c73` | `pnm/metrics/__init__.py` |
| `eccf94074ab76db080cab3f7b07ded7f` | `pnm/metrics/coherence.py` |
| `ef86c51da5afa5175d813680517d7c73` | `pnm/simulator/__init__.py` |
| `afa41de35ad0c7e0afba4a7a8499faba` | `pnm/simulator/harness.py` |
| `ef86c51da5afa5175d813680517d7c73` | `pnm/codec/__init__.py` |
| `ef86c51da5afa5175d813680517d7c73` | `pnm/tests/__init__.py` |
| `a89f90dfac1c4b19b0199893365389a2` | `pnm/tests/test_phase1_kernel.py` |

### Phase Folder Artifacts

| Hash | File |
|---|---|
| `d10d8ee10485526b768dd9ded807159d` | `phase_0_1/PHASE_0_1_SCOPE.md` |
| `b95aa7e4fcc45e8e81632841f02270c6` | `phase_0_1/PHASE_0_1_PEER_REVIEW.md` |
| `8b92f791d5e3155b6949a8cf20c6510a` | `phase_0_1/PHASE_0_1_VALIDATION_REPORT.md` |
| `8113531e823ace5b7e29b91955a45e26` | `phase_0_1/PHASE_1_FAILURE_MODES.md` |

## Rollback Guidance

To revert to the G-ACA-2 state (pre-PNM):
1. Remove the entire `extensions/aca/pnm/` directory
2. Verify G-ACA-2 checkpoint hash: `2a6ceff44b24b3abafd0230da68bae00`
3. Run ACA test suite: expect 61 passed, 3 skipped, 0 failed

## Prior Baseline Integrity

| Baseline | Hash | Status |
|---|---|---|
| G-ACA-1 | `51f7dcd4132beae7c98a669b1fa73fcd` | Preserved |
| G-ACA-2 | `2a6ceff44b24b3abafd0230da68bae00` | Preserved |

---

**End of checkpoint.**
