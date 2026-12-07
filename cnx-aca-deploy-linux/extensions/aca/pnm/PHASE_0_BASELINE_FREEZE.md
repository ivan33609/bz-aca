---
© 2026 Carlonoscopen, LLC. All rights reserved.
PROPRIETARY AND CONFIDENTIAL — Internal use only.
Unauthorized disclosure, reproduction, or distribution is prohibited.

Document:    Phase 0 — Baseline and Contract Freeze
Class:       AG (Architectural Governance)
Version:     1.0
Date:        2026-04-06
Status:      Frozen baseline
Owner:       Carlonoscopen, LLC
Gate/Phase:  PHASE_0_BASELINE_FROZEN
---

# Phase 0 — Baseline and Contract Freeze

## 1. Glossary

| Term | Definition |
|---|---|
| Phase-native memory | Structured internal state used for continuity, compressed working memory, routing state, partial reconstruction, long-memory anchors, state summaries, and relational/coherence-preserving representations. |
| Exact memory | Memory that must remain byte-correct: files, protocol payloads, hashes, logs, ledgers, audit records, deterministic replay artifacts. |
| Materialization | Conversion of phase-native state into conventional execution form (bytes, tensors, pages, structured objects). |
| Refusal | Fail-closed behavior when decode, reconstruction, or materialization is outside admissible bounds. |
| Phase state | A 5D internal state vector X = (x₁, x₂, x₃, x₄, x₅) ∈ ℝ⁵ decomposed into two phase channels and an axial component. |
| Phase channel | A (rᵢ, φᵢ) polar pair representing amplitude and angle in a 2D subspace. |
| Lift / axial state | The scalar h component of the 5D state, orthogonal to both phase channels. |
| Three-sphere deconstruction | Three normalized projections u₁, u₂, u₃ ∈ S² derived from the 5D state. |
| Triadic coherence (C) | Mean pairwise dot product of the three sphere projections. |
| Phase resonance (P) | cos(Δφ) where Δφ = φ₁ − φ₂. |
| Reconstruction error (εₓ) | L2 norm between original state X and decoded state X̂. |
| Stability score (S) | Weighted combination: S = αC + βP − γεₓ. Internal control metric only. |
| ACA | Accelerated Compute Adapter — the memory orchestration substrate. Handles placement, prefetch, eviction, tier selection. |
| TMTE | Triadic Memory Transform Engine — controls materialization policy (keep phase-native / partial materialize / full decode). |
| HRE | Hierarchical Resonance Engine — long-horizon structural memory layer (anchors, session continuity, compressed re-entry). |
| PNM | Phase-Native Memory — the subsystem implemented in this program. |

## 2. Subsystem Boundaries

| Subsystem | Scope | Does NOT |
|---|---|---|
| PNM Kernel | 5D state representation, three-sphere projections, state evolution, metrics | Make materialization decisions, perform I/O, manage placement |
| PNM Codec | Encode exact→phase, decode phase→exact/approximate, refusal on invalid decode | Decide when to materialize, manage tiers |
| TMTE | Materialization policy: action selection (a₀ keep, a₁ partial, a₂ full decode), cost/quality scoring | Execute compute, store state, manage nodes |
| ACA | Placement, prefetch, eviction, remote fetch, tier selection, consistency, recovery | Interpret phase semantics, make quality judgments |
| HRE | Anchor formation/retrieval, session continuity, compressed re-entry, drift correction | Replace exact memory, perform general compute |

## 3. Interface Contracts

### 3.1 PhaseStateV1 (frozen structure)

```python
@dataclass
class PhaseStateV1:
    rho: float              # Total magnitude √(r₁² + r₂² + h²)
    u1: np.ndarray          # float[3] — sphere 1 projection
    u2: np.ndarray          # float[3] — sphere 2 projection
    u3: np.ndarray          # float[3] — sphere 3 projection
    delta_phi: float        # Phase difference φ₁ − φ₂
    kappa: float            # Coupling/coherence state variable
    metadata: StateMetadata # Provenance, timestamps, mode
```

### 3.2 Kernel Interface

```python
class PhaseKernel:
    def from_cartesian(X: ndarray[5]) -> PhaseStateV1
    def to_cartesian(state: PhaseStateV1) -> ndarray[5]
    def project_spheres(r1, phi1, r2, phi2, h) -> (u1, u2, u3)
    def coherence(state: PhaseStateV1) -> float
    def resonance(state: PhaseStateV1) -> float
    def stability(state: PhaseStateV1, alpha, beta, gamma) -> float
    def step(state: PhaseStateV1, params: DynamicsParams, dt: float) -> PhaseStateV1
```

### 3.3 Refusal Contract

The system MUST refuse (fail closed) when any of:
- Exact mode requested and byte equality cannot be guaranteed
- Reconstruction error exceeds configured threshold
- Coherence below minimum admissible threshold
- Drift exceeds maximum allowed bound
- Source provenance missing
- Unsupported representation version

## 4. Non-Goals (frozen)

This program is NOT:
- A literal replacement for GPU VRAM
- A physical equivalent to H100 silicon
- A universal improvement across all workloads
- A claim of exact symbolic reconstruction in all cases
- A frontier-scale dense-training platform
- A monolithic tensor-parallel replacement for high-bandwidth accelerator fabrics

## 5. Engineering Rules (frozen)

1. Keep exact memory exact.
2. Fail closed on undefined decode.
3. Do RAM tier before SSD tier.
4. Keep hot set inside VRAM.
5. No phase advances without frozen acceptance package.
6. No performance claims without benchmark evidence.
7. No universal claims from workload-specific wins.
8. All policy decisions must be explainable.
9. Determinism first; learned policy later.
10. Separate research success from product readiness.

## 6. Versioning

| Item | Version |
|---|---|
| PhaseStateV1 | v1.0 — frozen |
| Kernel interface | v1.0 — frozen |
| Coherence metric | v1.0 — frozen |
| Resonance metric | v1.0 — frozen |
| Stability score | v1.0 — internal only |

---

**Freeze tag:** `PHASE_0_BASELINE_FROZEN`
