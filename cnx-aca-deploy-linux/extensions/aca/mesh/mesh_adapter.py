# Copyright (c) 2026 Carlonoscopen, LLC. All rights reserved.
"""
ACA Mesh — Mesh Adapter

Entry point for mesh-eligible workloads. Consumed by
hre_aca_adapter.py — not directly by CNX consumers.

Adapter chain (proposal §3.1):
  CNX consumer
    → hre_aca_adapter.py (canonical CNX entry)
      → mesh_adapter.py (mesh-eligible routing)  ← this file
        → coordinator.py (partition + dispatch)
          → aca_local_server.py (compute execution)
        ← coordinator.py (aggregate results)
      ← mesh_adapter.py (return to adapter)
    ← hre_aca_adapter.py (return to consumer)

Design freeze constraints:
  - No bypass. No direct mesh access from CNX consumers.
  - Mesh is transparent to callers except through mesh_meta.
  - Falls back to direct ACA when mesh is unavailable.
"""

from __future__ import annotations

import logging
from typing import Any

import numpy as np

from .config import MeshConfig, DEFAULT_CONFIG
from .node import ACANode
from .coordinator import MeshCoordinator

logger = logging.getLogger(__name__)


class MeshAdapter:
    """
    Mesh entry point for the adapter chain.

    Initializes the node, runs mesh preflight, and delegates to
    the coordinator for mesh-eligible workloads.
    """

    def __init__(self, config: MeshConfig | None = None):
        self._config = config or DEFAULT_CONFIG
        self._node = ACANode(node_id="local-0")
        self._coordinator = MeshCoordinator(self._config, self._node)
        self._preflight_passed: bool | None = None

    def mesh_preflight(self) -> dict[str, Any]:
        """
        Run mesh-specific preflight checks (proposal §3.3):
          1. Node visibility — at least one ACA node is reachable.
          2. Coordinator health — can partition and aggregate.
          3. Fallback safety — direct ACA execution works.
        """
        checks: list[dict[str, Any]] = []
        errors: list[str] = []

        # Check 1: Node visibility
        health = self._node.check_health()
        node_ok = health.reachable
        checks.append({"name": "node_visibility", "passed": node_ok})
        if not node_ok:
            errors.append(f"Node {self._node.node_id} unreachable: {health.error}")

        # Check 2: Coordinator health
        coord_ok = self._coordinator.is_available
        checks.append({"name": "coordinator_health", "passed": coord_ok})
        if not coord_ok:
            errors.append("Coordinator unavailable (mesh disabled or node unhealthy).")

        # Check 3: Fallback safety — verify direct ACA works
        try:
            from ..aca_local_server import vector_similarity_batch
            test_q = np.array([1.0, 0.0], dtype=np.float64)
            test_c = np.array([[1.0, 0.0], [0.0, 1.0]], dtype=np.float64)
            r = vector_similarity_batch(test_q, test_c, top_k=1)
            fallback_ok = r.get("status") == "success"
        except Exception as exc:
            fallback_ok = False
            errors.append(f"Fallback safety check failed: {exc}")
        checks.append({"name": "fallback_safety", "passed": fallback_ok})

        all_passed = all(c["passed"] for c in checks)
        self._preflight_passed = all_passed
        return {"passed": all_passed, "checks": checks, "errors": errors}

    def vector_similarity_batch(
        self,
        query: np.ndarray,
        corpus: np.ndarray,
        *,
        top_k: int = 10,
    ) -> dict[str, Any]:
        """Route vector similarity through mesh coordinator."""
        if self._preflight_passed is None:
            self.mesh_preflight()
        return self._coordinator.vector_similarity_batch(
            query, corpus, top_k=top_k
        )

    def dense_matrix_multiply(
        self,
        a: np.ndarray,
        b: np.ndarray,
    ) -> dict[str, Any]:
        """Route matrix multiplication through mesh coordinator."""
        if self._preflight_passed is None:
            self.mesh_preflight()
        return self._coordinator.dense_matrix_multiply(a, b)

    @property
    def mesh_enabled(self) -> bool:
        return self._config.mesh_enabled
