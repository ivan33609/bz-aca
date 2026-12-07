# Copyright (c) 2026 Carlonoscopen, LLC. All rights reserved.
"""
HRE ACA Adapter — Canonical CNX Entry Point

All CNX consumers access ACA through this adapter. No direct client
usage. This preserves governance boundary separation: CNX controls
when and whether ACA is invoked; ACA only computes.

Invariants:
  1. ACA is compute-only.
  8. In CNX-integrated mode, all access goes through hre_aca_adapter.py.
  10. No semantic or authority responsibility enters ACA.
"""

from __future__ import annotations

import logging
import time
from typing import Any

import numpy as np

from .aca_client import ACAClient
from .aca_operation_logger import log_operation
from .aca_preflight_check import run_preflight, PreflightFailure

logger = logging.getLogger(__name__)


class HREACAAdapter:
    """
    CNX-integrated adapter for ACA compute.

    This is the sole entry point for CNX consumers. It performs
    preflight checks, delegates to the ACA client, logs the
    operation, and returns the frozen contract shape.
    """

    def __init__(self, *, mode: str | None = None, mesh_enabled: bool = False):
        """
        Parameters
        ----------
        mode : str or None
            Force execution tier. None = auto-detect.
        mesh_enabled : bool
            Enable mesh routing (Phase 2). Default False.
        """
        self._client = ACAClient(mode=mode)
        self._mesh_enabled = mesh_enabled
        self._preflight_passed: bool | None = None
        self._mesh_adapter = None

        # Phase 2: initialize mesh adapter when mesh is enabled
        if self._mesh_enabled:
            from .mesh.config import MeshConfig
            from .mesh.mesh_adapter import MeshAdapter
            mesh_config = MeshConfig(mesh_enabled=True)
            self._mesh_adapter = MeshAdapter(config=mesh_config)

    def preflight(self) -> dict[str, Any]:
        """
        Run preflight checks. Returns {passed, checks, errors}.
        Must be called before compute operations.
        """
        result = run_preflight(self._client)
        self._preflight_passed = result["passed"]
        return result

    def vector_similarity_batch(
        self,
        query: np.ndarray,
        corpus: np.ndarray,
        *,
        top_k: int = 10,
    ) -> dict[str, Any]:
        """
        Adapter-mediated batch vector similarity.

        Runs preflight if not already done, delegates to ACA client,
        logs the operation, and returns the result.
        """
        if self._preflight_passed is None:
            self.preflight()

        if not self._preflight_passed:
            return self._unavailable_result("vector_similarity_batch")

        t0 = time.perf_counter()

        # Phase 2: route through mesh adapter when enabled
        if self._mesh_enabled and self._mesh_adapter is not None:
            result = self._mesh_adapter.vector_similarity_batch(
                query, corpus, top_k=top_k
            )
        else:
            result = self._client.vector_similarity_batch(
                query, corpus, top_k=top_k
            )

        adapter_latency = (time.perf_counter() - t0) * 1000.0

        log_operation(
            operation="vector_similarity_batch",
            mode=result["mode"],
            status=result["status"],
            latency_ms=adapter_latency,
            fallback_used=result.get("fallback_used", False),
            mesh_enabled=self._mesh_enabled,
            mesh_meta=result.get("mesh_meta"),
        )

        return result

    def dense_matrix_multiply(
        self,
        a: np.ndarray,
        b: np.ndarray,
    ) -> dict[str, Any]:
        """
        Adapter-mediated dense matrix multiplication.
        """
        if self._preflight_passed is None:
            self.preflight()

        if not self._preflight_passed:
            return self._unavailable_result("dense_matrix_multiply")

        t0 = time.perf_counter()

        # Phase 2: route through mesh adapter when enabled
        if self._mesh_enabled and self._mesh_adapter is not None:
            result = self._mesh_adapter.dense_matrix_multiply(a, b)
        else:
            result = self._client.dense_matrix_multiply(a, b)

        adapter_latency = (time.perf_counter() - t0) * 1000.0

        log_operation(
            operation="dense_matrix_multiply",
            mode=result["mode"],
            status=result["status"],
            latency_ms=adapter_latency,
            fallback_used=result.get("fallback_used", False),
            mesh_enabled=self._mesh_enabled,
            mesh_meta=result.get("mesh_meta"),
        )

        return result

    def health(self) -> dict[str, Any]:
        """Return ACA health through the adapter."""
        return self._client.health()

    @staticmethod
    def _unavailable_result(operation: str) -> dict[str, Any]:
        """
        Return a safe result when ACA is unavailable.
        Invariant #2: ACA is optional — unavailability is not an error
        for the caller; the caller must handle this gracefully.
        """
        logger.warning("ACA unavailable for %s — preflight failed.", operation)
        return {
            "status": "unavailable",
            "data": None,
            "mode": "none",
            "latency_ms": 0.0,
            "fallback_used": False,
            "reason": "aca_preflight_failed",
        }
