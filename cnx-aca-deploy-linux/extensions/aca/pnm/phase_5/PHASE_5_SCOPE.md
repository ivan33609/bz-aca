---
© 2026 Carlonoscopen, LLC. All rights reserved.
PROPRIETARY AND CONFIDENTIAL — Internal use only.
Unauthorized disclosure, reproduction, or distribution is prohibited.

Document:    Phase 5 — Approved Scope
Class:       AG (Architectural Governance)
Version:     1.0
Date:        2026-04-06
Status:      Approved
Owner:       Carlonoscopen, LLC
Gate/Phase:  PHASE_5_ACA_MESH_FROZEN
---

# Phase 5 — ACA Mesh Freeze

## Objective

Extend to multi-node placement and distributed phase-state
handling through the ACA mesh layer. Integrate the PNM runtime
with ACA mesh coordination for remote state placement, fetch,
and locality-aware management.

## Required Outputs (from RSP §14)

- Distributed registry
- Remote fetch protocol
- Locality-aware placement
- Consistency model
- Failure handling
- Node-loss tests

## Acceptance Criteria

- Deterministic remote fetch
- Graceful node degradation
- Memory location traceability
- Measurable effective-capacity gain on bounded workloads

## ACA Responsibilities (from RSP §11)

ACA must expose:
- place(state_id, tier, locality_hint)
- prefetch(state_id, target_tier)
- evict(state_id, reason)
- materialize(state_id, mode)
- fetch_remote(state_id, source_node)
- commit(state_id, target_tier)
- rollback(txn_id)

## Explicit Non-Scope

- TMTE learned policy (Phase 6)
- HRE long-memory integration (Phase 7)
- Enterprise packaging (Phase 8)

## Freeze Tag

```
PHASE_5_ACA_MESH_FROZEN
```
