---
© 2026 Carlonoscopen, LLC. All rights reserved.
PROPRIETARY AND CONFIDENTIAL — Internal use only.

Document:    System Architecture
Identifier:  CLSC-PNM-ARCH-001
Version:     1.0
Date:        2026-04-06
Owner:       Carlonoscopen, LLC
---

# PNM System Architecture

## Subsystem Map

| Subsystem | Package | Purpose |
|---|---|---|
| Phase-State Kernel | `pnm/kernel/` | 5D state representation, conversions, dynamics, refusal |
| Codec | `pnm/codec/` | Exact/approximate boundary transforms, schema versioning |
| Runtime | `pnm/runtime/` | VRAM/RAM/SSD tier management, materialization, prefetch |
| Distributed | `pnm/distributed/` | Multi-node registry, remote fetch, locality, node management |
| TMTE | `pnm/tmte/` | Triadic materialization policy, cost model, decision traces |
| HRE | `pnm/hre/` | Long-horizon anchors, session continuity, drift correction |
| Enterprise | `pnm/enterprise/` | Audit, observability, config, backup, acceptance suite |
| Metrics | `pnm/metrics/` | Coherence, resonance, reconstruction error, stability |
| Simulator | `pnm/simulator/` | Deterministic seeded simulation harness |

## Dependency Direction

```
enterprise → tmte, hre, runtime, distributed, codec, kernel, metrics
tmte → kernel, metrics
hre → kernel, metrics
distributed → codec, metrics
runtime → codec, metrics, tier_model
codec → kernel, metrics, refusal
metrics → kernel
simulator → kernel, metrics
kernel → (numpy only)
```

No circular dependencies. Kernel is the foundation with no internal dependencies.

## Hybrid Memory Model

M = M_exact ⊕ M_phase

Exact memory (files, hashes, protocols) passes through the codec in exact mode with SHA-256 verification. Phase-native memory uses the 5D representation for continuity, compressed working memory, and structural recall.

## Memory Hierarchy

VRAM (hot, bounded) → RAM (warm) → SSD (cold) → ACA mesh (distributed)

Hot-set constraint: M_hot ≤ M_VRAM at all times. The runtime never assumes lower tiers can substitute for the hot inner loop.
