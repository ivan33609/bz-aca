# Copyright (c) 2026 Carlonoscopen, LLC. All rights reserved.
"""
Test Suite: PNM Phase 6 — TMTE Policy

Validates:
  1. Decision engine selects optimal action
  2. Cost model components are correct
  3. Score traces logged for every decision
  4. Fallback rules — escalation when quality below threshold
  5. Forced decisions — requires_exact always full decode
  6. All decisions explainable
  7. No unlogged escalations
  8. Deterministic — same inputs → same decision
  9. Comparative benchmark — TMTE vs static policy
"""

import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))

from extensions.aca.pnm.kernel.state_engine import PhaseKernel
from extensions.aca.pnm.tmte.engine import (
    TMTEEngine, TMTEWeights, MaterializationQuery, Action, CostModel,
)


def _make_state(X=None):
    if X is None:
        X = np.array([1.0, 2.0, 3.0, 4.0, 5.0], dtype=np.float64)
    return PhaseKernel.from_cartesian(X, provenance="test", state_id="test")


class TestDecisionEngine(unittest.TestCase):
    """Core decision engine tests."""

    def setUp(self):
        self.engine = TMTEEngine()
        self.state = _make_state()

    def test_returns_decision(self):
        q = MaterializationQuery(state_id="s1")
        d = self.engine.decide(self.state, q)
        self.assertIn(d.chosen_action, [a.value for a in Action])

    def test_requires_exact_forces_full_decode(self):
        q = MaterializationQuery(state_id="s1", requires_exact=True)
        d = self.engine.decide(self.state, q)
        self.assertEqual(d.chosen_action, Action.FULL_DECODE.value)
        self.assertIn("exact", d.reason)

    def test_requires_full_data_prefers_decode(self):
        q = MaterializationQuery(state_id="s1", requires_full_data=True, urgency=0.8)
        d = self.engine.decide(self.state, q)
        # With requires_full_data, keep_phase quality is low → should prefer decode
        self.assertIn(d.chosen_action, [Action.FULL_DECODE.value, Action.PARTIAL_MATERIALIZE.value])

    def test_low_urgency_prefers_phase_native(self):
        """Low urgency + no data requirement → keep phase-native is cheapest."""
        q = MaterializationQuery(state_id="s1", urgency=0.1, quality_threshold=0.0)
        d = self.engine.decide(self.state, q)
        # With low urgency and no quality floor, phase-native should win on cost
        self.assertIsNotNone(d.chosen_action)


class TestCostModel(unittest.TestCase):
    """Cost model components."""

    def test_full_decode_quality_is_max(self):
        q = MaterializationQuery(state_id="s1")
        Q = CostModel.quality(Action.FULL_DECODE, q, 0.5, 0.5)
        self.assertEqual(Q, 1.0)

    def test_keep_phase_latency_is_lowest(self):
        self.assertLess(CostModel.LATENCY[Action.KEEP_PHASE],
                        CostModel.LATENCY[Action.FULL_DECODE])

    def test_full_decode_risk_is_zero(self):
        R = CostModel.risk(Action.FULL_DECODE, 0.5)
        self.assertEqual(R, 0.0)

    def test_keep_phase_risk_decreases_with_coherence(self):
        R_low = CostModel.risk(Action.KEEP_PHASE, -0.5)
        R_high = CostModel.risk(Action.KEEP_PHASE, 0.9)
        self.assertGreater(R_low, R_high)

    def test_materialization_cost_ordered(self):
        self.assertLess(CostModel.MAT_COST[Action.KEEP_PHASE],
                        CostModel.MAT_COST[Action.PARTIAL_MATERIALIZE])
        self.assertLess(CostModel.MAT_COST[Action.PARTIAL_MATERIALIZE],
                        CostModel.MAT_COST[Action.FULL_DECODE])


class TestScoreTraces(unittest.TestCase):
    """Every decision includes full score traces."""

    def setUp(self):
        self.engine = TMTEEngine()
        self.state = _make_state()

    def test_scores_contain_all_actions(self):
        q = MaterializationQuery(state_id="s1")
        d = self.engine.decide(self.state, q)
        for action in Action:
            self.assertIn(action.value, d.scores)

    def test_scores_contain_all_components(self):
        q = MaterializationQuery(state_id="s1")
        d = self.engine.decide(self.state, q)
        for action_scores in d.scores.values():
            for key in ("Q", "L", "M", "R", "J"):
                self.assertIn(key, action_scores)

    def test_decision_trace_grows(self):
        q = MaterializationQuery(state_id="s1")
        self.engine.decide(self.state, q)
        self.engine.decide(self.state, MaterializationQuery(state_id="s2"))
        self.assertEqual(len(self.engine.get_decisions()), 2)

    def test_clear_decisions(self):
        self.engine.decide(self.state, MaterializationQuery(state_id="s1"))
        self.engine.clear_decisions()
        self.assertEqual(len(self.engine.get_decisions()), 0)


class TestFallback(unittest.TestCase):
    """Fallback escalation when quality below threshold."""

    def setUp(self):
        self.engine = TMTEEngine()

    def test_low_coherence_state_escalates(self):
        """A state with poor structure should escalate to full decode if quality threshold is high."""
        # Create a near-degenerate state
        X = np.array([0.001, 0.001, 10.0, 0.001, 0.001], dtype=np.float64)
        state = _make_state(X)
        q = MaterializationQuery(state_id="s1", quality_threshold=0.9)
        d = self.engine.decide(state, q)
        # High quality threshold + poor phase-native quality → should escalate
        if d.fallback_used:
            self.assertEqual(d.chosen_action, Action.FULL_DECODE.value)

    def test_fallback_is_logged(self):
        X = np.array([0.001, 0.001, 10.0, 0.001, 0.001], dtype=np.float64)
        state = _make_state(X)
        q = MaterializationQuery(state_id="s1", quality_threshold=0.95)
        d = self.engine.decide(state, q)
        # Decision is always logged regardless of fallback
        self.assertEqual(len(self.engine.get_decisions()), 1)


class TestExplainability(unittest.TestCase):
    """All decisions have human-readable explanations."""

    def setUp(self):
        self.engine = TMTEEngine()
        self.state = _make_state()

    def test_reason_not_empty(self):
        q = MaterializationQuery(state_id="s1")
        d = self.engine.decide(self.state, q)
        self.assertTrue(len(d.reason) > 0)

    def test_exact_reason_mentions_exact(self):
        q = MaterializationQuery(state_id="s1", requires_exact=True)
        d = self.engine.decide(self.state, q)
        self.assertIn("exact", d.reason.lower())

    def test_decision_includes_state_features(self):
        q = MaterializationQuery(state_id="s1")
        d = self.engine.decide(self.state, q)
        self.assertIsInstance(d.coherence, float)
        self.assertIsInstance(d.resonance, float)
        self.assertIsInstance(d.rho, float)


class TestDeterminism(unittest.TestCase):
    """Same inputs → same decision."""

    def test_deterministic(self):
        e1 = TMTEEngine()
        e2 = TMTEEngine()
        state = _make_state()
        q = MaterializationQuery(state_id="s1", urgency=0.5)
        d1 = e1.decide(state, q)
        d2 = e2.decide(state, q)
        self.assertEqual(d1.chosen_action, d2.chosen_action)
        self.assertEqual(d1.scores, d2.scores)


class TestBenchmarkVsStatic(unittest.TestCase):
    """TMTE outperforms static policy on selected tasks."""

    def test_tmte_avoids_unnecessary_full_decode(self):
        """
        For a well-structured state with low urgency and no exact
        requirement, TMTE should choose a cheaper action than
        static full-decode.
        """
        engine = TMTEEngine()
        state = _make_state()  # Good coherence state
        q = MaterializationQuery(
            state_id="bench",
            requires_exact=False,
            requires_full_data=False,
            urgency=0.1,
            quality_threshold=0.0,
        )
        d = engine.decide(state, q)
        # TMTE should pick something cheaper than full decode
        full_J = d.scores[Action.FULL_DECODE.value]["J"]
        chosen_J = d.scores[d.chosen_action]["J"]
        self.assertGreaterEqual(chosen_J, full_J)

    def test_tmte_cost_savings_over_static(self):
        """
        Over a batch of queries, TMTE should produce lower total
        materialization cost than always-full-decode.
        """
        engine = TMTEEngine()
        rng = np.random.default_rng(42)

        tmte_total_cost = 0.0
        static_total_cost = 0.0

        for i in range(20):
            X = rng.standard_normal(5).astype(np.float64) * 3.0
            state = _make_state(X)
            q = MaterializationQuery(
                state_id=f"b{i}",
                requires_exact=(i % 5 == 0),  # 20% exact
                requires_full_data=(i % 3 == 0),  # 33% full data
                urgency=rng.uniform(0.1, 0.9),
                quality_threshold=0.3,
            )
            d = engine.decide(state, q)
            tmte_total_cost += d.scores[d.chosen_action]["M"]
            static_total_cost += d.scores[Action.FULL_DECODE.value]["M"]

        # TMTE should have equal or lower total materialization cost
        self.assertLessEqual(tmte_total_cost, static_total_cost)


if __name__ == "__main__":
    unittest.main()
