---
© 2026 Carlonoscopen, LLC. All rights reserved.
PROPRIETARY AND CONFIDENTIAL — Internal use only.

Document:    Runtime and Memory Hierarchy
Version:     1.0
Date:        2026-04-06
Owner:       Carlonoscopen, LLC
---

# Runtime and Memory Hierarchy

## Tier Model

| Tier | Role | Default Slots | Latency Class |
|---|---|---|---|
| VRAM | Hot — bounded, lowest latency | 16 | 0.1ms |
| RAM | Warm — larger, higher latency | 64 | 1.0ms |
| SSD | Cold — largest, highest latency | 256 | 10.0ms |

## Eviction Chain

VRAM (LRU) → RAM (LRU) → SSD (LRU) → Drop from store.

When SSD is disabled (ssd_enabled=False), the chain is VRAM → RAM → Drop. Phase 3 behavior is preserved exactly.

## Prefetch

Promotion path: SSD → VRAM (direct) or RAM → VRAM. Budget constraint: T_fetch ≤ T_compute_slack. If budget exceeded, prefetch returns budget_exceeded status.

## Thrash Detection

Tracks recent evictions in a 2-second sliding window. If the same state is evicted >2 times within the window, a thrash_warning is emitted and logged.

## Observability

RuntimeMetrics tracks: placements, promotions, evictions, materializations, prefetches (hits/misses), thrash warnings, high watermarks. Full event trace with timestamps, state_id, from/to tier, latency.
