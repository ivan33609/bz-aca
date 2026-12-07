# Copyright (c) 2026 Carlonoscopen, LLC. All rights reserved.
"""
Test Suite: PNM Phase 1 — Mathematical Kernel

Validates:
  1. 5D state representation and round-trip conversion
  2. Three-sphere projections (unit norm, correct geometry)
  3. Coherence and resonance metrics
  4. Deterministic seeded simulation
  5. Reproducibility across runs
  6. Refusal on invalid states
  7. Stable transition behavior
  8. Reconstruction error tracking
"""

import os
import sys
import math
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))

from extensions.aca.pnm.kernel.state_engine import (
    PhaseStateV1, PhaseKernel, PolarComponents, DynamicsParams, StateMetadata,
)
from extensions.aca.pnm.metrics.coherence import (
    triadic_coherence, phase_resonance, reconstruction_error,
    stability_score, compute_all_metrics,
)
from extensions.aca.pnm.simulator.harness import PhaseSimulator
from extensions.aca.pnm.kernel.refusal import (
    RefusalError, RefusalThresholds,
    validate_for_exact_decode, validate_for_approximate_decode,
    validate_state_integrity, check_drift,
)


class TestCartesianPolarRoundTrip(unittest.TestCase):
    """5D cartesian ↔ polar round-trip conversion."""

    def test_round_trip_identity(self):
        """Cartesian → polar → cartesian produces identical result."""
        X = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
        p = PhaseKernel.cartesian_to_polar(X)
        X_rec = PhaseKernel.polar_to_cartesian(p)
        np.testing.assert_allclose(X, X_rec, atol=1e-12)

    def test_round_trip_negative_values(self):
        X = np.array([-1.5, 0.5, -2.0, 3.0, -0.5])
        p = PhaseKernel.cartesian_to_polar(X)
        X_rec = PhaseKernel.polar_to_cartesian(p)
        np.testing.assert_allclose(X, X_rec, atol=1e-12)

    def test_round_trip_zero(self):
        X = np.zeros(5)
        p = PhaseKernel.cartesian_to_polar(X)
        X_rec = PhaseKernel.polar_to_cartesian(p)
        np.testing.assert_allclose(X, X_rec, atol=1e-12)

    def test_polar_components_correct(self):
        X = np.array([3.0, 4.0, 0.0, 0.0, 1.0])
        p = PhaseKernel.cartesian_to_polar(X)
        self.assertAlmostEqual(p.r1, 5.0, places=10)
        self.assertAlmostEqual(p.r2, 0.0, places=10)
        self.assertAlmostEqual(p.h, 1.0, places=10)

    def test_rejects_wrong_shape(self):
        with self.assertRaises(ValueError):
            PhaseKernel.cartesian_to_polar(np.array([1.0, 2.0, 3.0]))


class TestThreeSphereProjections(unittest.TestCase):
    """Three-sphere deconstruction (§6.2)."""

    def test_projections_unit_norm(self):
        """Each projection should be on S² (unit norm)."""
        X = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
        p = PhaseKernel.cartesian_to_polar(X)
        u1, u2, u3 = PhaseKernel.project_spheres(
            p.r1, p.phi1, p.r2, p.phi2, p.h
        )
        self.assertAlmostEqual(np.linalg.norm(u1), 1.0, places=10)
        self.assertAlmostEqual(np.linalg.norm(u2), 1.0, places=10)
        self.assertAlmostEqual(np.linalg.norm(u3), 1.0, places=10)

    def test_degenerate_state_zero_vector(self):
        """If r1=r2=h=0, projections are zero (degenerate)."""
        u1, u2, u3 = PhaseKernel.project_spheres(0, 0, 0, 0, 0)
        np.testing.assert_array_equal(u1, np.zeros(3))
        np.testing.assert_array_equal(u2, np.zeros(3))
        np.testing.assert_array_equal(u3, np.zeros(3))

    def test_sphere3_coupling_view(self):
        """u₃ should encode (r₁, r₂, h) normalized."""
        r1, r2, h = 3.0, 4.0, 5.0
        _, _, u3 = PhaseKernel.project_spheres(r1, 0.0, r2, 0.0, h)
        expected = np.array([r1, r2, h]) / math.sqrt(r1**2 + r2**2 + h**2)
        np.testing.assert_allclose(u3, expected, atol=1e-12)


class TestPhaseStateConstruction(unittest.TestCase):
    """PhaseStateV1 construction from cartesian."""

    def test_from_cartesian_valid(self):
        X = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
        state = PhaseKernel.from_cartesian(X)
        self.assertGreater(state.rho, 0)
        self.assertTrue(state.is_valid())

    def test_reconstruction_at_construction(self):
        """Immediately after construction, reconstruction error is ~0."""
        X = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
        state = PhaseKernel.from_cartesian(X)
        X_rec = PhaseKernel.to_cartesian(state)
        np.testing.assert_allclose(X, X_rec, atol=1e-10)


class TestMetrics(unittest.TestCase):
    """Coherence, resonance, reconstruction, stability metrics (§8)."""

    def setUp(self):
        self.X = np.array([1.0, 1.0, 1.0, 1.0, 1.0])
        self.state = PhaseKernel.from_cartesian(self.X)

    def test_coherence_bounded(self):
        C = triadic_coherence(self.state)
        self.assertGreaterEqual(C.value, -1.0)
        self.assertLessEqual(C.value, 1.0)

    def test_resonance_bounded(self):
        P = phase_resonance(self.state)
        self.assertGreaterEqual(P.value, -1.0)
        self.assertLessEqual(P.value, 1.0)

    def test_reconstruction_error_zero_at_construction(self):
        eps = reconstruction_error(self.X, self.state)
        self.assertAlmostEqual(eps.value, 0.0, places=10)

    def test_stability_score_positive_for_good_state(self):
        S = stability_score(self.state, self.X)
        self.assertGreater(S.value, 0.0)

    def test_compute_all_returns_all_metrics(self):
        metrics = compute_all_metrics(self.state, self.X)
        self.assertIn("coherence", metrics)
        self.assertIn("resonance", metrics)
        self.assertIn("reconstruction_error", metrics)
        self.assertIn("stability", metrics)


class TestSimulator(unittest.TestCase):
    """Deterministic seeded simulation harness."""

    def test_deterministic_same_seed(self):
        """Same seed, same params → identical results."""
        sim1 = PhaseSimulator(seed=42)
        sim2 = PhaseSimulator(seed=42)
        r1 = sim1.run(n_steps=50, dt=0.01)
        r2 = sim2.run(n_steps=50, dt=0.01)
        self.assertEqual(r1.reproducibility_hash, r2.reproducibility_hash)

    def test_different_seed_different_results(self):
        sim1 = PhaseSimulator(seed=42)
        sim2 = PhaseSimulator(seed=99)
        r1 = sim1.run(n_steps=50, dt=0.01)
        r2 = sim2.run(n_steps=50, dt=0.01)
        self.assertNotEqual(r1.reproducibility_hash, r2.reproducibility_hash)

    def test_verify_reproducibility(self):
        sim = PhaseSimulator(seed=42)
        result = sim.run(n_steps=100, dt=0.01)
        self.assertTrue(sim.verify_reproducibility(result))

    def test_step_count_correct(self):
        sim = PhaseSimulator(seed=42)
        result = sim.run(n_steps=50, dt=0.01)
        self.assertEqual(len(result.steps), 51)  # initial + 50 steps

    def test_metric_trace_extractable(self):
        sim = PhaseSimulator(seed=42)
        result = sim.run(n_steps=20, dt=0.01)
        trace = result.metric_trace("coherence")
        self.assertEqual(len(trace), 21)

    def test_stable_transition_no_nan(self):
        """No NaN or Inf values across a simulation run."""
        sim = PhaseSimulator(seed=42)
        result = sim.run(n_steps=200, dt=0.01)
        for step in result.steps:
            X = PhaseKernel.to_cartesian(step.state)
            self.assertFalse(np.any(np.isnan(X)), f"NaN at step {step.step_index}")
            self.assertFalse(np.any(np.isinf(X)), f"Inf at step {step.step_index}")

    def test_rho_stays_positive(self):
        """Rho (total magnitude) should remain non-negative."""
        sim = PhaseSimulator(seed=42)
        result = sim.run(n_steps=200, dt=0.01)
        for step in result.steps:
            self.assertGreaterEqual(step.state.rho, 0.0)


class TestRefusal(unittest.TestCase):
    """Refusal model — fail closed on invalid states and decode failures."""

    def setUp(self):
        self.X = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
        self.state = PhaseKernel.from_cartesian(
            self.X, provenance="test", state_id="test-1"
        )

    def test_exact_decode_passes_at_construction(self):
        """Immediately after construction, exact decode should pass."""
        validate_for_exact_decode(self.state, self.X)

    def test_exact_decode_refuses_on_error(self):
        """If state is perturbed, exact mode should refuse."""
        perturbed_X = self.X + np.array([0.0, 0.0, 0.0, 0.0, 1.0])
        with self.assertRaises(RefusalError) as ctx:
            validate_for_exact_decode(self.state, perturbed_X)
        self.assertIn("byte_equal", ctx.exception.reason)

    def test_approximate_decode_passes_within_threshold(self):
        validate_for_approximate_decode(self.state, self.X)

    def test_approximate_decode_refuses_on_large_error(self):
        perturbed_X = self.X + np.ones(5) * 10.0
        thresholds = RefusalThresholds(max_reconstruction_error=0.001)
        with self.assertRaises(RefusalError) as ctx:
            validate_for_approximate_decode(
                self.state, perturbed_X, thresholds=thresholds
            )
        self.assertIn("reconstruction_error", ctx.exception.reason)

    def test_refuses_missing_provenance(self):
        state_no_prov = PhaseKernel.from_cartesian(self.X)
        with self.assertRaises(RefusalError) as ctx:
            validate_for_exact_decode(state_no_prov, self.X)
        self.assertIn("provenance_missing", ctx.exception.reason)

    def test_refuses_unsupported_version(self):
        self.state.metadata.version = "PhaseStateV99"
        with self.assertRaises(RefusalError) as ctx:
            validate_state_integrity(self.state)
        self.assertIn("unsupported_representation_version", ctx.exception.reason)

    def test_refuses_low_coherence(self):
        """State with very low coherence should be refused."""
        # Construct a state with opposed projections
        state = PhaseStateV1(
            rho=1.0,
            u1=np.array([1.0, 0.0, 0.0]),
            u2=np.array([-1.0, 0.0, 0.0]),
            u3=np.array([0.0, 0.0, 1.0]),
            delta_phi=math.pi,
            kappa=-1.0,
            metadata=StateMetadata(version="PhaseStateV1"),
        )
        thresholds = RefusalThresholds(
            min_coherence=0.0, require_provenance=False
        )
        with self.assertRaises(RefusalError) as ctx:
            validate_state_integrity(state, thresholds=thresholds)
        self.assertIn("coherence_below", ctx.exception.reason)

    def test_drift_check_passes_within_bound(self):
        state2 = PhaseKernel.from_cartesian(self.X + np.ones(5) * 0.01)
        thresholds = RefusalThresholds(require_provenance=False)
        drift = check_drift(self.state, state2, thresholds=thresholds)
        self.assertGreater(drift, 0.0)

    def test_drift_check_refuses_excess(self):
        state2 = PhaseKernel.from_cartesian(self.X + np.ones(5) * 10.0)
        thresholds = RefusalThresholds(
            max_drift=0.1, require_provenance=False
        )
        with self.assertRaises(RefusalError) as ctx:
            check_drift(self.state, state2, thresholds=thresholds)
        self.assertIn("drift_exceeds", ctx.exception.reason)


class TestNaNInfGuards(unittest.TestCase):
    """B-2 rework: NaN and Inf input handling — fail closed."""

    def test_nan_input_refuses(self):
        X = np.array([1.0, 2.0, float('nan'), 4.0, 5.0])
        with self.assertRaises(ValueError) as ctx:
            PhaseKernel.from_cartesian(X)
        self.assertIn("NaN", str(ctx.exception))

    def test_inf_input_refuses(self):
        X = np.array([1.0, float('inf'), 3.0, 4.0, 5.0])
        with self.assertRaises(ValueError) as ctx:
            PhaseKernel.from_cartesian(X)
        self.assertIn("Inf", str(ctx.exception))

    def test_neg_inf_input_refuses(self):
        X = np.array([float('-inf'), 2.0, 3.0, 4.0, 5.0])
        with self.assertRaises(ValueError) as ctx:
            PhaseKernel.from_cartesian(X)
        self.assertIn("Inf", str(ctx.exception))

    def test_all_nan_refuses(self):
        X = np.full(5, float('nan'))
        with self.assertRaises(ValueError):
            PhaseKernel.from_cartesian(X)

    def test_all_inf_refuses(self):
        X = np.full(5, float('inf'))
        with self.assertRaises(ValueError):
            PhaseKernel.from_cartesian(X)

    def test_nan_in_metrics_does_not_silently_pass(self):
        """Metrics should not produce silent NaN results."""
        # A valid state should never produce NaN metrics
        X = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
        state = PhaseKernel.from_cartesian(X)
        metrics = compute_all_metrics(state, X)
        for name, m in metrics.items():
            self.assertFalse(
                math.isnan(m.value),
                f"Metric {name} produced NaN"
            )

    def test_extreme_magnitude_handled(self):
        """Very large but finite inputs should not produce NaN/Inf."""
        X = np.array([1e15, 1e15, 1e15, 1e15, 1e15])
        state = PhaseKernel.from_cartesian(X)
        self.assertFalse(math.isnan(state.rho))
        self.assertFalse(math.isinf(state.rho))
        X_rec = PhaseKernel.to_cartesian(state)
        self.assertFalse(np.any(np.isnan(X_rec)))
        self.assertFalse(np.any(np.isinf(X_rec)))


if __name__ == "__main__":
    unittest.main()
