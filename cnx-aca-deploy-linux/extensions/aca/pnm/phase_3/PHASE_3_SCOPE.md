---
© 2026 Carlonoscopen, LLC. All rights reserved.
PROPRIETARY AND CONFIDENTIAL — Internal use only.
Unauthorized disclosure, reproduction, or distribution is prohibited.

Document:    Phase 3 — Approved Scope
Class:       AG (Architectural Governance)
Version:     1.0
Date:        2026-04-06
Status:      Approved
Owner:       Carlonoscopen, LLC
Gate/Phase:  PHASE_3_SINGLE_NODE_RAM_FROZEN
---

# Phase 3 — Single-Node RAM-Tier Runtime Freeze

## Objective

Integrate the kernel and codec into a single-node runtime using
VRAM + RAM tiers. Demonstrate that the phase-native memory model
can stage warm state in RAM and materialize on demand while
keeping the hot set bounded.

## Required Outputs (from RSP §14)

- Working-set tracker
- RAM warm-tier staging
- Materialization scheduler
- Prefetch logic
- Observability dashboard (metrics)
- Performance trace outputs

## Acceptance Criteria

- Hot-set bounded in VRAM (simulated)
- Warm-tier RAM demonstrably useful
- No uncontrolled thrashing
- One benchmark family improved versus naive baseline

## Memory Hierarchy (from RSP §9)

```
VRAM → RAM → SSD → ACA mesh
```

Phase 3 implements VRAM (hot) and RAM (warm) only.
SSD is Phase 4. ACA mesh is Phase 5.

## Hot-Set Constraint (from RSP §9.2)

```
M_hot ≤ M_VRAM
```

The runtime must never assume RAM can substitute for the hot
inner loop.

## Prefetch Condition (from RSP §9.3)

```
T_fetch ≤ T_compute_slack
```

If this condition fails repeatedly, the policy must degrade
gracefully or refuse the mode.

## Explicit Non-Scope

- SSD cold tier (Phase 4)
- ACA mesh distributed extension (Phase 5)
- TMTE learned policy (Phase 6)
- HRE long-memory integration (Phase 7)
- Enterprise packaging (Phase 8)

## Freeze Tag

```
PHASE_3_SINGLE_NODE_RAM_FROZEN
```
