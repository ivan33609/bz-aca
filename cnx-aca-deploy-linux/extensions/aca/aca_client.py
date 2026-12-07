# Copyright (c) 2026 Carlonoscopen, LLC. All rights reserved.
"""
ACA Client — Caller-Facing Compute Interface

This client provides the frozen caller contract (result, mode) for
all ACA compute operations. It delegates to the local server and
handles fallback at the client boundary.

Invariants:
  2. ACA is optional by default.
  3. Fallback preserves correctness.
  11. Caller contract (result, mode) is frozen.
"""

from __future__ import annotations

import logging
from typing import Any

import numpy as np

from . import aca_local_server as server

logger = logging.getLogger(__name__)


class ACAClient:
    """
    Client interface for ACA compute operations.

    The client enforces the caller contract: every call returns
    (result, mode) where result contains at minimum {status, data,
    mode, latency_ms, fallback_used}.
    """

    def __init__(self, *, mode: str | None = None):
        """
        Parameters
        ----------
        mode : str or None
            Force execution tier for all operations.
            None = auto-detect per call.
        """
        self._forced_mode = mode

    @property
    def available_mode(self) -> str:
        """Return the highest available execution tier."""
        return server.available_mode()

    def vector_similarity_batch(
        self,
        query: np.ndarray,
        corpus: np.ndarray,
        *,
        top_k: int = 10,
    ) -> dict[str, Any]:
        """
        Batch cosine-similarity search.

        Returns the frozen contract shape:
        {status, data, mode, latency_ms, fallback_used}
        """
        return server.vector_similarity_batch(
            query, corpus, top_k=top_k, mode=self._forced_mode
        )

    def dense_matrix_multiply(
        self,
        a: np.ndarray,
        b: np.ndarray,
    ) -> dict[str, Any]:
        """
        Bounded dense matrix multiplication.

        Returns the frozen contract shape:
        {status, data, mode, latency_ms, fallback_used}
        """
        return server.dense_matrix_multiply(
            a, b, mode=self._forced_mode
        )

    def health(self) -> dict[str, Any]:
        """
        Return health status of the ACA compute surface.

        Returns
        -------
        dict with {available, mode, gpu_detected}
        """
        return {
            "available": True,
            "mode": self.available_mode,
            "gpu_detected": server._GPU_AVAILABLE,
        }
