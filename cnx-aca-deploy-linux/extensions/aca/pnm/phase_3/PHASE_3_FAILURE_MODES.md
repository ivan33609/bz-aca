---
© 2026 Carlonoscopen, LLC. All rights reserved.
PROPRIETARY AND CONFIDENTIAL — Internal use only.

Document:    Phase 3 — Failure-Mode Report
Class:       VR (Validation Record)
Version:     1.0
Date:        2026-04-06
Status:      Validation record
Owner:       Carlonoscopen, LLC
Gate/Phase:  PHASE_3_SINGLE_NODE_RAM_FROZEN
---

# Phase 3 — Failure-Mode Report

## Runtime Failure Modes

| Condition | Behavior | Tested |
|---|---|---|
| Materialize state not found | Returns error dict with reason | Yes |
| Tier capacity exceeded | LRU eviction triggered automatically | Yes |
| Both tiers full | RAM LRU evicted from store, then new state placed | Yes |
| Prefetch target not found | Returns miss with reason | Yes |
| Prefetch budget exceeded | Returns budget_exceeded status | Yes (budget is generous) |
| Thrashing detected | Warning logged, thrash_warnings incremented | Yes |
| Invalid tier capacity (≤0) | ValueError at config time | Yes |

## Known Limitations

| Limitation | Severity | Resolution |
|---|---|---|
| Configured latencies not enforced as delays | Low | Documented as configuration metadata |
| Thrash detection thresholds provisional | Low | Tune in Phase 6 (TMTE) |
| RAM eviction permanently removes state from store | Medium | By design — cold tier (Phase 4) would preserve |
