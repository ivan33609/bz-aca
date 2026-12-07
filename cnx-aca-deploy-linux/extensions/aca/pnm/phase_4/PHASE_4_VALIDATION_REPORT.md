---
© 2026 Carlonoscopen, LLC. All rights reserved.
PROPRIETARY AND CONFIDENTIAL — Internal use only.

Document:    Phase 4 — Validation Report
Class:       VR (Validation Record)
Date:        2026-04-06
Status:      Validation record
Owner:       Carlonoscopen, LLC
Gate/Phase:  PHASE_4_SSD_TIER_FROZEN
---

# Phase 4 — Validation Report

**Phase 4 result:** 16 passed, 0 failed
**Combined:** 174 passed, 3 skipped (GPU), 0 failed
**Prior regression:** Zero (Phase 3: 30/30, Phase 0-2: 67/67, ACA: 61+3)

## Acceptance Criteria

| Criterion | Status | Evidence |
|---|---|---|
| SSD never required for hot inner loop | ✅ | test_hot_set_still_bounded_in_vram — 50 placements, VRAM never exceeds capacity. test_materialize_always_from_vram — all materializations from VRAM after promotion. |
| Cold-state recovery works | ✅ | test_materialize_from_ssd — byte-exact recovery from SSD. test_cold_recovery_preserves_dtype — int32 preserved. test_prefetch_from_ssd — SSD→VRAM promotion. |
| SSD policy measurable and bounded | ✅ | test_ssd_evictions_tracked — eviction count in metrics. test_ssd_events_in_trace — SSD events in trace. test_ssd_capacity_bounded — tier never exceeds capacity. |
| No silent dependency on SSD | ✅ | test_no_silent_ssd_dependency — identical results with ssd_enabled=True and False. test_without_ssd_states_are_dropped — confirms Phase 3 behavior preserved. |

## Test Categories (16 tests)

| Category | Tests | Passed |
|---|---|---|
| SSD cold store | 3 | 3 |
| Cold-state indexing | 2 | 2 |
| Eviction chain | 2 | 2 |
| Cold recovery | 3 | 3 |
| SSD never hot | 2 | 2 |
| SSD policy measurable | 3 | 3 |
| Explicit evict with SSD | 1 | 1 |

## Latency Impact

Cold-state recovery (SSD → VRAM promotion) is observable via runtime trace events with event_type "promote" and detail "cold_recovery". The promotion path adds overhead compared to VRAM-resident access, which is expected and by design — SSD is cold storage, not a substitute for the hot inner loop.

## Evidence Boundary

### Validated
- Three-tier eviction chain: VRAM → RAM → SSD → drop
- SSD preserves states that would otherwise be lost at RAM eviction
- Cold recovery materializes byte-exact from SSD via VRAM promotion
- Hot-set constraint preserved with SSD enabled
- SSD disabled: behavior identical to Phase 3
- SSD tier status, capacity bounds, and eviction events all observable

### Known limitations
- SSD tier is simulated in-memory (no actual disk I/O) — acceptable for functional validation
- Configured latencies are metadata, not enforced delays
- No SSD persistence across runtime restarts

### Not validated
- Actual disk-backed SSD implementation
- ACA mesh distributed placement (Phase 5)
- TMTE policy-driven tier selection (Phase 6)
- Production workload performance with real SSD
