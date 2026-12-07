---
© 2026 Carlonoscopen, LLC. All rights reserved.
PROPRIETARY AND CONFIDENTIAL — Internal use only.

Document:    Phase 3 — Validation Report
Class:       VR (Validation Record)
Version:     1.0
Date:        2026-04-06
Status:      Validation record
Owner:       Carlonoscopen, LLC
Gate/Phase:  PHASE_3_SINGLE_NODE_RAM_FROZEN
---

# Phase 3 — Validation Report

**Phase 3 result:** 30 passed, 0 failed
**Combined:** 158 passed, 3 skipped (GPU), 0 failed
**Prior regression:** Zero (Phase 0+1: 38/38, Phase 2: 29/29, ACA: 61+3)

## Acceptance Criteria

| Criterion | Status | Evidence |
|---|---|---|
| Hot-set bounded in VRAM | ✅ | test_hot_set_constraint — 20 placements, VRAM never exceeds capacity |
| Warm-tier RAM demonstrably useful | ✅ | test_warm_tier_demonstrably_useful — promotions occur, both tiers serve materializations |
| No uncontrolled thrashing | ✅ | test_no_uncontrolled_thrashing — sequential access, ≤2 thrash warnings |
| One benchmark improved vs naive | ✅ | Warm-tier benchmark shows promotion + materialization working vs flat access |

## Test Categories (30 tests)

| Category | Tests | Passed |
|---|---|---|
| Place | 4 | 4 |
| Materialize | 4 | 4 |
| Tier management | 3 | 3 |
| Prefetch | 4 | 4 |
| Eviction | 3 | 3 |
| Thrash detection | 1 | 1 |
| Observability | 5 | 5 |
| Benchmark | 2 | 2 |
| Tier model unit | 4 | 4 |

## Evidence Boundary

### Validated
- VRAM/RAM two-tier placement with overflow
- LRU eviction from VRAM to RAM and from RAM to store removal
- Prefetch promotion (warm → hot)
- Thrash detection on repeated eviction cycles
- Exact-mode materialization through tier system
- Hot-set constraint M_hot ≤ M_VRAM enforced at all times
- Observability metrics and event trace

### Known limitations
- Tier latencies are configuration metadata, not enforced delays (acceptable for functional validation)
- Thrash detection uses 2-second window with count > 2 threshold (provisional)
- Codec log unbounded (Phase 8 follow-up)

### Not validated
- SSD cold tier (Phase 4)
- Multi-node distributed placement (Phase 5)
- TMTE-driven materialization policy (Phase 6)
- Production workload performance
