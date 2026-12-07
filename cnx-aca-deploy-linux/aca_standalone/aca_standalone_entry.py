# Copyright (c) 2026 Carlonoscopen, LLC. All rights reserved.
"""
ACA Standalone Entry Point

Provides the same ACA compute interface as the CNX-integrated mode,
but without requiring the CNX platform. This is a bounded compute
feature — not a broad application or general-purpose service.

Invariants:
  9. Standalone mode is a bounded compute feature, not a broad platform.
  11. Caller contract (result, mode) is frozen.
  12. Behavior must not diverge between CNX-integrated and standalone modes.
"""

from __future__ import annotations

import logging
from typing import Any

import numpy as np

# Import from the single ACA implementation
import sys
import os

# Ensure extensions/aca is importable
_fork_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _fork_root not in sys.path:
    sys.path.insert(0, _fork_root)

from extensions.aca.aca_client import ACAClient
from extensions.aca.aca_preflight_check import run_preflight
from extensions.aca.aca_operation_logger import log_operation

logger = logging.getLogger(__name__)


class ACAStandalone:
    """
    Standalone ACA compute interface.

    Same contract as CNX-integrated mode. Same client. Same
    preflight. Same logging. Different host context.
    """

    def __init__(self, *, mode: str | None = None):
        self._client = ACAClient(mode=mode)
        self._preflight_passed: bool | None = None

    def preflight(self) -> dict[str, Any]:
        """Run preflight checks."""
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
        """Batch cosine-similarity search — frozen contract."""
        if self._preflight_passed is None:
            self.preflight()
        if not self._preflight_passed:
            return self._unavailable("vector_similarity_batch")

        result = self._client.vector_similarity_batch(query, corpus, top_k=top_k)
        log_operation(
            operation="vector_similarity_batch",
            mode=result["mode"],
            status=result["status"],
            latency_ms=result["latency_ms"],
            fallback_used=result.get("fallback_used", False),
        )
        return result

    def dense_matrix_multiply(
        self,
        a: np.ndarray,
        b: np.ndarray,
    ) -> dict[str, Any]:
        """Dense matrix multiplication — frozen contract."""
        if self._preflight_passed is None:
            self.preflight()
        if not self._preflight_passed:
            return self._unavailable("dense_matrix_multiply")

        result = self._client.dense_matrix_multiply(a, b)
        log_operation(
            operation="dense_matrix_multiply",
            mode=result["mode"],
            status=result["status"],
            latency_ms=result["latency_ms"],
            fallback_used=result.get("fallback_used", False),
        )
        return result

    def health(self) -> dict[str, Any]:
        """Return ACA health status."""
        return self._client.health()

    @staticmethod
    def _unavailable(operation: str) -> dict[str, Any]:
        return {
            "status": "unavailable",
            "data": None,
            "mode": "none",
            "latency_ms": 0.0,
            "fallback_used": False,
            "reason": "aca_preflight_failed",
        }
