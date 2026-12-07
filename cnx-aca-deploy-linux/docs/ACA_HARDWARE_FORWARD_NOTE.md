---
© 2026 Carlonoscopen, LLC. All rights reserved.
PROPRIETARY AND CONFIDENTIAL — Internal use only.
Unauthorized disclosure, reproduction, or distribution is prohibited.

Document:    ACA — Hardware Forward Note
Class:       AN (Architectural Note)
Version:     1.0
Date:        2026-04-05
Status:      Internal
Owner:       Carlonoscopen, LLC
Gate/Phase:  G-ACA-1 (recorded)
---

# ACA — Hardware Forward Note

## FPGA/ASIC Pre-Consideration

This note records architectural awareness of future hardware
acceleration paths. Nothing here widens Phase 1 or Phase 2 scope.

### Observations

1. The ACA compute contract (`result, mode`) is hardware-agnostic.
   The `mode` field already supports enumeration of execution tiers.

2. Current tiers: `cpu`, `gpu`. Future tiers could include `fpga`,
   `asic`, or vendor-specific accelerator identifiers.

3. The adapter-mediated architecture (`hre_aca_adapter.py`) isolates
   hardware selection from callers. Adding a new tier requires:
   - A hardware detection routine in preflight
   - A tier entry in the routing table
   - Validation of numerical equivalence against CPU baseline

4. The fallback chain naturally extends: `asic → fpga → gpu → cpu`.

### Design Constraints

- No hardware-specific logic may enter the caller contract.
- Tier selection remains deterministic and configuration-driven.
- CPU baseline must always remain valid as the final fallback.
- No tier may bypass the adapter entry point.

### Status

Architectural pre-consideration only. No implementation planned.
No validation exists. This note is included for design continuity.
