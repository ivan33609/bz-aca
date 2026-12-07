---
© 2026 Carlonoscopen, LLC. All rights reserved.
PROPRIETARY AND CONFIDENTIAL — Internal use only.

Document:    Phase 4 — Failure-Mode Report
Class:       VR (Validation Record)
Date:        2026-04-06
Owner:       Carlonoscopen, LLC
Gate/Phase:  PHASE_4_SSD_TIER_FROZEN
---

# Phase 4 — Failure-Mode Report

## SSD Failure Modes

| Condition | Behavior | Tested |
|---|---|---|
| SSD full, new demotion needed | LRU evict from SSD, then place | Yes |
| All three tiers full | Oldest SSD state dropped from store | Yes |
| Cold recovery target not in SSD | Falls through to error | Yes |
| SSD disabled but referenced | Graceful — no SSD operations occur | Yes |

## Known Limitations

| Limitation | Severity | Resolution |
|---|---|---|
| SSD is simulated in-memory | Medium | Phase 8 (enterprise disk-backed) |
| No SSD persistence across restarts | Medium | Phase 8 |
| Configured latencies not enforced | Low | Documented |
