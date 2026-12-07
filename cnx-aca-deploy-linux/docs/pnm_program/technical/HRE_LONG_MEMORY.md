---
© 2026 Carlonoscopen, LLC. All rights reserved.
PROPRIETARY AND CONFIDENTIAL — Internal use only.

Document:    HRE Long-Memory
Version:     1.0
Date:        2026-04-06
Owner:       Carlonoscopen, LLC
---

# HRE Hierarchical Resonance Engine

## Anchor Model (HREAnchorV1)

Fields: anchor_id, phase_state_ref, semantic_summary, confidence, drift_score, reentry_cost, provenance, timestamp, rho, coherence, resonance, u3_snapshot.

Confidence is normalized from coherence: (C + 1) / 2 → [0, 1]. Re-entry cost inversely proportional to coherence.

## Session Continuity

A session is an ordered chain of anchor_ids. Anchors are appended chronologically. The latest stable anchor is the preferred re-entry point.

## Structural Re-Entry

Re-entry returns structural features (rho, coherence, resonance, u3_snapshot) — NOT decoded data. This is useful continuity without literal replay.

## Drift Correction

Drift = L2 distance between anchor's u3_snapshot and current state's u3. Configurable max_drift threshold (default 0.3). Unstable anchors are excluded from re-entry selection.

## Recall Statistics

Per-session: total anchors, stable anchors, average confidence, average drift, reentry readiness, storage reduction metric.
