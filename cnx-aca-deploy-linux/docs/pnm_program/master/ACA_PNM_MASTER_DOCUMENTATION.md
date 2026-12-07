---
© 2026 Carlonoscopen, LLC. All rights reserved.
PROPRIETARY AND CONFIDENTIAL — Internal use only.
Unauthorized disclosure, reproduction, or distribution is prohibited.

Document:    ACA PNM Program — Master Documentation
Class:       CH (Canonical Handoff)
Identifier:  CLSC-PNM-MASTER-001
Version:     1.0
Date:        2026-04-06
Status:      Frozen baseline
Owner:       Carlonoscopen, LLC
Author:      Carlonoscopen Engineering
---

# ACA Phase-Native Memory Program — Master Documentation

## 1. Executive Summary

The ACA Phase-Native Memory (PNM) program is a controlled enterprise R&D effort by Carlonoscopen, LLC to evaluate whether a phase-native internal memory model, combined with ACA orchestration, TMTE routing/materialization policy, and HRE long-memory compression, can improve effective memory behavior for selected enterprise-relevant workloads.

The program was executed across 9 frozen phases (G-ACA-1/2 + Phases 0–8) under the CLSC-OPS-001 phase execution operating procedure. Every phase followed a mandatory eight-step cycle: implement, deliver, structured peer review, publish findings, rework, verify, freeze, and package.

The program delivered a complete platform baseline comprising: a 5D phase-state mathematical kernel with three-sphere deconstruction; an exact/approximate boundary codec with SHA-256 verification; a three-tier memory runtime (VRAM/RAM/SSD) with LRU eviction and prefetch; a distributed mesh memory manager with locality-aware placement and node-loss handling; a triadic materialization policy engine (TMTE); a hierarchical resonance long-memory engine (HRE); and an enterprise hardening layer with hash-chained audit trail, cross-subsystem observability, deployment configuration validation, and deterministic acceptance suite.

Final validation state: 273 tests passed, 3 GPU-hardware skipped, 0 failed. 134 files across the fork. Zero regression at every phase boundary. Full rollback chain from Phase 8 back to G-ACA-1.

## 2. Final Architecture Overview

```
┌─────────────────────────────────────────────────────┐
│                  Enterprise Layer                     │
│   Audit Trail │ Observability │ Config │ Backup      │
├─────────────────────────────────────────────────────┤
│                    TMTE Engine                        │
│   Materialization Policy: keep / partial / decode     │
├──────────────┬──────────────────────────────────────┤
│  HRE Engine  │         PNM Runtime                   │
│  Anchors     │   VRAM (hot) → RAM (warm) → SSD (cold)│
│  Sessions    │   Prefetch │ Eviction │ Thrash Detect  │
│  Re-entry    ├──────────────────────────────────────┤
│  Drift Corr. │      Distributed Mesh Manager         │
│              │   Registry │ Remote Fetch │ Node Mgmt  │
├──────────────┴──────────────────────────────────────┤
│                    PNM Codec                          │
│   Encode (exact→phase) │ Decode (phase→exact/approx) │
├─────────────────────────────────────────────────────┤
│              5D Phase-State Kernel                    │
│   State Engine │ Projections │ Dynamics │ Metrics     │
├─────────────────────────────────────────────────────┤
│              ACA Mesh (G-ACA-1/2)                    │
│   Coordinator │ Node Model │ Adapter │ Compute       │
└─────────────────────────────────────────────────────┘
```

## 3. Phase-by-Phase Summary

### G-ACA-1 — Fork Provisioned (2026-04-05)
Provisioned the ACA fork from the frozen cnx-platform-v2.0.0-rsp-mvp baseline. Established the dual-mode architecture (CNX-integrated + standalone), 12 architectural invariants, compute server, client, adapter, preflight, and logging. 33 passed + 3 GPU-skipped.

### G-ACA-2 — Mesh Single-Node Baseline (2026-04-05)
Implemented the ACA mesh coordinator for single-node bounded compute: deterministic partitioning (≥64 vectors, ≥128×128 matrix), dispatch, aggregation, and explicit fallback. Mesh metadata additive only — caller contract preserved. 28 additional tests.

### Phase 0+1 — Baseline + Math Kernel (2026-04-06)
Froze terminology (17 terms), subsystem boundaries (5 subsystems), interface contracts (PhaseStateV1, kernel interface), and all non-goals. Implemented the 5D phase-state kernel with cartesian↔polar conversion, three-sphere deconstruction, reference dynamics (Euler integration with dot-product coupling), triadic coherence/resonance/stability metrics, deterministic seeded simulator with reproducibility verification, and fail-closed refusal model (6 conditions from RSP §13.3). NaN/Inf guards added during peer review rework. 38 tests.

### Phase 2 — Codec (2026-04-06)
Built the exact/approximate boundary codec: encoder converts numpy arrays to phase-native form, decoder reconstructs with SHA-256 hash verification for exact mode. Schema versioning (PNMCodecV1). All invalid decode paths refuse with logged reason. Unused imports caught and removed during peer review. 29 tests.

### Phase 3 — Single-Node RAM-Tier Runtime (2026-04-06)
Integrated kernel and codec into a two-tier runtime (VRAM hot + RAM warm) with working-set tracking, LRU eviction, prefetch promotion (warm→hot), materialization scheduling, thrash detection, and full observability (metrics + event trace). Hot-set constraint M_hot ≤ M_VRAM enforced at all times. 30 tests.

### Phase 4 — SSD Cold-Tier (2026-04-06)
Added SSD as cold storage below RAM. Three-tier eviction chain (VRAM→RAM→SSD→drop). States survive RAM eviction by demoting to SSD. Cold-state recovery materializes byte-exact via VRAM promotion. SSD disabled: behavior identical to Phase 3 (no silent dependency). 16 tests.

### Phase 5 — ACA Mesh (2026-04-06)
Extended to multi-node placement: distributed state registry with node health tracking, remote fetch/materialization (byte-exact), locality-aware placement (zone preference with fallback), node loss with graceful degradation, node recovery, commit/rollback, and location traceability. Effective capacity scales with node count. 26 tests.

### Phase 6 — TMTE Policy (2026-04-06)
Replaced static materialization with triadic routing: three actions (keep phase-native, partial materialize, full decode), deterministic cost model (Q/L/M/R scoring), full score traces per decision, fallback escalation with logging, forced full-decode on exact requirement. TMTE achieves lower materialization cost than static full-decode policy. 21 tests.

### Phase 7 — HRE Long-Memory (2026-04-06)
Integrated hierarchical resonance as long-horizon structural memory: HREAnchorV1 objects with coherence/resonance/u3 snapshots, session continuity with ordered anchor chains, structural re-entry without literal replay, drift correction via u3 L2 distance, stability tracking, and session recall benchmarks. 27 tests.

### Phase 8 — Enterprise Platform (2026-04-06)
Hardened to enterprise baseline: hash-chained immutable audit trail with tamper detection, cross-subsystem observability suite, versioned deployment configuration with fail-closed validation, backup/restore with chain integrity verification, and deterministic 6-subsystem acceptance suite. 25 tests.

## 4. Frozen Baseline Registry

| Phase | Freeze Label | Date | Tests | Rollback Target |
|---|---|---|---|---|
| G-ACA-1 | `cnx-aca-fork G-ACA-1` | 2026-04-05 | 33+3 | Pre-fork (cnx-platform-v2.0.0-rsp-mvp) |
| G-ACA-2 | `ACA Mesh — Single-Node Baseline` | 2026-04-05 | 61+3 | G-ACA-1 |
| Phase 0+1 | `PHASE_0_BASELINE_FROZEN` + `PHASE_1_MATH_KERNEL_FROZEN` | 2026-04-06 | 99+3 | G-ACA-2 |
| Phase 2 | `PHASE_2_CODEC_FROZEN` | 2026-04-06 | 128+3 | Phase 0+1 |
| Phase 3 | `PHASE_3_SINGLE_NODE_RAM_FROZEN` | 2026-04-06 | 158+3 | Phase 2 |
| Phase 4 | `PHASE_4_SSD_TIER_FROZEN` | 2026-04-06 | 174+3 | Phase 3 |
| Phase 5 | `PHASE_5_ACA_MESH_FROZEN` | 2026-04-06 | 200+3 | Phase 4 |
| Phase 6 | `PHASE_6_TMTE_POLICY_FROZEN` | 2026-04-06 | 221+3 | Phase 5 |
| Phase 7 | `PHASE_7_HRE_MEMORY_FROZEN` | 2026-04-06 | 248+3 | Phase 6 |
| Phase 8 | `PHASE_8_ENTERPRISE_BASELINE_FROZEN` | 2026-04-06 | 273+3 | Phase 7 |

Per-file integrity hashes are recorded in each phase's `PHASE_N_CHECKPOINT.md`.

## 5. Final Test Summary

| Suite | Tests Passed | Skipped | Failed |
|---|---|---|---|
| ACA G-ACA-1 (integrated, standalone, contract, degraded, GPU) | 33 | 3 | 0 |
| ACA G-ACA-2 (mesh 8 categories) | 28 | 0 | 0 |
| PNM Phase 0+1 (kernel, projections, metrics, simulator, refusal, NaN/Inf) | 38 | 0 | 0 |
| PNM Phase 2 (exact mode, approximate, refusal, schema, edge cases) | 29 | 0 | 0 |
| PNM Phase 3 (place, materialize, tiers, prefetch, eviction, thrash, benchmark) | 30 | 0 | 0 |
| PNM Phase 4 (SSD cold store, chain, recovery, acceptance) | 16 | 0 | 0 |
| PNM Phase 5 (registry, remote fetch, locality, node loss, capacity) | 26 | 0 | 0 |
| PNM Phase 6 (decision engine, cost model, traces, fallback, benchmark) | 21 | 0 | 0 |
| PNM Phase 7 (anchors, sessions, re-entry, drift, recall) | 27 | 0 | 0 |
| PNM Phase 8 (audit, observability, config, backup, acceptance, security) | 25 | 0 | 0 |
| **Total** | **273** | **3** | **0** |

The 3 skipped tests are GPU-hardware-dependent (ACA G-ACA-1). They skip gracefully on CPU-only environments — skip is not failure.

## 6. Known Limitations

| Limitation | Scope | Phase |
|---|---|---|
| Euler integration first-order | Accumulates error over long runs (>1000 steps) | Phase 1 |
| Approximate codec reconstruction limited to 5D | Arrays >5 elements: only first 5 reconstructed from phase state | Phase 2 |
| Codec log unbounded in-memory | Acceptable for validation; needs bounding for production | Phase 8 |
| Tier latencies are configuration metadata, not enforced delays | Functional validation only | Phase 3 |
| SSD tier is simulated in-memory | No actual disk I/O | Phase 4 |
| Mesh is simulated (no network transport) | Logical multi-node, no real network | Phase 5 |
| TMTE cost model weights are hand-tuned | Not learned/calibrated | Phase 6 |
| HRE storage_reduction metric is simplified | Placeholder formula | Phase 7 |
| Operator runbooks are functional (code-based), not prose | Prose runbooks deferred to production | Phase 8 |
| Authn/authz is a model, not production implementation | Placeholder | Phase 8 |

## 7. Operational Conclusions

The ACA PNM program has demonstrated, through frozen phase-gated validation, that the phase-native memory architecture is structurally sound, deterministically testable, and capable of supporting the intended memory hierarchy model. Specifically:

1. The 5D phase-state kernel produces stable, reproducible dynamics with measurable coherence and resonance metrics.
2. The exact/approximate codec preserves byte-exact memory through the phase boundary and refuses on all invalid decode conditions.
3. The three-tier runtime (VRAM/RAM/SSD) enforces the hot-set constraint, provides useful warm-tier staging, and handles cold-state recovery.
4. The distributed mesh extends effective capacity across multiple nodes with location traceability and graceful node degradation.
5. The TMTE policy engine achieves lower materialization cost than static full-decode on mixed workloads.
6. The HRE long-memory layer provides structural session continuity without literal replay.
7. The enterprise layer provides tamper-evident audit, cross-subsystem observability, and deterministic acceptance validation.

These results are bounded to the validated workload families and test conditions. They do not constitute universal performance claims.

---

**End of master documentation.**
