---
© 2026 Carlonoscopen, LLC. All rights reserved.
PROPRIETARY AND CONFIDENTIAL — Internal use only.

Document:    ACA Mesh and Distributed Registry
Version:     1.0
Date:        2026-04-06
Owner:       Carlonoscopen, LLC
---

# ACA Mesh and Distributed Registry

## Distributed Registry

Tracks which node holds which state. Each state has a StateLocation record: state_id, node_id, tier, locality_zone, timestamp.

## Node Management

Nodes are registered with capacity, locality zone, and health status (HEALTHY, DEGRADED, UNREACHABLE). Health is checked via heartbeat.

## Locality-Aware Placement

Placement prefers nodes in the same locality zone. Falls back to any healthy node with available capacity. Selection maximizes available capacity within the preferred zone.

## ACA API Surface (RSP §11)

place, prefetch, evict, materialize, fetch_remote, commit, rollback — all observable and testable.

## Node Loss and Recovery

Node loss marks the node UNREACHABLE. States on lost nodes become unfetchable but location records are preserved for traceability. Recovery re-marks the node HEALTHY; states become fetchable again.

## Consistency Model

Single-writer: each state lives on one node. Location tracked in registry. No replication in Phase 5 scope.
