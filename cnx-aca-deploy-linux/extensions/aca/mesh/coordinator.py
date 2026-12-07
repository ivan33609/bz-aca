# Copyright (c) 2026 Carlonoscopen, LLC. All rights reserved.
"""
ACA Mesh — Coordinator

Bounded compute routing + aggregation for mesh-eligible workloads.
Partitions eligible workloads, dispatches to ACA compute, aggregates
results, and falls back to direct ACA on any mesh failure.

Design freeze constraints (§1–§2):
  - Caller contract (result, mode) is frozen — mesh adds mesh_meta only.
  - Partition thresholds are frozen constants.
  - Partition determinism: same input + config → same boundaries.
  - Fallback chain: mesh → direct ACA → error.
  - Partial results are non-final, non-authoritative by default.
  - No randomized splitting, no load-based dynamic partitioning.
"""

from __future__ import annotations

import time
import logging
from typing import Any

import numpy as np

from ..aca_local_server import (
    vector_similarity_batch,
    dense_matrix_multiply,
)
from .node import ACANode
from .config import MeshConfig

logger = logging.getLogger(__name__)


class MeshCoordinator:
    """
    Mesh coordinator for bounded compute routing.

    Responsibilities:
      1. Determine partition eligibility.
      2. Partition workload deterministically.
      3. Dispatch partitions to ACA compute.
      4. Aggregate results deterministically.
      5. Fall back to direct ACA on any failure.
    """

    def __init__(self, config: MeshConfig, node: ACANode):
        self._config = config
        self._node = node

    @property
    def is_available(self) -> bool:
        """Coordinator is available if mesh is enabled and node is healthy."""
        return self._config.mesh_enabled and self._node.is_healthy()

    # ------------------------------------------------------------------
    # Vector Similarity — Mesh Path
    # ------------------------------------------------------------------

    def vector_similarity_batch(
        self,
        query: np.ndarray,
        corpus: np.ndarray,
        *,
        top_k: int = 10,
    ) -> dict[str, Any]:
        """
        Mesh-routed batch vector similarity.

        If eligible: partition corpus → compute per-partition →
        aggregate top-k across partitions.

        If not eligible or on failure: fall back to direct ACA.
        """
        t0 = time.perf_counter()
        n_vectors = corpus.shape[0]

        # Eligibility gate
        if not self._config.is_vector_partitionable(n_vectors):
            return self._direct_vector(query, corpus, top_k=top_k)

        # Coordinator health gate
        if not self.is_available:
            return self._fallback_vector(
                query, corpus, top_k=top_k,
                reason="coordinator_unavailable", t0=t0,
            )

        # Deterministic partitioning
        n_parts = self._config.vector_default_partitions
        try:
            partitions = self._partition_vectors(corpus, n_parts)
        except Exception as exc:
            logger.warning("Vector partition failed: %s", exc)
            return self._fallback_vector(
                query, corpus, top_k=top_k,
                reason="partition_failed", t0=t0,
            )

        # Dispatch + per-partition compute
        try:
            partition_results = []
            for part_corpus, offset in partitions:
                r = vector_similarity_batch(query, part_corpus, top_k=top_k)
                if r["status"] != "success":
                    raise RuntimeError(f"Partition compute failed: {r}")
                # Adjust indices to global space
                adjusted_indices = [idx + offset for idx in r["data"]["indices"]]
                partition_results.append({
                    "indices": adjusted_indices,
                    "scores": r["data"]["scores"],
                    "mode": r["mode"],
                })
        except Exception as exc:
            logger.warning("Mesh dispatch failed, retrying direct: %s", exc)
            return self._fallback_vector(
                query, corpus, top_k=top_k,
                reason="partition_failed", t0=t0,
            )

        # Deterministic aggregation — merge top-k across partitions
        try:
            aggregated = self._aggregate_vector_results(
                partition_results, top_k
            )
        except Exception as exc:
            logger.warning("Aggregation failed, retrying direct: %s", exc)
            # Design freeze §1.3: retry full workload through direct ACA
            direct = vector_similarity_batch(query, corpus, top_k=top_k)
            if direct["status"] == "success":
                latency = (time.perf_counter() - t0) * 1000.0
                direct["fallback_used"] = True
                direct["mesh_meta"] = self._mesh_meta(
                    n_parts, "failed",
                    fallback_reason="aggregation_failed",
                    latency_ms=latency,
                )
                direct["latency_ms"] = round(latency, 3)
                return direct
            # Both mesh and direct failed → partial
            return self._partial_result(
                n_parts, len(partition_results), t0,
                error=str(exc),
            )

        latency = (time.perf_counter() - t0) * 1000.0
        return {
            "status": "success",
            "data": aggregated,
            "mode": "mesh",
            "mesh_meta": self._mesh_meta(
                n_parts, "concatenate", latency_ms=latency,
            ),
            "latency_ms": round(latency, 3),
            "fallback_used": False,
        }

    # ------------------------------------------------------------------
    # Matrix Multiplication — Mesh Path
    # ------------------------------------------------------------------

    def dense_matrix_multiply(
        self,
        a: np.ndarray,
        b: np.ndarray,
    ) -> dict[str, Any]:
        """
        Mesh-routed dense matrix multiplication.

        If eligible: partition into quadrant blocks → compute →
        reassemble.

        If not eligible or on failure: fall back to direct ACA.
        """
        t0 = time.perf_counter()
        dim = min(a.shape[0], a.shape[1], b.shape[0], b.shape[1])

        # Eligibility gate
        if not self._config.is_matrix_partitionable(dim):
            return self._direct_matmul(a, b)

        # Coordinator health gate
        if not self.is_available:
            return self._fallback_matmul(
                a, b, reason="coordinator_unavailable", t0=t0,
            )

        n_parts = self._config.matrix_default_partitions
        try:
            # Deterministic 2×2 block partition
            blocks = self._partition_matrix(a, b)
        except Exception as exc:
            logger.warning("Matrix partition failed: %s", exc)
            return self._fallback_matmul(
                a, b, reason="partition_failed", t0=t0,
            )

        # Dispatch block multiplications
        try:
            # C = [[A00*B00 + A01*B10, A00*B01 + A01*B11],
            #       [A10*B00 + A11*B10, A10*B01 + A11*B11]]
            (a00, a01, a10, a11), (b00, b01, b10, b11) = blocks

            c00_r1 = dense_matrix_multiply(a00, b00)
            c00_r2 = dense_matrix_multiply(a01, b10)
            c01_r1 = dense_matrix_multiply(a00, b01)
            c01_r2 = dense_matrix_multiply(a01, b11)
            c10_r1 = dense_matrix_multiply(a10, b00)
            c10_r2 = dense_matrix_multiply(a11, b10)
            c11_r1 = dense_matrix_multiply(a10, b01)
            c11_r2 = dense_matrix_multiply(a11, b11)

            # Verify all succeeded
            for r in [c00_r1, c00_r2, c01_r1, c01_r2,
                       c10_r1, c10_r2, c11_r1, c11_r2]:
                if r["status"] != "success":
                    raise RuntimeError(f"Block compute failed: {r}")

        except Exception as exc:
            logger.warning("Matrix mesh dispatch failed: %s", exc)
            return self._fallback_matmul(
                a, b, reason="partition_failed", t0=t0,
            )

        # Deterministic block reassembly
        try:
            c00 = c00_r1["data"] + c00_r2["data"]
            c01 = c01_r1["data"] + c01_r2["data"]
            c10 = c10_r1["data"] + c10_r2["data"]
            c11 = c11_r1["data"] + c11_r2["data"]

            result_data = np.block([[c00, c01], [c10, c11]])
        except Exception as exc:
            logger.warning("Matrix aggregation failed: %s", exc)
            direct = dense_matrix_multiply(a, b)
            if direct["status"] == "success":
                latency = (time.perf_counter() - t0) * 1000.0
                direct["fallback_used"] = True
                direct["mesh_meta"] = self._mesh_meta(
                    n_parts, "failed",
                    fallback_reason="aggregation_failed",
                    latency_ms=latency,
                )
                direct["latency_ms"] = round(latency, 3)
                return direct
            return self._partial_result(
                n_parts, 0, t0, error=str(exc),
            )

        latency = (time.perf_counter() - t0) * 1000.0
        return {
            "status": "success",
            "data": result_data,
            "mode": "mesh",
            "mesh_meta": self._mesh_meta(
                n_parts, "block_reassemble", latency_ms=latency,
            ),
            "latency_ms": round(latency, 3),
            "fallback_used": False,
        }

    # ------------------------------------------------------------------
    # Partitioning (deterministic)
    # ------------------------------------------------------------------

    @staticmethod
    def _partition_vectors(
        corpus: np.ndarray, n_parts: int
    ) -> list[tuple[np.ndarray, int]]:
        """
        Deterministically partition a corpus into n_parts chunks.
        Returns list of (sub_corpus, global_offset) pairs.

        Determinism: same input + n_parts → same boundaries every time.
        """
        n = corpus.shape[0]
        chunk_size = n // n_parts
        partitions = []
        for i in range(n_parts):
            start = i * chunk_size
            end = start + chunk_size if i < n_parts - 1 else n
            partitions.append((corpus[start:end], start))
        return partitions

    @staticmethod
    def _partition_matrix(
        a: np.ndarray, b: np.ndarray
    ) -> tuple[tuple[np.ndarray, ...], tuple[np.ndarray, ...]]:
        """
        Deterministic 2×2 block partition for matrix multiplication.

        Returns (a_blocks, b_blocks) where each is (00, 01, 10, 11).
        """
        m_a, n_a = a.shape
        m_b, n_b = b.shape
        mid_a_row = m_a // 2
        mid_a_col = n_a // 2
        mid_b_row = m_b // 2
        mid_b_col = n_b // 2

        a_blocks = (
            a[:mid_a_row, :mid_a_col],
            a[:mid_a_row, mid_a_col:],
            a[mid_a_row:, :mid_a_col],
            a[mid_a_row:, mid_a_col:],
        )
        b_blocks = (
            b[:mid_b_row, :mid_b_col],
            b[:mid_b_row, mid_b_col:],
            b[mid_b_row:, :mid_b_col],
            b[mid_b_row:, mid_b_col:],
        )
        return a_blocks, b_blocks

    # ------------------------------------------------------------------
    # Aggregation (deterministic)
    # ------------------------------------------------------------------

    @staticmethod
    def _aggregate_vector_results(
        partition_results: list[dict[str, Any]], top_k: int
    ) -> dict[str, Any]:
        """
        Merge top-k results across partitions deterministically.

        Collects all (index, score) pairs, sorts by score descending,
        returns the global top-k.
        """
        all_pairs: list[tuple[int, float]] = []
        for pr in partition_results:
            for idx, score in zip(pr["indices"], pr["scores"]):
                all_pairs.append((idx, score))

        # Deterministic sort: by score descending, then by index ascending
        all_pairs.sort(key=lambda p: (-p[1], p[0]))
        top = all_pairs[:top_k]

        return {
            "indices": [p[0] for p in top],
            "scores": [p[1] for p in top],
        }

    # ------------------------------------------------------------------
    # Fallback + Direct paths
    # ------------------------------------------------------------------

    def _direct_vector(
        self, query: np.ndarray, corpus: np.ndarray, *, top_k: int
    ) -> dict[str, Any]:
        """Direct ACA execution — mesh not used."""
        return vector_similarity_batch(query, corpus, top_k=top_k)

    def _direct_matmul(
        self, a: np.ndarray, b: np.ndarray
    ) -> dict[str, Any]:
        """Direct ACA execution — mesh not used."""
        return dense_matrix_multiply(a, b)

    def _fallback_vector(
        self,
        query: np.ndarray,
        corpus: np.ndarray,
        *,
        top_k: int,
        reason: str,
        t0: float,
    ) -> dict[str, Any]:
        """Fallback to direct ACA with mesh fallback metadata."""
        result = vector_similarity_batch(query, corpus, top_k=top_k)
        latency = (time.perf_counter() - t0) * 1000.0
        result["fallback_used"] = True
        result["mesh_meta"] = self._mesh_meta(
            0, "none", fallback_reason=reason, latency_ms=latency,
        )
        result["latency_ms"] = round(latency, 3)
        return result

    def _fallback_matmul(
        self,
        a: np.ndarray,
        b: np.ndarray,
        *,
        reason: str,
        t0: float,
    ) -> dict[str, Any]:
        """Fallback to direct ACA with mesh fallback metadata."""
        result = dense_matrix_multiply(a, b)
        latency = (time.perf_counter() - t0) * 1000.0
        result["fallback_used"] = True
        result["mesh_meta"] = self._mesh_meta(
            0, "none", fallback_reason=reason, latency_ms=latency,
        )
        result["latency_ms"] = round(latency, 3)
        return result

    # ------------------------------------------------------------------
    # Metadata helpers
    # ------------------------------------------------------------------

    def _mesh_meta(
        self,
        partitions: int,
        aggregation: str,
        *,
        fallback_reason: str | None = None,
        latency_ms: float = 0.0,
    ) -> dict[str, Any]:
        """Build bounded mesh metadata per design freeze §1."""
        meta: dict[str, Any] = {
            "partitions": partitions,
            "node_id": self._node.node_id,
            "aggregation": aggregation,
            "mesh_latency_ms": round(latency_ms, 3),
        }
        if fallback_reason is not None:
            meta["mesh_fallback_reason"] = fallback_reason
        return meta

    def _partial_result(
        self,
        partitions: int,
        completed: int,
        t0: float,
        *,
        error: str,
    ) -> dict[str, Any]:
        """
        Return a partial result per design freeze §1.3.

        Partial results are non-final, non-authoritative by default.
        """
        latency = (time.perf_counter() - t0) * 1000.0
        return {
            "status": "partial",
            "data": None,
            "mode": "mesh",
            "mesh_meta": {
                "partitions": partitions,
                "partitions_completed": completed,
                "node_id": self._node.node_id,
                "aggregation": "failed",
                "aggregation_error": error,
            },
            "latency_ms": round(latency, 3),
            "fallback_used": False,
        }
