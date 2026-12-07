# Copyright (c) 2026 Carlonoscopen, LLC. All rights reserved.
"""
TMTE — Triadic Memory Transform Engine

Implements the TMTE decision model from RSP §10.

Action set:
  a₀: stay phase-native (no materialization)
  a₁: partial materialize (metadata/summary only)
  a₂: full decode (complete materialization)

Objective:
  J(a|q) = w_Q·Q(a,q) − w_L·L(a,q) − w_M·M(a,q) − w_R·R(a,q)

Requirements:
  - Every decision logged with input features, action, scores
  - No silent fallback to full decode
  - All decisions explainable
  - Deterministic fallback behavior
"""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

import numpy as np

from ..kernel.state_engine import PhaseStateV1, PhaseKernel
from ..metrics.coherence import triadic_coherence, phase_resonance, reconstruction_error

logger = logging.getLogger(__name__)


# -------------------------------------------------------------------
# Actions
# -------------------------------------------------------------------

class Action(Enum):
    """TMTE action set."""
    KEEP_PHASE = "a0_keep_phase_native"
    PARTIAL_MATERIALIZE = "a1_partial_materialize"
    FULL_DECODE = "a2_full_decode"


# -------------------------------------------------------------------
# Query Context — what the caller needs
# -------------------------------------------------------------------

@dataclass
class MaterializationQuery:
    """
    A request for TMTE to decide how to handle a phase state.

    Fields describe what the caller needs:
      - requires_exact: must have byte-exact output
      - requires_full_data: needs the complete decoded array
      - urgency: 0.0 (low) to 1.0 (high) — affects latency weighting
      - quality_threshold: minimum acceptable quality
    """
    state_id: str
    requires_exact: bool = False
    requires_full_data: bool = False
    urgency: float = 0.5
    quality_threshold: float = 0.5


# -------------------------------------------------------------------
# Cost Model Weights
# -------------------------------------------------------------------

@dataclass
class TMTEWeights:
    """
    Weights for the TMTE objective function.

    J(a|q) = w_Q·Q − w_L·L − w_M·M − w_R·R
    """
    w_quality: float = 1.0      # Weight for task utility/quality
    w_latency: float = 0.3      # Weight for latency cost
    w_materialization: float = 0.4  # Weight for materialization/memory cost
    w_risk: float = 0.3         # Weight for reconstruction risk


DEFAULT_WEIGHTS = TMTEWeights()


# -------------------------------------------------------------------
# Decision Record — full explainability
# -------------------------------------------------------------------

@dataclass(frozen=True)
class TMTEDecision:
    """
    Complete record of a TMTE decision. Every field is logged.
    """
    timestamp: float
    state_id: str
    chosen_action: str
    # Input features
    coherence: float
    resonance: float
    rho: float
    requires_exact: bool
    requires_full_data: bool
    urgency: float
    # Score components per action
    scores: dict[str, dict[str, float]]  # action → {Q, L, M, R, J}
    # Explanation
    reason: str
    fallback_used: bool = False


# -------------------------------------------------------------------
# Cost Model — deterministic scoring
# -------------------------------------------------------------------

class CostModel:
    """
    Deterministic cost model for TMTE actions.

    Computes Q (quality), L (latency), M (materialization cost),
    R (reconstruction risk) for each action given the query and state.
    """

    # Relative latency costs (normalized 0–1)
    LATENCY = {
        Action.KEEP_PHASE: 0.05,
        Action.PARTIAL_MATERIALIZE: 0.3,
        Action.FULL_DECODE: 1.0,
    }

    # Relative materialization costs (normalized 0–1)
    MAT_COST = {
        Action.KEEP_PHASE: 0.0,
        Action.PARTIAL_MATERIALIZE: 0.3,
        Action.FULL_DECODE: 1.0,
    }

    @staticmethod
    def quality(action: Action, query: MaterializationQuery, coherence: float, resonance: float) -> float:
        """Expected quality of the action for this query."""
        if action == Action.FULL_DECODE:
            return 1.0  # Full decode always gives maximum quality
        elif action == Action.PARTIAL_MATERIALIZE:
            # Partial is useful if coherence is high (state is well-structured)
            return 0.5 + 0.3 * max(0, coherence) + 0.1 * max(0, resonance)
        else:
            # Keep phase-native — quality depends on coherence
            if query.requires_full_data:
                return 0.1  # Poor quality if caller needs full data
            return 0.3 + 0.4 * max(0, coherence) + 0.2 * max(0, resonance)

    @staticmethod
    def latency(action: Action, urgency: float) -> float:
        """Latency cost, scaled by urgency."""
        return CostModel.LATENCY[action] * urgency

    @staticmethod
    def materialization_cost(action: Action) -> float:
        """Memory movement / materialization cost."""
        return CostModel.MAT_COST[action]

    @staticmethod
    def risk(action: Action, coherence: float) -> float:
        """Reconstruction risk — higher for phase-native if coherence is low."""
        if action == Action.FULL_DECODE:
            return 0.0  # No reconstruction risk
        elif action == Action.PARTIAL_MATERIALIZE:
            return max(0, 0.3 - 0.3 * coherence)
        else:
            return max(0, 0.5 - 0.5 * coherence)


# -------------------------------------------------------------------
# Decision Engine
# -------------------------------------------------------------------

class TMTEEngine:
    """
    TMTE Decision Engine.

    Evaluates all three actions, computes the objective J for each,
    selects the best, and logs the full decision record.

    Deterministic: same inputs → same decision.
    """

    def __init__(self, weights: TMTEWeights | None = None):
        self._weights = weights or DEFAULT_WEIGHTS
        self._decisions: list[TMTEDecision] = []
        self._cost = CostModel()

    def decide(
        self,
        state: PhaseStateV1,
        query: MaterializationQuery,
    ) -> TMTEDecision:
        """
        Make a materialization decision.

        Returns a fully explainable TMTEDecision with all score
        components for all actions.
        """
        # Compute state features
        C = triadic_coherence(state).value
        P = phase_resonance(state).value

        # Hard constraints — override scoring
        if query.requires_exact:
            return self._forced_decision(
                state, query, C, P, Action.FULL_DECODE,
                reason="requires_exact — forced full decode",
            )

        # Score all actions
        scores: dict[str, dict[str, float]] = {}
        best_action = Action.KEEP_PHASE
        best_J = float("-inf")

        for action in Action:
            Q = self._cost.quality(action, query, C, P)
            L = self._cost.latency(action, query.urgency)
            M = self._cost.materialization_cost(action)
            R = self._cost.risk(action, C)

            w = self._weights
            J = w.w_quality * Q - w.w_latency * L - w.w_materialization * M - w.w_risk * R

            scores[action.value] = {"Q": round(Q, 4), "L": round(L, 4),
                                    "M": round(M, 4), "R": round(R, 4),
                                    "J": round(J, 4)}

            if J > best_J:
                best_J = J
                best_action = action

        # Fallback: if best action doesn't meet quality threshold, escalate
        fallback_used = False
        if scores[best_action.value]["Q"] < query.quality_threshold:
            if best_action != Action.FULL_DECODE:
                best_action = Action.FULL_DECODE
                fallback_used = True

        reason = self._explain(best_action, scores, query, C, P, fallback_used)

        decision = TMTEDecision(
            timestamp=time.monotonic(),
            state_id=query.state_id,
            chosen_action=best_action.value,
            coherence=C,
            resonance=P,
            rho=state.rho,
            requires_exact=query.requires_exact,
            requires_full_data=query.requires_full_data,
            urgency=query.urgency,
            scores=scores,
            reason=reason,
            fallback_used=fallback_used,
        )

        self._decisions.append(decision)
        logger.info("TMTE DECISION: %s → %s (J=%.4f) reason=%s",
                     query.state_id, best_action.value,
                     scores[best_action.value]["J"], reason)

        return decision

    def get_decisions(self) -> list[TMTEDecision]:
        """Return the full decision trace."""
        return list(self._decisions)

    def clear_decisions(self) -> None:
        self._decisions.clear()

    def _forced_decision(
        self, state: PhaseStateV1, query: MaterializationQuery,
        C: float, P: float, action: Action, reason: str,
    ) -> TMTEDecision:
        """Create a decision forced by hard constraint."""
        scores = {a.value: {"Q": 0, "L": 0, "M": 0, "R": 0, "J": 0} for a in Action}
        decision = TMTEDecision(
            timestamp=time.monotonic(),
            state_id=query.state_id,
            chosen_action=action.value,
            coherence=C, resonance=P, rho=state.rho,
            requires_exact=query.requires_exact,
            requires_full_data=query.requires_full_data,
            urgency=query.urgency,
            scores=scores,
            reason=reason,
            fallback_used=False,
        )
        self._decisions.append(decision)
        return decision

    @staticmethod
    def _explain(
        action: Action, scores: dict, query: MaterializationQuery,
        C: float, P: float, fallback: bool,
    ) -> str:
        """Produce a human-readable explanation of the decision."""
        parts = []
        if fallback:
            parts.append("quality_below_threshold_escalated_to_full_decode")
        if action == Action.KEEP_PHASE:
            parts.append(f"coherence={C:.3f}_sufficient_no_materialization_needed")
        elif action == Action.PARTIAL_MATERIALIZE:
            parts.append(f"partial_sufficient_C={C:.3f}_P={P:.3f}")
        elif action == Action.FULL_DECODE:
            if query.requires_exact:
                parts.append("exact_mode_required")
            elif query.requires_full_data:
                parts.append("full_data_required")
            else:
                parts.append(f"full_decode_optimal_J={scores[action.value]['J']:.4f}")
        return "; ".join(parts) if parts else "default"
