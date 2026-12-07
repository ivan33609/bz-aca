---
© 2026 Carlonoscopen, LLC. All rights reserved.
PROPRIETARY AND CONFIDENTIAL — Internal use only.

Document:    Mathematical Reference
Identifier:  CLSC-PNM-MATH-001
Version:     1.0
Date:        2026-04-06
Owner:       Carlonoscopen, LLC
---

# PNM Mathematical Reference

## 5D Phase-State Representation (§6.1)

State vector: X = (x₁, x₂, x₃, x₄, x₅) ∈ ℝ⁵

Polar decomposition:
- x₁ = r₁ cos(φ₁), x₂ = r₁ sin(φ₁) — phase channel 1
- x₃ = r₂ cos(φ₂), x₄ = r₂ sin(φ₂) — phase channel 2
- x₅ = h — lift/axial state

## Three-Sphere Deconstruction (§6.2)

- u₁ = (r₁ cos φ₁, r₁ sin φ₁, h) / √(r₁² + h²) ∈ S²
- u₂ = (r₂ cos φ₂, r₂ sin φ₂, h) / √(r₂² + h²) ∈ S²
- u₃ = (r₁, r₂, h) / √(r₁² + r₂² + h²) ∈ S²

## Canonical Phase-Native Memory Object (§6.3)

M_phase = (ρ, u₁, u₂, u₃, Δφ, κ) where ρ = √(r₁² + r₂² + h²), Δφ = φ₁ − φ₂, κ = coupling state.

## Reference Dynamics (§7)

- φ̇₁ = ω₁ + f₁(u₂, u₃), where f₁ = coupling_strength · (u₂ · u₃)
- φ̇₂ = ω₂ + f₂(u₁, u₃), where f₂ = coupling_strength · (u₁ · u₃)
- ṙ₁ = a₁ − b₁r₁ + q₁
- ṙ₂ = a₂ − b₂r₂ + q₂
- ḣ = g(u₁, u₂, u₃), where g = coupling_strength · (u₁ · u₂)

Integration: first-order Euler. Deterministic, seeded.

## Metrics (§8)

- Triadic coherence: C = (1/3)(u₁·u₂ + u₁·u₃ + u₂·u₃)
- Phase resonance: P = cos(Δφ)
- Reconstruction error: εₓ = ‖X − X̂‖₂
- Stability score: S = αC + βP − γεₓ (internal control only)

## TMTE Objective (§10)

J(a|q) = w_Q·Q(a,q) − w_L·L(a,q) − w_M·M(a,q) − w_R·R(a,q)

Action set: a₀ (keep phase-native), a₁ (partial materialize), a₂ (full decode). Choose a* = argmax J(a|q).

## Effective Memory Model (§9.1)

M_effective = M_VRAM + η_R·M_RAM + η_S·M_SSD + η_A·M_ACA, where 0 ≤ η ≤ 1.
