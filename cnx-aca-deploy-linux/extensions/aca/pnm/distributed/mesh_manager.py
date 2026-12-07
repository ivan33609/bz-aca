# Copyright (c) 2026 Carlonoscopen, LLC. All rights reserved.
"""
PNM Distributed — Mesh Memory Manager

Integrates the distributed registry with the PNM runtime engine
to provide multi-node phase-state management.

Capabilities:
  - Place state on local or remote nodes
  - Fetch state from remote nodes
  - Handle node loss gracefully
  - Locality-aware placement
  - Consistency: single-writer, location-tracked
  - Full traceability of state locations

This is a simulated multi-node mesh for Phase 5 validation.
"""

from __future__ import annotations

import time
import logging
from dataclasses import dataclass, field
from typing import Any

import numpy as np

from ..codec.codec_v1 import encode, decode_exact, decode_approximate, EncodedPayload
from ..metrics.coherence import triadic_coherence, phase_resonance
from .registry import DistributedRegistry, NodeInfo, NodeStatus, StateLocation

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class MeshEvent:
    """Observable event in the mesh layer."""
    timestamp: float
    event_type: str     # "remote_place" | "remote_fetch" | "node_loss_recovery" | "commit" | "rollback"
    state_id: str
    node_id: str
    detail: str = ""


@dataclass
class MeshMetrics:
    """Aggregated mesh observability."""
    total_remote_places: int = 0
    total_remote_fetches: int = 0
    total_node_losses: int = 0
    total_recoveries: int = 0
    total_commits: int = 0
    total_rollbacks: int = 0
    fetch_failures: int = 0

    def to_dict(self) -> dict[str, int]:
        return {
            "total_remote_places": self.total_remote_places,
            "total_remote_fetches": self.total_remote_fetches,
            "total_node_losses": self.total_node_losses,
            "total_recoveries": self.total_recoveries,
            "total_commits": self.total_commits,
            "total_rollbacks": self.total_rollbacks,
            "fetch_failures": self.fetch_failures,
        }


class MeshMemoryManager:
    """
    Multi-node mesh memory manager for phase-native state.

    Wraps the distributed registry and provides the ACA mesh
    API surface from RSP §11:
      place, prefetch, evict, materialize, fetch_remote, commit, rollback
    """

    def __init__(self):
        self._registry = DistributedRegistry()
        self._stores: dict[str, dict[str, EncodedPayload]] = {}  # node_id → {state_id → payload}
        self._metrics = MeshMetrics()
        self._trace: list[MeshEvent] = []
        self._pending_txns: dict[str, dict[str, Any]] = {}  # txn_id → txn_info
        self._txn_counter = 0

    # --- Node management ---

    def register_node(self, node_id: str, **kwargs) -> NodeInfo:
        """Register a mesh node and create its local store."""
        node = self._registry.register_node(node_id, **kwargs)
        self._stores[node_id] = {}
        return node

    # --- ACA API surface (RSP §11) ---

    def place(
        self,
        state_id: str,
        data: np.ndarray,
        *,
        tier: str = "ram",
        locality_hint: str = "local",
        mode: str = "exact",
        provenance: str = "",
    ) -> dict[str, Any]:
        """
        Place data on the best available node.

        Uses locality-aware node selection from the registry.
        """
        node = self._registry.best_node_for_placement(locality_hint)
        if node is None:
            return {"status": "error", "reason": "no_healthy_nodes"}

        payload = encode(data, mode=mode, provenance=provenance, state_id=state_id)
        self._stores[node.node_id][state_id] = payload
        self._registry.place_state(state_id, node.node_id, tier, locality_hint)

        self._metrics.total_remote_places += 1
        self._record("remote_place", state_id, node.node_id, f"tier={tier} zone={locality_hint}")

        return {
            "status": "success",
            "state_id": state_id,
            "node_id": node.node_id,
            "tier": tier,
            "locality_zone": node.locality_zone,
        }

    def fetch_remote(
        self,
        state_id: str,
        source_node: str | None = None,
    ) -> dict[str, Any]:
        """
        Fetch a state from a remote node.

        If source_node is None, looks up the location in the registry.
        Returns the encoded payload for local materialization.
        """
        loc = self._registry.locate_state(state_id)
        if loc is None:
            self._metrics.fetch_failures += 1
            return {"status": "error", "reason": "state_not_found"}

        target_node = source_node or loc.node_id
        node = self._registry.get_node(target_node)

        if node is None or not node.is_healthy:
            self._metrics.fetch_failures += 1
            return {
                "status": "error",
                "reason": "node_unreachable",
                "node_id": target_node,
            }

        store = self._stores.get(target_node, {})
        if state_id not in store:
            self._metrics.fetch_failures += 1
            return {"status": "error", "reason": "state_not_on_node", "node_id": target_node}

        payload = store[state_id]
        self._metrics.total_remote_fetches += 1
        self._record("remote_fetch", state_id, target_node)

        return {
            "status": "success",
            "state_id": state_id,
            "node_id": target_node,
            "payload": payload,
        }

    def materialize(
        self,
        state_id: str,
        *,
        mode: str = "exact",
    ) -> dict[str, Any]:
        """
        Materialize a state from wherever it lives in the mesh.

        Fetches from the owning node and decodes.
        """
        fetch_result = self.fetch_remote(state_id)
        if fetch_result["status"] != "success":
            return fetch_result

        payload = fetch_result["payload"]
        if mode == "exact":
            data = decode_exact(payload)
        else:
            data = decode_approximate(payload)

        return {
            "status": "success",
            "state_id": state_id,
            "data": data,
            "mode": mode,
            "node_id": fetch_result["node_id"],
        }

    def evict(self, state_id: str, *, reason: str = "explicit") -> dict[str, Any]:
        """Evict a state from the mesh entirely."""
        loc = self._registry.locate_state(state_id)
        if loc is None:
            return {"status": "error", "reason": "state_not_found"}

        # Remove from node store
        store = self._stores.get(loc.node_id, {})
        store.pop(state_id, None)

        # Remove from registry
        self._registry.remove_state(state_id)
        self._record("evict", state_id, loc.node_id, reason)

        return {"status": "success", "state_id": state_id, "evicted_from": loc.node_id}

    def prefetch(self, state_id: str, target_tier: str = "vram") -> dict[str, Any]:
        """Prefetch hint — logs the intent. Actual promotion is tier-level."""
        loc = self._registry.locate_state(state_id)
        if loc is None:
            return {"status": "miss", "reason": "state_not_found"}
        self._record("prefetch", state_id, loc.node_id, f"target={target_tier}")
        return {"status": "hint_recorded", "state_id": state_id, "node_id": loc.node_id}

    def commit(self, state_id: str, target_tier: str = "ram") -> dict[str, Any]:
        """Commit a state placement (confirms it is durable at the target tier)."""
        loc = self._registry.locate_state(state_id)
        if loc is None:
            return {"status": "error", "reason": "state_not_found"}
        self._metrics.total_commits += 1
        self._record("commit", state_id, loc.node_id, f"tier={target_tier}")
        return {"status": "committed", "state_id": state_id, "node_id": loc.node_id}

    def rollback(self, txn_id: str) -> dict[str, Any]:
        """Rollback a pending transaction."""
        if txn_id not in self._pending_txns:
            return {"status": "error", "reason": "txn_not_found"}
        txn = self._pending_txns.pop(txn_id)
        self._metrics.total_rollbacks += 1
        self._record("rollback", txn.get("state_id", ""), txn.get("node_id", ""), f"txn={txn_id}")
        return {"status": "rolled_back", "txn_id": txn_id}

    # --- Node loss handling ---

    def simulate_node_loss(self, node_id: str) -> dict[str, Any]:
        """
        Simulate node loss. Marks node unreachable.

        States on the lost node become unfetchable until recovery.
        The registry preserves their location records for traceability.
        """
        self._registry.mark_node_unreachable(node_id)
        affected = self._registry.states_on_node(node_id)
        self._metrics.total_node_losses += 1
        self._record("node_loss", "", node_id, f"affected_states={len(affected)}")

        return {
            "status": "node_lost",
            "node_id": node_id,
            "affected_states": affected,
            "affected_count": len(affected),
        }

    def recover_node(self, node_id: str) -> dict[str, Any]:
        """
        Recover a node (simulated). Re-marks as healthy.

        States that were on this node become fetchable again.
        """
        node = self._registry.get_node(node_id)
        if node is None:
            return {"status": "error", "reason": "unknown_node"}
        node.status = NodeStatus.HEALTHY
        node.heartbeat()
        recovered = self._registry.states_on_node(node_id)
        self._metrics.total_recoveries += 1
        self._record("node_recovery", "", node_id, f"recovered_states={len(recovered)}")

        return {
            "status": "node_recovered",
            "node_id": node_id,
            "recovered_states": recovered,
        }

    # --- Observability ---

    def get_metrics(self) -> MeshMetrics:
        return self._metrics

    def get_trace(self) -> list[MeshEvent]:
        return list(self._trace)

    def registry_summary(self) -> dict[str, Any]:
        return self._registry.summary()

    def locate(self, state_id: str) -> StateLocation | None:
        return self._registry.locate_state(state_id)

    def _record(self, event_type: str, state_id: str, node_id: str, detail: str = "") -> None:
        self._trace.append(MeshEvent(
            timestamp=time.monotonic(),
            event_type=event_type,
            state_id=state_id,
            node_id=node_id,
            detail=detail,
        ))
