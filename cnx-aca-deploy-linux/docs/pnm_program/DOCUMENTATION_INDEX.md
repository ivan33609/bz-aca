---
© 2026 Carlonoscopen, LLC. All rights reserved.
PROPRIETARY AND CONFIDENTIAL — Internal use only.

Document:    ACA PNM Program — Documentation Index
Identifier:  CLSC-PNM-INDEX-001
Version:     1.0
Date:        2026-04-06
Owner:       Carlonoscopen, LLC
---

# ACA PNM Program — Documentation Index

This index is the top-level navigation map for the complete
ACA Phase-Native Memory program documentation package.

---

## 1. Master Program Documentation

| Document | Location |
|---|---|
| **Master Documentation** (executive summary, architecture, phase summaries, registry, conclusions) | `docs/pnm_program/master/ACA_PNM_MASTER_DOCUMENTATION.md` |

## 2. Technical Documentation Set

| Document | Location |
|---|---|
| System Architecture | `docs/pnm_program/technical/SYSTEM_ARCHITECTURE.md` |
| Mathematical Reference | `docs/pnm_program/technical/MATHEMATICAL_REFERENCE.md` |
| Runtime and Memory Hierarchy | `docs/pnm_program/technical/RUNTIME_MEMORY_HIERARCHY.md` |
| ACA Mesh and Distributed Registry | `docs/pnm_program/technical/ACA_MESH_DISTRIBUTED.md` |
| TMTE Policy Engine | `docs/pnm_program/technical/TMTE_POLICY_ENGINE.md` |
| HRE Long-Memory | `docs/pnm_program/technical/HRE_LONG_MEMORY.md` |
| Codec and Schema Versioning | `docs/pnm_program/technical/CODEC_SCHEMA_VERSIONING.md` |
| Observability, Audit, Backup, Recovery | `docs/pnm_program/technical/OBSERVABILITY_AUDIT_BACKUP.md` |
| Operator and Deployment Guide | `docs/pnm_program/technical/OPERATOR_DEPLOYMENT.md` |
| Configuration and Validation Guide | `docs/pnm_program/technical/CONFIGURATION_VALIDATION.md` |
| Failure Modes, Refusal, Rollback | `docs/pnm_program/technical/FAILURE_REFUSAL_ROLLBACK.md` |

## 3. Legal and IP Documentation

| Document | Location |
|---|---|
| Legal Notice Package (copyright, IP, disclaimers, third-party) | `docs/pnm_program/legal/CLSC_LEGAL_NOTICE_PACKAGE.md` |
| Public-Safe Documentation Recommendation | `docs/pnm_program/legal/PUBLIC_SAFE_RECOMMENDATION.md` |

## 4. Governing Procedures and Control

| Document | Location |
|---|---|
| **Documentation Control Statement** (authoritative record identification) | `DOCUMENTATION_CONTROL.md` |
| Phase Execution Operating Procedure (CLSC-OPS-001 v1.1) | `CLSC_PHASE_EXECUTION_PROCEDURE.md` |
| Documentation Standard (CLSC-DOC-STD-001) | `CLSC_DOCUMENTATION_STANDARD.md` |

## 5. Phase Records (per-phase lifecycle artifacts)

| Phase | Location |
|---|---|
| Phase 0 Baseline Freeze | `extensions/aca/pnm/PHASE_0_BASELINE_FREEZE.md` |
| Phase 0+1 (scope, review, rework, validation, manifest, checkpoint, completion) | `extensions/aca/pnm/phase_0_1/` |
| Phase 2 Codec | `extensions/aca/pnm/phase_2/` |
| Phase 3 Runtime | `extensions/aca/pnm/phase_3/` |
| Phase 4 SSD | `extensions/aca/pnm/phase_4/` |
| Phase 5 Mesh | `extensions/aca/pnm/phase_5/` |
| Phase 6 TMTE | `extensions/aca/pnm/phase_6/` |
| Phase 7 HRE | `extensions/aca/pnm/phase_7/` |
| Phase 8 Enterprise | `extensions/aca/pnm/phase_8/` |

## 6. ACA Foundation (pre-PNM)

| Document | Location |
|---|---|
| ACA Architectural Invariants | `ACA_ARCHITECTURAL_INVARIANTS.md` |
| Frozen Baseline Reference | `FROZEN_BASELINE_REF.md` |
| Fork Status | `FORK_STATUS.md` |
| G-ACA-1 artifacts (manifest, validation, checkpoint) | `G_ACA_1_*.md` |
| G-ACA-2 artifacts (manifest, validation, checkpoint) | `G_ACA_2_*.md` |
| Mesh Freeze Note | `ACA_MESH_SINGLE_NODE_BASELINE_FREEZE.md` |

## 7. Source Code

| Package | Location | Purpose |
|---|---|---|
| ACA core + mesh | `extensions/aca/` (excluding pnm/) | Compute adapter, mesh coordinator |
| ACA standalone | `aca_standalone/` | Standalone entry point |
| PNM kernel | `extensions/aca/pnm/kernel/` | State engine, refusal |
| PNM codec | `extensions/aca/pnm/codec/` | Encoder/decoder |
| PNM runtime | `extensions/aca/pnm/runtime/` | Tier model, engine |
| PNM distributed | `extensions/aca/pnm/distributed/` | Registry, mesh manager |
| PNM TMTE | `extensions/aca/pnm/tmte/` | Decision engine |
| PNM HRE | `extensions/aca/pnm/hre/` | Anchor engine |
| PNM enterprise | `extensions/aca/pnm/enterprise/` | Platform hardening |
| PNM metrics | `extensions/aca/pnm/metrics/` | Coherence, resonance |
| PNM simulator | `extensions/aca/pnm/simulator/` | Seeded harness |

## 8. Test Suites

| Suite | Location | Tests |
|---|---|---|
| ACA integrated/standalone/contract/degraded/GPU | `tests/aca/test_aca_*.py` | 61+3 |
| ACA mesh | `tests/aca/test_aca_mesh.py` | 28 |
| PNM Phase 1 kernel | `extensions/aca/pnm/tests/test_phase1_kernel.py` | 38 |
| PNM Phase 2 codec | `extensions/aca/pnm/tests/test_phase2_codec.py` | 29 |
| PNM Phase 3 runtime | `extensions/aca/pnm/tests/test_phase3_runtime.py` | 30 |
| PNM Phase 4 SSD | `extensions/aca/pnm/tests/test_phase4_ssd.py` | 16 |
| PNM Phase 5 mesh | `extensions/aca/pnm/tests/test_phase5_mesh.py` | 26 |
| PNM Phase 6 TMTE | `extensions/aca/pnm/tests/test_phase6_tmte.py` | 21 |
| PNM Phase 7 HRE | `extensions/aca/pnm/tests/test_phase7_hre.py` | 27 |
| PNM Phase 8 enterprise | `extensions/aca/pnm/tests/test_phase8_enterprise.py` | 25 |

---

**Total: 273 passed, 3 skipped, 0 failed.**

---

**End of documentation index.**
