# Copyright (c) 2026 Carlonoscopen, LLC. All rights reserved.
"""
Test Suite: PNM Phase 7 — HRE Long-Memory

Validates:
  1. Anchor formation — captures structural features
  2. Anchor retrieval — by id, stable-only, best-for-reentry
  3. Session continuity — session creation, anchor chaining
  4. Re-entry mechanism — structural re-entry from anchor
  5. Drift correction — drift updates, stability tracking
  6. Recall benchmarks — session stats, storage reduction
  7. Acceptance: useful continuity without literal replay
  8. Acceptance: stable anchors
  9. Acceptance: bounded drift
  10. Acceptance: measurable storage/replay reduction
"""

import os
import sys
import math
import time
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))

from extensions.aca.pnm.kernel.state_engine import PhaseKernel, DynamicsParams
from extensions.aca.pnm.hre.engine import HREEngine, HREAnchorV1, Session


def _make_state(X=None):
    if X is None:
        X = np.array([1.0, 2.0, 3.0, 4.0, 5.0], dtype=np.float64)
    return PhaseKernel.from_cartesian(X, provenance="test", state_id="test")


class TestAnchorFormation(unittest.TestCase):
    """Anchor captures structural features."""

    def setUp(self):
        self.hre = HREEngine()
        self.state = _make_state()

    def test_form_anchor(self):
        a = self.hre.form_anchor(self.state, semantic_summary="test anchor")
        self.assertIsNotNone(a.anchor_id)
        self.assertEqual(a.drift_score, 0.0)
        self.assertGreater(a.confidence, 0.0)

    def test_anchor_captures_coherence(self):
        a = self.hre.form_anchor(self.state)
        self.assertIsInstance(a.coherence, float)
        self.assertIsInstance(a.resonance, float)

    def test_anchor_captures_u3(self):
        a = self.hre.form_anchor(self.state)
        np.testing.assert_array_equal(a.u3_snapshot, self.state.u3)

    def test_anchor_initial_drift_zero(self):
        a = self.hre.form_anchor(self.state)
        self.assertEqual(a.drift_score, 0.0)
        self.assertTrue(a.is_stable())


class TestAnchorRetrieval(unittest.TestCase):
    """Anchor retrieval."""

    def setUp(self):
        self.hre = HREEngine()
        self.state = _make_state()

    def test_get_by_id(self):
        a = self.hre.form_anchor(self.state)
        retrieved = self.hre.get_anchor(a.anchor_id)
        self.assertEqual(retrieved.anchor_id, a.anchor_id)

    def test_get_nonexistent(self):
        self.assertIsNone(self.hre.get_anchor("nonexistent"))

    def test_get_stable_anchors(self):
        a1 = self.hre.form_anchor(self.state)
        a2 = self.hre.form_anchor(self.state)
        # a1 still stable (drift=0)
        stable = self.hre.get_stable_anchors()
        self.assertEqual(len(stable), 2)

    def test_unstable_anchor_excluded(self):
        a = self.hre.form_anchor(self.state)
        a.drift_score = 1.0  # Force unstable
        stable = self.hre.get_stable_anchors()
        self.assertEqual(len(stable), 0)


class TestSessionContinuity(unittest.TestCase):
    """Session creation and anchor chaining."""

    def setUp(self):
        self.hre = HREEngine()
        self.state = _make_state()

    def test_create_session(self):
        s = self.hre.create_session("sess1")
        self.assertEqual(s.session_id, "sess1")
        self.assertEqual(s.length, 0)

    def test_anchor_added_to_session(self):
        self.hre.form_anchor(self.state, session_id="sess1")
        self.hre.form_anchor(self.state, session_id="sess1")
        s = self.hre.get_session("sess1")
        self.assertEqual(s.length, 2)

    def test_session_auto_created(self):
        self.hre.form_anchor(self.state, session_id="auto")
        s = self.hre.get_session("auto")
        self.assertIsNotNone(s)

    def test_latest_anchor(self):
        a1 = self.hre.form_anchor(self.state, session_id="sess1")
        a2 = self.hre.form_anchor(self.state, session_id="sess1")
        s = self.hre.get_session("sess1")
        self.assertEqual(s.latest_anchor, a2.anchor_id)


class TestReentry(unittest.TestCase):
    """Re-entry from anchors."""

    def setUp(self):
        self.hre = HREEngine()
        self.state = _make_state()

    def test_reentry_success(self):
        a = self.hre.form_anchor(self.state, session_id="sess1")
        result = self.hre.reenter_from_anchor(a.anchor_id)
        self.assertEqual(result["status"], "success")
        self.assertIn("rho", result)
        self.assertIn("coherence", result)
        self.assertIn("u3_snapshot", result)

    def test_reentry_not_found(self):
        result = self.hre.reenter_from_anchor("nonexistent")
        self.assertEqual(result["status"], "error")

    def test_reentry_degraded_on_drift(self):
        a = self.hre.form_anchor(self.state)
        a.drift_score = 1.0  # Force high drift
        result = self.hre.reenter_from_anchor(a.anchor_id)
        self.assertEqual(result["status"], "degraded")

    def test_best_anchor_for_reentry(self):
        self.hre.form_anchor(self.state, session_id="sess1")
        a2 = self.hre.form_anchor(self.state, session_id="sess1")
        best = self.hre.best_anchor_for_reentry("sess1")
        self.assertEqual(best.anchor_id, a2.anchor_id)

    def test_best_anchor_skips_unstable(self):
        a1 = self.hre.form_anchor(self.state, session_id="sess1")
        a2 = self.hre.form_anchor(self.state, session_id="sess1")
        a2.drift_score = 1.0  # Make latest unstable
        best = self.hre.best_anchor_for_reentry("sess1")
        self.assertEqual(best.anchor_id, a1.anchor_id)

    def test_reentry_is_structural_not_literal(self):
        """Re-entry returns features, not decoded data — no literal replay."""
        a = self.hre.form_anchor(self.state)
        result = self.hre.reenter_from_anchor(a.anchor_id)
        self.assertNotIn("data", result)  # No decoded data
        self.assertIn("u3_snapshot", result)  # Structural features only


class TestDriftCorrection(unittest.TestCase):
    """Drift tracking and correction."""

    def setUp(self):
        self.hre = HREEngine()
        self.state = _make_state()

    def test_drift_from_same_state_is_zero(self):
        a = self.hre.form_anchor(self.state)
        drift = self.hre.update_drift(a.anchor_id, self.state)
        self.assertAlmostEqual(drift, 0.0, places=10)

    def test_drift_increases_with_state_change(self):
        a = self.hre.form_anchor(self.state)
        evolved = PhaseKernel.step(self.state, DynamicsParams(), dt=0.5)
        drift = self.hre.update_drift(a.anchor_id, evolved)
        self.assertGreater(drift, 0.0)

    def test_drift_exceeds_threshold_makes_unstable(self):
        hre = HREEngine(max_drift=0.01)
        a = hre.form_anchor(self.state)
        evolved = PhaseKernel.step(self.state, DynamicsParams(), dt=1.0)
        hre.update_drift(a.anchor_id, evolved)
        self.assertFalse(a.is_stable(0.01))

    def test_drift_update_nonexistent_raises(self):
        with self.assertRaises(ValueError):
            self.hre.update_drift("nonexistent", self.state)


class TestRecallBenchmarks(unittest.TestCase):
    """Session recall statistics and storage reduction."""

    def setUp(self):
        self.hre = HREEngine()
        self.state = _make_state()

    def test_session_recall_stats(self):
        for i in range(5):
            self.hre.form_anchor(self.state, session_id="sess1",
                                 semantic_summary=f"step {i}")
        stats = self.hre.session_recall_stats("sess1")
        self.assertEqual(stats["total_anchors"], 5)
        self.assertEqual(stats["stable_anchors"], 5)
        self.assertGreater(stats["avg_confidence"], 0.0)
        self.assertTrue(stats["reentry_ready"])

    def test_storage_reduction_measurable(self):
        for i in range(10):
            self.hre.form_anchor(self.state, session_id="sess1")
        stats = self.hre.session_recall_stats("sess1")
        self.assertIn("storage_reduction", stats)
        self.assertGreater(stats["storage_reduction"], 0.0)

    def test_empty_session_stats(self):
        self.hre.create_session("empty")
        stats = self.hre.session_recall_stats("empty")
        self.assertEqual(stats["total_anchors"], 0)

    def test_summary(self):
        self.hre.form_anchor(self.state, session_id="sess1")
        s = self.hre.summary()
        self.assertEqual(s["total_anchors"], 1)
        self.assertEqual(s["total_sessions"], 1)


class TestObservability(unittest.TestCase):
    """Trace and event logging."""

    def test_trace_populated(self):
        hre = HREEngine()
        state = _make_state()
        hre.form_anchor(state, session_id="sess1")
        trace = hre.get_trace()
        self.assertGreater(len(trace), 0)
        events = [e["event"] for e in trace]
        self.assertIn("anchor_formed", events)


if __name__ == "__main__":
    unittest.main()
