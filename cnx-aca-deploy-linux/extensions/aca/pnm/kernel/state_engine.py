# Copyright (c) 2026 Carlonoscopen, LLC. All rights reserved.
"""
PNM Kernel — 5D Phase-State Engine

Implements the canonical 5D phase-state representation from the
Internal Developer Handoff §6.1 and §6.3.

State vector: X = (x₁, x₂, x₃, x₄, x₅) ∈ ℝ⁵
Decomposition:
  x₁ = r₁ cos(φ₁),  x₂ = r₁ sin(φ₁)    — phase channel 1
  x₃ = r₂ cos(φ₂),  x₄ = r₂ sin(φ₂)    — phase channel 2
  x₅ = h                                   — lift / axial state

Engineering rules enforced:
  - Determinism first (rule 9)
  - Fail closed on undefined state (rule 2)
  - All transitions reproducible (§7 guidance)
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any

import numpy as np


# -------------------------------------------------------------------
# State Metadata
# -------------------------------------------------------------------

@dataclass
class StateMetadata:
    """Provenance and tracking metadata for a phase state."""
    state_id: str = ""
    timestamp: float = 0.0
    mode: str = "phase"           # "phase" | "exact" | "approximate"
    provenance: str = ""
    exact_boundary_ref: str = ""
    version: str = "PhaseStateV1"


# -------------------------------------------------------------------
# PhaseStateV1 — Canonical phase-native memory object (§6.3)
# -------------------------------------------------------------------

@dataclass
class PhaseStateV1:
    """
    Canonical phase-native memory object.

    Fields:
      rho       — total magnitude √(r₁² + r₂² + h²)
      u1        — sphere 1 projection ∈ S² (float[3])
      u2        — sphere 2 projection ∈ S² (float[3])
      u3        — sphere 3 projection ∈ S² (float[3])
      delta_phi — phase difference φ₁ − φ₂
      kappa     — coupling / coherence state variable
      metadata  — provenance, timestamps, mode
    """
    rho: float
    u1: np.ndarray          # shape (3,)
    u2: np.ndarray          # shape (3,)
    u3: np.ndarray          # shape (3,)
    delta_phi: float
    kappa: float
    metadata: StateMetadata = field(default_factory=StateMetadata)

    def is_valid(self) -> bool:
        """Check structural validity of the phase state."""
        if self.rho < 0:
            return False
        for u in (self.u1, self.u2, self.u3):
            if u.shape != (3,):
                return False
            norm = np.linalg.norm(u)
            if not (0.999 < norm < 1.001) and norm > 0:
                return False
        return True


# -------------------------------------------------------------------
# Polar Components — intermediate representation
# -------------------------------------------------------------------

@dataclass
class PolarComponents:
    """Intermediate polar decomposition of the 5D state."""
    r1: float
    phi1: float
    r2: float
    phi2: float
    h: float


# -------------------------------------------------------------------
# Dynamics Parameters (§7)
# -------------------------------------------------------------------

@dataclass
class DynamicsParams:
    """
    Parameters for reference dynamics (§7).

    Phase evolution:
      φ̇₁ = ω₁ + f₁(u₂, u₃)
      φ̇₂ = ω₂ + f₂(u₁, u₃)

    Amplitude evolution:
      ṙ₁ = a₁ − b₁·r₁ + q₁
      ṙ₂ = a₂ − b₂·r₂ + q₂

    Axial evolution:
      ḣ = g(u₁, u₂, u₃)
    """
    omega1: float = 1.0        # Base frequency, channel 1
    omega2: float = 1.0        # Base frequency, channel 2
    a1: float = 0.1            # Amplitude drive, channel 1
    a2: float = 0.1            # Amplitude drive, channel 2
    b1: float = 0.05           # Amplitude damping, channel 1
    b2: float = 0.05           # Amplitude damping, channel 2
    q1: float = 0.0            # External input, channel 1
    q2: float = 0.0            # External input, channel 2
    coupling_strength: float = 0.1  # Cross-channel coupling strength


# -------------------------------------------------------------------
# PhaseKernel — Core engine
# -------------------------------------------------------------------

_EPS = 1e-12  # Numerical safety floor


class PhaseKernel:
    """
    5D Phase-State Kernel.

    All operations are deterministic. No randomness unless
    explicitly seeded from outside.
    """

    # --- Cartesian ↔ Polar ↔ PhaseState conversions ---

    @staticmethod
    def cartesian_to_polar(X: np.ndarray) -> PolarComponents:
        """
        Convert 5D cartesian state to polar components.

        X = (x₁, x₂, x₃, x₄, x₅)
        → (r₁, φ₁, r₂, φ₂, h)
        """
        if X.shape != (5,):
            raise ValueError(f"Expected shape (5,), got {X.shape}")
        x1, x2, x3, x4, x5 = X
        r1 = math.sqrt(x1**2 + x2**2)
        phi1 = math.atan2(x2, x1)
        r2 = math.sqrt(x3**2 + x4**2)
        phi2 = math.atan2(x4, x3)
        h = x5
        return PolarComponents(r1=r1, phi1=phi1, r2=r2, phi2=phi2, h=h)

    @staticmethod
    def polar_to_cartesian(p: PolarComponents) -> np.ndarray:
        """
        Convert polar components back to 5D cartesian.

        (r₁, φ₁, r₂, φ₂, h) → (x₁, x₂, x₃, x₄, x₅)
        """
        return np.array([
            p.r1 * math.cos(p.phi1),
            p.r1 * math.sin(p.phi1),
            p.r2 * math.cos(p.phi2),
            p.r2 * math.sin(p.phi2),
            p.h,
        ], dtype=np.float64)

    @staticmethod
    def project_spheres(
        r1: float, phi1: float, r2: float, phi2: float, h: float
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Three-sphere deconstruction (§6.2).

        Returns (u₁, u₂, u₃) ∈ S² each.

        If any denominator is zero (degenerate state), returns
        zero vectors — caller must check validity.
        """
        # Sphere 1: (r₁ cos φ₁, r₁ sin φ₁, h) / √(r₁² + h²)
        d1 = math.sqrt(r1**2 + h**2)
        if d1 < _EPS:
            u1 = np.zeros(3, dtype=np.float64)
        else:
            u1 = np.array([r1 * math.cos(phi1), r1 * math.sin(phi1), h],
                          dtype=np.float64) / d1

        # Sphere 2: (r₂ cos φ₂, r₂ sin φ₂, h) / √(r₂² + h²)
        d2 = math.sqrt(r2**2 + h**2)
        if d2 < _EPS:
            u2 = np.zeros(3, dtype=np.float64)
        else:
            u2 = np.array([r2 * math.cos(phi2), r2 * math.sin(phi2), h],
                          dtype=np.float64) / d2

        # Sphere 3: (r₁, r₂, h) / √(r₁² + r₂² + h²)
        d3 = math.sqrt(r1**2 + r2**2 + h**2)
        if d3 < _EPS:
            u3 = np.zeros(3, dtype=np.float64)
        else:
            u3 = np.array([r1, r2, h], dtype=np.float64) / d3

        return u1, u2, u3

    @classmethod
    def from_cartesian(cls, X: np.ndarray, **meta_kwargs) -> PhaseStateV1:
        """
        Build a PhaseStateV1 from a 5D cartesian vector.

        Raises ValueError on NaN or Inf inputs (fail-closed).
        """
        if X.shape != (5,):
            raise ValueError(f"Expected shape (5,), got {X.shape}")
        if np.any(np.isnan(X)):
            raise ValueError("NaN in input state — fail closed (engineering rule 2)")
        if np.any(np.isinf(X)):
            raise ValueError("Inf in input state — fail closed (engineering rule 2)")
        p = cls.cartesian_to_polar(X)
        u1, u2, u3 = cls.project_spheres(p.r1, p.phi1, p.r2, p.phi2, p.h)
        rho = math.sqrt(p.r1**2 + p.r2**2 + p.h**2)
        delta_phi = p.phi1 - p.phi2
        # Initial kappa: coherence at construction
        kappa = float(np.mean([np.dot(u1, u2), np.dot(u1, u3), np.dot(u2, u3)]))
        metadata = StateMetadata(**meta_kwargs) if meta_kwargs else StateMetadata()
        return PhaseStateV1(
            rho=rho, u1=u1, u2=u2, u3=u3,
            delta_phi=delta_phi, kappa=kappa,
            metadata=metadata,
        )

    @classmethod
    def to_cartesian(cls, state: PhaseStateV1) -> np.ndarray:
        """
        Reconstruct a 5D cartesian vector from a PhaseStateV1.

        This is the inverse path: phase-native → cartesian.
        Uses the sphere projections and rho to recover polar
        components, then converts to cartesian.

        Note: this reconstruction may be approximate if the
        state has evolved through dynamics. The reconstruction
        error εₓ measures this gap.
        """
        # Recover h from u3: u3 = (r1, r2, h) / rho → h = rho * u3[2]
        h = state.rho * state.u3[2]

        # Recover r1, r2 from u3: r1 = rho * u3[0], r2 = rho * u3[1]
        r1 = state.rho * state.u3[0]
        r2 = state.rho * state.u3[1]

        # Recover phi1 from u1: u1 = (r1 cos φ₁, r1 sin φ₁, h) / d1
        # u1[0]/u1[1] = cos φ₁ / sin φ₁ → φ₁ = atan2(u1[1], u1[0])
        d1 = math.sqrt(r1**2 + h**2)
        if d1 < _EPS:
            phi1 = 0.0
        else:
            phi1 = math.atan2(state.u1[1], state.u1[0])

        # phi2 = phi1 - delta_phi
        phi2 = phi1 - state.delta_phi

        return np.array([
            r1 * math.cos(phi1),
            r1 * math.sin(phi1),
            r2 * math.cos(phi2),
            r2 * math.sin(phi2),
            h,
        ], dtype=np.float64)

    # --- State evolution (§7) ---

    @classmethod
    def step(
        cls,
        state: PhaseStateV1,
        params: DynamicsParams,
        dt: float,
    ) -> PhaseStateV1:
        """
        Advance the state by one time step using the reference
        dynamics from §7.

        All coupling functions f₁, f₂, g are kept simple and
        deterministic per Phase 1 guidance.
        """
        # Recover polar components from current state
        X = cls.to_cartesian(state)
        p = cls.cartesian_to_polar(X)

        # f₁(u₂, u₃) = coupling_strength * (u₂ · u₃)
        f1 = params.coupling_strength * float(np.dot(state.u2, state.u3))
        # f₂(u₁, u₃) = coupling_strength * (u₁ · u₃)
        f2 = params.coupling_strength * float(np.dot(state.u1, state.u3))
        # g(u₁, u₂, u₃) = coupling_strength * (u₁ · u₂)
        g = params.coupling_strength * float(np.dot(state.u1, state.u2))

        # Phase evolution
        dphi1 = params.omega1 + f1
        dphi2 = params.omega2 + f2

        # Amplitude evolution
        dr1 = params.a1 - params.b1 * p.r1 + params.q1
        dr2 = params.a2 - params.b2 * p.r2 + params.q2

        # Axial evolution
        dh = g

        # Euler integration (deterministic)
        new_phi1 = p.phi1 + dphi1 * dt
        new_phi2 = p.phi2 + dphi2 * dt
        new_r1 = max(0.0, p.r1 + dr1 * dt)   # Amplitude non-negative
        new_r2 = max(0.0, p.r2 + dr2 * dt)
        new_h = p.h + dh * dt

        # Reconstruct cartesian and build new state
        new_p = PolarComponents(
            r1=new_r1, phi1=new_phi1,
            r2=new_r2, phi2=new_phi2,
            h=new_h,
        )
        new_X = cls.polar_to_cartesian(new_p)
        new_state = cls.from_cartesian(new_X)

        # Preserve metadata with updated timestamp
        new_state.metadata = StateMetadata(
            state_id=state.metadata.state_id,
            timestamp=state.metadata.timestamp + dt,
            mode=state.metadata.mode,
            provenance=state.metadata.provenance,
            exact_boundary_ref=state.metadata.exact_boundary_ref,
            version=state.metadata.version,
        )
        return new_state
