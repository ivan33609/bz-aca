# Copyright (c) 2026 Carlonoscopen, LLC. All rights reserved.
"""
PNM Simulator — Deterministic Seeded Simulation Harness

Produces reproducible simulation runs of the 5D phase-state kernel.

Requirements from §7 and §18:
  - Seeded runs only
  - Every transition must be reproducible
  - No opaque learned dynamics in Phase 1
  - f₁, f₂, g are simple and deterministic
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np

from ..kernel.state_engine import PhaseStateV1, PhaseKernel, DynamicsParams
from ..metrics.coherence import compute_all_metrics, MetricResult


@dataclass
class SimulationStep:
    """Record of a single simulation step."""
    step_index: int
    time: float
    state: PhaseStateV1
    metrics: dict[str, MetricResult]


@dataclass
class SimulationResult:
    """Complete simulation run result."""
    seed: int
    n_steps: int
    dt: float
    params: DynamicsParams
    initial_X: np.ndarray
    steps: list[SimulationStep] = field(default_factory=list)
    final_state: PhaseStateV1 | None = None
    reproducibility_hash: str = ""

    def metric_trace(self, metric_name: str) -> list[float]:
        """Extract a metric value trace across all steps."""
        return [s.metrics[metric_name].value for s in self.steps
                if metric_name in s.metrics]


class PhaseSimulator:
    """
    Deterministic seeded simulator for the 5D phase-state kernel.

    All randomness is controlled via the seed. Given the same
    seed, parameters, and step count, the output is identical.
    """

    def __init__(self, seed: int = 42):
        self._seed = seed
        self._rng = np.random.default_rng(seed)

    def generate_initial_state(self, scale: float = 1.0) -> np.ndarray:
        """
        Generate a deterministic initial 5D state from the seed.

        Returns a cartesian vector X ∈ ℝ⁵.
        """
        return self._rng.standard_normal(5).astype(np.float64) * scale

    def run(
        self,
        initial_X: np.ndarray | None = None,
        *,
        n_steps: int = 100,
        dt: float = 0.01,
        params: DynamicsParams | None = None,
        scale: float = 1.0,
    ) -> SimulationResult:
        """
        Run a deterministic simulation.

        Parameters
        ----------
        initial_X : ndarray or None
            Initial 5D state. If None, generated from seed.
        n_steps : int
            Number of time steps.
        dt : float
            Time step size.
        params : DynamicsParams or None
            Dynamics parameters. Defaults to standard params.
        scale : float
            Scale for generated initial state.

        Returns
        -------
        SimulationResult with full step-by-step trace.
        """
        if params is None:
            params = DynamicsParams()
        if initial_X is None:
            initial_X = self.generate_initial_state(scale=scale)

        # Build initial phase state
        state = PhaseKernel.from_cartesian(initial_X, state_id="sim-0", timestamp=0.0)

        result = SimulationResult(
            seed=self._seed,
            n_steps=n_steps,
            dt=dt,
            params=params,
            initial_X=initial_X.copy(),
        )

        # Record initial step
        metrics = compute_all_metrics(state, initial_X)
        result.steps.append(SimulationStep(
            step_index=0, time=0.0, state=state, metrics=metrics,
        ))

        # Evolve
        for i in range(1, n_steps + 1):
            state = PhaseKernel.step(state, params, dt)
            current_X = PhaseKernel.to_cartesian(state)
            metrics = compute_all_metrics(state, current_X)
            result.steps.append(SimulationStep(
                step_index=i,
                time=round(i * dt, 10),
                state=state,
                metrics=metrics,
            ))

        result.final_state = state

        # Reproducibility hash: hash of final state values
        final_X = PhaseKernel.to_cartesian(state)
        hash_input = np.concatenate([initial_X, final_X])
        result.reproducibility_hash = _hash_array(hash_input)

        return result

    def verify_reproducibility(
        self,
        result: SimulationResult,
    ) -> bool:
        """
        Re-run the simulation and verify the result matches.
        """
        # Re-create simulator with same seed
        verifier = PhaseSimulator(seed=result.seed)
        re_result = verifier.run(
            initial_X=result.initial_X.copy(),
            n_steps=result.n_steps,
            dt=result.dt,
            params=result.params,
        )
        return re_result.reproducibility_hash == result.reproducibility_hash


def _hash_array(arr: np.ndarray) -> str:
    """Deterministic hash of a numpy array."""
    import hashlib
    return hashlib.sha256(arr.tobytes()).hexdigest()[:16]
