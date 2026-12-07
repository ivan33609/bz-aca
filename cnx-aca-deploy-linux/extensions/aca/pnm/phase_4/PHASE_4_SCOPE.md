---
© 2026 Carlonoscopen, LLC. All rights reserved.
PROPRIETARY AND CONFIDENTIAL — Internal use only.
Unauthorized disclosure, reproduction, or distribution is prohibited.

Document:    Phase 4 — Approved Scope
Class:       AG (Architectural Governance)
Version:     1.0
Date:        2026-04-06
Status:      Approved
Owner:       Carlonoscopen, LLC
Gate/Phase:  PHASE_4_SSD_TIER_FROZEN
---

# Phase 4 — SSD Cold-Tier Freeze

## Objective

Add SSD as cold storage only after the RAM tier is validated
(Phase 3 frozen). Cold tier preserves evicted state that would
otherwise be lost when RAM evicts.

## Required Outputs (from RSP §14)

- SSD cold store
- Cold-state indexing
- Eviction policy
- Prefetch policy
- Recovery tests
- Latency impact report

## Acceptance Criteria

- SSD never required for hot inner loop
- Cold-state recovery works
- SSD policy is measurable and bounded
- No silent dependency on SSD for correctness

## Key Constraints (from RSP §9)

- Hot-set constraint: M_hot ≤ M_VRAM (§9.2) — unchanged
- SSD is the cold tier only — not warm, not hot
- Engineering rule 3: Do RAM tier before SSD tier (satisfied by Phase 3)

## Explicit Non-Scope

- ACA mesh distributed extension (Phase 5)
- TMTE learned policy (Phase 6)
- HRE long-memory integration (Phase 7)
- Enterprise packaging (Phase 8)

## Freeze Tag

```
PHASE_4_SSD_TIER_FROZEN
```
