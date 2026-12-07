# Copyright (c) 2026 Carlonoscopen, LLC. All rights reserved.
"""
ACA Mesh — Node Model

Represents a single ACA compute node with identity, health status,
and capability reporting. Phase 2 operates on a single local node;
the model is structured to not block a later multi-node path per
ACA_DISTRIBUTED_COMPUTE_NOTE.md.

Design freeze constraints:
  - Node health check is a mesh preflight requirement.
  - Node identity appears in mesh_meta as node_id.
  - No semantic or governance logic enters the node model.
"""

from __future__ import annotations

import time
import logging
from dataclasses import dataclass, field
from typing import Any

logger = logging.getLogger(__name__)


@dataclass(frozen=False)
class NodeCapability:
    """Reported capability of a compute node."""
    cpu: bool = True
    gpu: bool = False
    max_vector_batch: int = 10_000
    max_matrix_dim: int = 4096


@dataclass
class NodeHealth:
    """Health snapshot of a compute node."""
    reachable: bool = True
    last_check_ms: float = 0.0
    error: str | None = None


@dataclass
class ACANode:
    """
    Single ACA compute node.

    Attributes
    ----------
    node_id : str
        Unique node identifier. Phase 2 default: "local-0".
    capability : NodeCapability
        What this node can do.
    health : NodeHealth
        Current health state.
    """
    node_id: str = "local-0"
    capability: NodeCapability = field(default_factory=NodeCapability)
    health: NodeHealth = field(default_factory=NodeHealth)

    def check_health(self) -> NodeHealth:
        """
        Run a health check against this node.

        Phase 2: the local node is healthy if the ACA compute
        surface is importable and a trivial operation succeeds.
        """
        t0 = time.perf_counter()
        try:
            from ..aca_local_server import available_mode
            mode = available_mode()
            self.capability.gpu = (mode == "gpu")
            self.health = NodeHealth(
                reachable=True,
                last_check_ms=round((time.perf_counter() - t0) * 1000, 3),
                error=None,
            )
        except Exception as exc:
            self.health = NodeHealth(
                reachable=False,
                last_check_ms=round((time.perf_counter() - t0) * 1000, 3),
                error=str(exc),
            )
        return self.health

    def is_healthy(self) -> bool:
        """Return True if the last health check passed."""
        return self.health.reachable

    def to_dict(self) -> dict[str, Any]:
        """Serialize to bounded metadata dict."""
        return {
            "node_id": self.node_id,
            "reachable": self.health.reachable,
            "cpu": self.capability.cpu,
            "gpu": self.capability.gpu,
            "last_check_ms": self.health.last_check_ms,
        }
