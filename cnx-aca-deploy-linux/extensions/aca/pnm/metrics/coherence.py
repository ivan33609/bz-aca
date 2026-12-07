# Copyright (c) 2026 Carlonoscopen, LLC. All rights reserved.
"""
PNM Metrics — Coherence, Resonance, Reconstruction, Stability

Implements the canonical metrics from Internal Developer Handoff §8.

All metrics are deterministic and reproducible.
Stability score is internal control only — not customer-facing.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from ..kernel.state_engine import PhaseStateV1, PhaseKernel


@dataclass(frozen=True)
class MetricResult:
    """Result of a metric computation with interpretation."""
    name: str
    value: float
    interpretation: str


def triadic_coherence(state: PhaseStateV1) -> MetricResult:
    """
    Triadic coherence score (§8.1).

    C = (1/3)(u₁·u₂ + u₁·u₃ + u₂·u₃)

    Interpretation:
      C ≈ 1  — strong alignment
      C ≈ 0  — partial independence
      C < 0  — conflicting or unstable structure
    """
    c12 = float(np.dot(state.u1, state.u2))
    c13 = float(np.dot(state.u1, state.u3))
    c23 = float(np.dot(state.u2, state.u3))
    C = (c12 + c13 + c23) / 3.0

    if C > 0.5:
        interp = "strong alignment"
    elif C > -0.1:
        interp = "partial independence"
    else:
        interp = "conflicting or unstable"

    return MetricResult(name="triadic_coherence", value=C, interpretation=interp)


def phase_resonance(state: PhaseStateV1) -> MetricResult:
    """
    Phase resonance score (§8.2).

    P = cos(Δφ)

    Interpretation:
      P ≈  1 — resonant
      P ≈  0 — orthogonal
      P ≈ -1 — opposed
    """
    P = math.cos(state.delta_phi)

    if P > 0.5:
        interp = "resonant"
    elif P > -0.5:
        interp = "orthogonal"
    else:
        interp = "opposed"

    return MetricResult(name="phase_resonance", value=P, interpretation=interp)


def reconstruction_error(
    original_X: np.ndarray, state: PhaseStateV1
) -> MetricResult:
    """
    Reconstruction error (§8.3).

    εₓ = ‖X − X̂‖₂

    Measures the L2 distance between the original cartesian state
    and the state reconstructed from the phase representation.
    """
    reconstructed_X = PhaseKernel.to_cartesian(state)
    eps = float(np.linalg.norm(original_X - reconstructed_X))

    if eps < 1e-10:
        interp = "exact"
    elif eps < 1e-3:
        interp = "negligible"
    elif eps < 1e-1:
        interp = "bounded"
    else:
        interp = "significant"

    return MetricResult(name="reconstruction_error", value=eps, interpretation=interp)


def stability_score(
    state: PhaseStateV1,
    original_X: np.ndarray | None = None,
    *,
    alpha: float = 0.4,
    beta: float = 0.4,
    gamma: float = 0.2,
) -> MetricResult:
    """
    Stability score (§8.4).

    S = αC + βP − γεₓ

    Internal control metric only. Do not expose as customer-facing.
    """
    C = triadic_coherence(state).value
    P = phase_resonance(state).value

    if original_X is not None:
        eps = reconstruction_error(original_X, state).value
    else:
        eps = 0.0

    S = alpha * C + beta * P - gamma * eps

    if S > 0.5:
        interp = "stable"
    elif S > 0.0:
        interp = "marginal"
    else:
        interp = "unstable"

    return MetricResult(name="stability_score", value=S, interpretation=interp)


def compute_all_metrics(
    state: PhaseStateV1,
    original_X: np.ndarray | None = None,
) -> dict[str, MetricResult]:
    """Compute all metrics for a phase state."""
    results = {
        "coherence": triadic_coherence(state),
        "resonance": phase_resonance(state),
    }
    if original_X is not None:
        results["reconstruction_error"] = reconstruction_error(original_X, state)
        results["stability"] = stability_score(state, original_X)
    else:
        results["stability"] = stability_score(state)
    return results
