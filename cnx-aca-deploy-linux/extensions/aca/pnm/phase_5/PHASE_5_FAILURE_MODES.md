---
© 2026 Carlonoscopen, LLC. All rights reserved.
PROPRIETARY AND CONFIDENTIAL — Internal use only.

Document:    Phase 5 — Failure-Mode Report
Date:        2026-04-06
Owner:       Carlonoscopen, LLC
Gate/Phase:  PHASE_5_ACA_MESH_FROZEN
---

# Phase 5 — Failure-Mode Report

| Condition | Behavior | Tested |
|---|---|---|
| Fetch from unreachable node | Error: node_unreachable | Yes |
| Place on full node | RuntimeError at registry | Yes |
| Place on unreachable node | RuntimeError at registry | Yes |
| No healthy nodes | Error: no_healthy_nodes | Yes (implicit) |
| State not found in registry | Error: state_not_found | Yes |
| Rollback unknown txn | Error: txn_not_found | Yes |

## Known Limitations

| Limitation | Severity | Resolution |
|---|---|---|
| Simulated mesh (no network) | Medium | Phase 8 (enterprise) |
| No replication | Medium | Future |
| No automatic failover | Medium | Future |
