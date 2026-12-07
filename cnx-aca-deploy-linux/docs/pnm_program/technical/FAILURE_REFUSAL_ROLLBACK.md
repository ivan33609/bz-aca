---
© 2026 Carlonoscopen, LLC. All rights reserved.
PROPRIETARY AND CONFIDENTIAL — Internal use only.

Document:    Failure Modes, Refusal, and Rollback
Version:     1.0
Date:        2026-04-06
Owner:       Carlonoscopen, LLC
---

# Failure Modes, Refusal, and Rollback

## Kernel Refusal Conditions (§13.3)

1. Exact mode requested and byte equality cannot be guaranteed
2. Reconstruction error exceeds threshold
3. Coherence below minimum admissible threshold
4. Drift exceeds maximum allowed bound
5. Source provenance missing
6. Unsupported representation version

All raise RefusalError with logged reason and structured details.

## Codec Refusal

NaN/Inf in input → ValueError. Non-array input → ValueError. Unsupported mode → ValueError. Approximate payload exact-decoded → RefusalError. Unsupported schema → RefusalError. Hash mismatch → RefusalError.

## Runtime Failures

State not found → error dict. Tier full → LRU eviction. Thrashing → warning logged. Prefetch budget exceeded → budget_exceeded status.

## Mesh Failures

Node unreachable → error. Node full → RuntimeError. State not on node → error. All logged in registry history.

## Rollback Procedures

Each phase checkpoint documents exact rollback steps: files to remove, expected test counts after revert, prior baseline hashes to verify. Full chain: Phase 8 → Phase 7 → ... → G-ACA-1 → pre-fork baseline.
