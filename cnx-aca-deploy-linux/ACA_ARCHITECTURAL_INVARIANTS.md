---
© 2026 Carlonoscopen, LLC. All rights reserved.
PROPRIETARY AND CONFIDENTIAL — Internal use only.
Unauthorized disclosure, reproduction, or distribution is prohibited.

Document:    ACA Architectural Invariants
Class:       AG (Architectural Governance)
Version:     1.0
Date:        2026-04-05
Status:      Frozen baseline
Owner:       Carlonoscopen, LLC
Gate/Phase:  G-ACA-1 (established), G-ACA-2 (preserved)
---

# ACA Architectural Invariants

These rules must not be violated during implementation.

1. ACA is compute-only. It does not interpret, govern, or decide meaning.
2. ACA is optional by default. No feature requires ACA for correctness.
3. ACA preserves correctness through fallback. CPU baseline always works.
4. CPU is the baseline. GPU is optional and environment-dependent.
5. Routing is deterministic. No probabilistic dispatch.
6. Logging is bounded and metadata-only. No payload logging.
7. Validation is isolated. No live-session validation.
8. In CNX-integrated mode, all access goes through hre_aca_adapter.py.
9. Standalone mode is a bounded compute feature, not a broad platform.
10. No semantic or authority responsibility enters ACA.
11. Caller contract (result, mode) is frozen.
12. Behavior must not diverge between CNX-integrated and standalone modes.
