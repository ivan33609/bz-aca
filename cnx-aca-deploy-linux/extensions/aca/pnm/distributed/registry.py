# Copyright (c) 2026 Carlonoscopen, LLC. All rights reserved.
"""
PNM Distributed — State Registry

Tracks which node holds which phase-native state. Provides
location traceability and locality-aware placement decisions.

This is a simulated multi-node registry for Phase 5 validation.
Nodes are logical — no actual network transport.
"""

from __future__ import annotations

import time
import logging
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

logger = logging.getLogger(__name__)


class NodeStatus(Enum):
    """Node health status."""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNREACHABLE = "unreachable"


@dataclass
class NodeInfo:
    """Information about a single mesh node."""
    node_id: str
    status: NodeStatus = NodeStatus.HEALTHY
    capacity_slots: int = 64
    used_slots: int = 0
    locality_zone: str = "local"
    last_heartbeat: float = field(default_factory=time.monotonic)

    @property
    def available(self) -> int:
        return max(0, self.capacity_slots - self.used_slots)

    @property
    def is_healthy(self) -> bool:
        return self.status == NodeStatus.HEALTHY

    def heartbeat(self) -> None:
        self.last_heartbeat = time.monotonic()
        if self.status == NodeStatus.DEGRADED:
            self.status = NodeStatus.HEALTHY


@dataclass
class StateLocation:
    """Where a state lives in the mesh."""
    state_id: str
    node_id: str
    tier: str           # "vram" | "ram" | "ssd" | "mesh_remote"
    locality_zone: str
    placed_at: float = field(default_factory=time.monotonic)


class DistributedRegistry:
    """
    Registry of state locations across mesh nodes.

    Provides:
      - Node registration and health tracking
      - State location tracking (which node, which tier)
      - Locality-aware placement hints
      - Location traceability for any state_id
    """

    def __init__(self):
        self._nodes: dict[str, NodeInfo] = {}
        self._locations: dict[str, StateLocation] = {}
        self._history: list[dict[str, Any]] = []

    # --- Node management ---

    def register_node(self, node_id: str, **kwargs) -> NodeInfo:
        """Register a mesh node."""
        node = NodeInfo(node_id=node_id, **kwargs)
        self._nodes[node_id] = node
        self._log("node_registered", node_id=node_id)
        return node

    def get_node(self, node_id: str) -> NodeInfo | None:
        return self._nodes.get(node_id)

    def healthy_nodes(self) -> list[NodeInfo]:
        """Return all healthy nodes."""
        return [n for n in self._nodes.values() if n.is_healthy]

    def mark_node_unreachable(self, node_id: str) -> None:
        """Mark a node as unreachable (simulated node loss)."""
        if node_id in self._nodes:
            self._nodes[node_id].status = NodeStatus.UNREACHABLE
            self._log("node_unreachable", node_id=node_id)

    def mark_node_degraded(self, node_id: str) -> None:
        if node_id in self._nodes:
            self._nodes[node_id].status = NodeStatus.DEGRADED
            self._log("node_degraded", node_id=node_id)

    # --- State location tracking ---

    def place_state(
        self, state_id: str, node_id: str, tier: str,
        locality_zone: str = "local",
    ) -> StateLocation:
        """Record that a state has been placed on a node."""
        if node_id not in self._nodes:
            raise ValueError(f"Unknown node: {node_id}")
        node = self._nodes[node_id]
        if not node.is_healthy:
            raise RuntimeError(f"Node {node_id} is {node.status.value} — cannot place")
        if node.available <= 0:
            raise RuntimeError(f"Node {node_id} is full ({node.used_slots}/{node.capacity_slots})")

        loc = StateLocation(
            state_id=state_id, node_id=node_id,
            tier=tier, locality_zone=locality_zone,
        )
        self._locations[state_id] = loc
        node.used_slots += 1
        self._log("state_placed", state_id=state_id, node_id=node_id, tier=tier)
        return loc

    def locate_state(self, state_id: str) -> StateLocation | None:
        """Find where a state is located."""
        return self._locations.get(state_id)

    def remove_state(self, state_id: str) -> None:
        """Remove a state from the registry."""
        if state_id in self._locations:
            loc = self._locations.pop(state_id)
            if loc.node_id in self._nodes:
                self._nodes[loc.node_id].used_slots = max(0, self._nodes[loc.node_id].used_slots - 1)
            self._log("state_removed", state_id=state_id)

    def states_on_node(self, node_id: str) -> list[str]:
        """Return all state_ids on a given node."""
        return [s for s, loc in self._locations.items() if loc.node_id == node_id]

    # --- Locality-aware placement ---

    def best_node_for_placement(
        self, locality_hint: str = "local"
    ) -> NodeInfo | None:
        """
        Select the best node for placement.

        Prefers: same locality zone, healthy, most available capacity.
        """
        candidates = self.healthy_nodes()
        if not candidates:
            return None

        # Prefer same locality zone
        local = [n for n in candidates if n.locality_zone == locality_hint]
        pool = local if local else candidates

        # Most available capacity
        return max(pool, key=lambda n: n.available)

    # --- Observability ---

    def summary(self) -> dict[str, Any]:
        return {
            "total_nodes": len(self._nodes),
            "healthy_nodes": len(self.healthy_nodes()),
            "total_states": len(self._locations),
            "nodes": {
                nid: {
                    "status": n.status.value,
                    "used": n.used_slots,
                    "capacity": n.capacity_slots,
                    "zone": n.locality_zone,
                }
                for nid, n in self._nodes.items()
            },
        }

    def get_history(self) -> list[dict[str, Any]]:
        return list(self._history)

    def _log(self, event: str, **kwargs) -> None:
        entry = {"timestamp": time.monotonic(), "event": event, **kwargs}
        self._history.append(entry)
        logger.info("PNM REGISTRY: %s %s", event, kwargs)
