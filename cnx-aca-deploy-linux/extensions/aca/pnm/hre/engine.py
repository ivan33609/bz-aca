# Copyright (c) 2026 Carlonoscopen, LLC. All rights reserved.
"""
HRE — Hierarchical Resonance Engine

Long-horizon structural memory layer. Implements:
  - Anchor formation and retrieval
  - Session continuity
  - Compressed re-entry points
  - Drift correction
  - Structural recall support

HRE object (from RSP §12):
  HREAnchorV1: anchor_id, phase_state_ref, semantic_summary,
               confidence, drift_score, reentry_cost, provenance, timestamp

HRE must not be used as a dumping ground for undefined memory
semantics. Its objects must be typed and measurable.
"""

from __future__ import annotations

import hashlib
import time
import logging
from dataclasses import dataclass, field
from typing import Any

import numpy as np

from ..kernel.state_engine import PhaseStateV1, PhaseKernel
from ..metrics.coherence import triadic_coherence, phase_resonance
from ..kernel.refusal import RefusalError

logger = logging.getLogger(__name__)


# -------------------------------------------------------------------
# HRE Anchor — canonical long-memory object (RSP §12)
# -------------------------------------------------------------------

@dataclass
class HREAnchorV1:
    """
    Canonical HRE anchor object.

    An anchor is a compressed structural summary of a phase state
    at a point in time. It enables session re-entry without
    literal replay of the full state history.
    """
    anchor_id: str
    phase_state_ref: str            # state_id of the source phase state
    semantic_summary: str           # Brief semantic description
    confidence: float               # 0.0–1.0 confidence in this anchor
    drift_score: float              # Distance from formation state (0 = no drift)
    reentry_cost: float             # Estimated cost to re-enter from this anchor
    provenance: str
    timestamp: float
    # Stored phase features for re-entry
    rho: float = 0.0
    coherence: float = 0.0
    resonance: float = 0.0
    u3_snapshot: np.ndarray = field(default_factory=lambda: np.zeros(3))

    def is_stable(self, max_drift: float = 0.3) -> bool:
        """An anchor is stable if drift is below threshold."""
        return self.drift_score <= max_drift


# -------------------------------------------------------------------
# Session — a sequence of anchors forming continuity
# -------------------------------------------------------------------

@dataclass
class Session:
    """A session is a chain of anchors representing continuity."""
    session_id: str
    anchors: list[str] = field(default_factory=list)  # anchor_ids in order
    created_at: float = field(default_factory=time.monotonic)
    last_activity: float = field(default_factory=time.monotonic)

    def add_anchor(self, anchor_id: str) -> None:
        self.anchors.append(anchor_id)
        self.last_activity = time.monotonic()

    @property
    def length(self) -> int:
        return len(self.anchors)

    @property
    def latest_anchor(self) -> str | None:
        return self.anchors[-1] if self.anchors else None


# -------------------------------------------------------------------
# HRE Engine
# -------------------------------------------------------------------

class HREEngine:
    """
    Hierarchical Resonance Engine.

    Manages anchor formation, retrieval, session continuity,
    re-entry, and drift correction.
    """

    def __init__(self, max_drift: float = 0.3):
        self._anchors: dict[str, HREAnchorV1] = {}
        self._sessions: dict[str, Session] = {}
        self._max_drift = max_drift
        self._anchor_counter = 0
        self._trace: list[dict[str, Any]] = []

    # --- Anchor formation ---

    def form_anchor(
        self,
        state: PhaseStateV1,
        *,
        semantic_summary: str = "",
        session_id: str | None = None,
        provenance: str = "",
    ) -> HREAnchorV1:
        """
        Form an anchor from the current phase state.

        Captures the structural features (coherence, resonance,
        u3 snapshot) for later re-entry.
        """
        self._anchor_counter += 1
        anchor_id = f"anchor-{self._anchor_counter}"

        C = triadic_coherence(state).value
        P = phase_resonance(state).value

        anchor = HREAnchorV1(
            anchor_id=anchor_id,
            phase_state_ref=state.metadata.state_id,
            semantic_summary=semantic_summary,
            confidence=max(0.0, min(1.0, (C + 1) / 2)),  # Normalize C to [0,1]
            drift_score=0.0,  # No drift at formation
            reentry_cost=1.0 - max(0.0, C),  # Higher coherence = lower re-entry cost
            provenance=provenance,
            timestamp=time.monotonic(),
            rho=state.rho,
            coherence=C,
            resonance=P,
            u3_snapshot=state.u3.copy(),
        )

        self._anchors[anchor_id] = anchor

        if session_id:
            self._ensure_session(session_id)
            self._sessions[session_id].add_anchor(anchor_id)

        self._log("anchor_formed", anchor_id=anchor_id, session_id=session_id or "",
                  coherence=C, resonance=P)
        return anchor

    # --- Anchor retrieval ---

    def get_anchor(self, anchor_id: str) -> HREAnchorV1 | None:
        return self._anchors.get(anchor_id)

    def get_stable_anchors(self) -> list[HREAnchorV1]:
        """Return all anchors that are still stable (drift within bounds)."""
        return [a for a in self._anchors.values() if a.is_stable(self._max_drift)]

    def best_anchor_for_reentry(self, session_id: str) -> HREAnchorV1 | None:
        """
        Find the best anchor for re-entry into a session.

        Prefers: most recent, highest confidence, lowest drift.
        """
        session = self._sessions.get(session_id)
        if not session or not session.anchors:
            return None

        # Walk backwards from most recent
        for aid in reversed(session.anchors):
            anchor = self._anchors.get(aid)
            if anchor and anchor.is_stable(self._max_drift):
                return anchor
        return None

    # --- Session continuity ---

    def create_session(self, session_id: str) -> Session:
        session = Session(session_id=session_id)
        self._sessions[session_id] = session
        self._log("session_created", session_id=session_id)
        return session

    def get_session(self, session_id: str) -> Session | None:
        return self._sessions.get(session_id)

    # --- Re-entry ---

    def reenter_from_anchor(
        self,
        anchor_id: str,
    ) -> dict[str, Any]:
        """
        Re-enter a session from a stored anchor.

        Returns the anchor's structural features for state
        reconstruction. Does NOT return a full decoded state —
        re-entry is structural, not literal replay.
        """
        anchor = self._anchors.get(anchor_id)
        if anchor is None:
            return {"status": "error", "reason": "anchor_not_found"}

        if not anchor.is_stable(self._max_drift):
            return {
                "status": "degraded",
                "reason": "anchor_drift_exceeded",
                "drift_score": anchor.drift_score,
                "anchor_id": anchor_id,
            }

        self._log("reentry", anchor_id=anchor_id, drift=anchor.drift_score)

        return {
            "status": "success",
            "anchor_id": anchor_id,
            "phase_state_ref": anchor.phase_state_ref,
            "rho": anchor.rho,
            "coherence": anchor.coherence,
            "resonance": anchor.resonance,
            "u3_snapshot": anchor.u3_snapshot.tolist(),
            "confidence": anchor.confidence,
            "reentry_cost": anchor.reentry_cost,
        }

    # --- Drift correction ---

    def update_drift(
        self,
        anchor_id: str,
        current_state: PhaseStateV1,
    ) -> float:
        """
        Update the drift score of an anchor against a current state.

        Drift is the L2 distance between the anchor's u3 snapshot
        and the current state's u3.
        """
        anchor = self._anchors.get(anchor_id)
        if anchor is None:
            raise ValueError(f"Anchor {anchor_id} not found")

        drift = float(np.linalg.norm(anchor.u3_snapshot - current_state.u3))
        anchor.drift_score = drift

        self._log("drift_updated", anchor_id=anchor_id, drift=drift,
                  stable=anchor.is_stable(self._max_drift))
        return drift

    # --- Recall benchmark support ---

    def session_recall_stats(self, session_id: str) -> dict[str, Any]:
        """
        Compute recall statistics for a session.

        Measures anchor stability, coverage, and re-entry readiness.
        """
        session = self._sessions.get(session_id)
        if not session:
            return {"status": "error", "reason": "session_not_found"}

        anchors = [self._anchors[a] for a in session.anchors if a in self._anchors]
        if not anchors:
            return {"total_anchors": 0, "stable_anchors": 0, "avg_confidence": 0.0}

        stable = [a for a in anchors if a.is_stable(self._max_drift)]
        avg_conf = sum(a.confidence for a in anchors) / len(anchors)
        avg_drift = sum(a.drift_score for a in anchors) / len(anchors)

        return {
            "total_anchors": len(anchors),
            "stable_anchors": len(stable),
            "unstable_anchors": len(anchors) - len(stable),
            "avg_confidence": round(avg_conf, 4),
            "avg_drift": round(avg_drift, 4),
            "reentry_ready": len(stable) > 0,
            "storage_reduction": round(1.0 - (len(anchors) * 0.01), 4),  # Simplified metric
        }

    # --- Observability ---

    def get_trace(self) -> list[dict[str, Any]]:
        return list(self._trace)

    def summary(self) -> dict[str, Any]:
        return {
            "total_anchors": len(self._anchors),
            "stable_anchors": len(self.get_stable_anchors()),
            "total_sessions": len(self._sessions),
        }

    def _ensure_session(self, session_id: str) -> None:
        if session_id not in self._sessions:
            self.create_session(session_id)

    def _log(self, event: str, **kwargs) -> None:
        entry = {"timestamp": time.monotonic(), "event": event, **kwargs}
        self._trace.append(entry)
        logger.info("HRE: %s %s", event, kwargs)
