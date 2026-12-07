# Copyright (c) 2026 Carlonoscopen, LLC. All rights reserved.
"""
ACA Local Server — Bounded Numerical Compute Surface

Invariants (from ACA_ARCHITECTURAL_INVARIANTS.md):
  1. Compute-only — no interpretation, governance, or semantic logic.
  3. Fallback preserves correctness — CPU baseline always works.
  4. CPU is the baseline — GPU is optional and environment-dependent.
  5. Routing is deterministic — no probabilistic dispatch.
  6. Logging is bounded and metadata-only — no payload logging.
"""

from __future__ import annotations

import time
import logging
from typing import Any

import numpy as np

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Tier Detection
# ---------------------------------------------------------------------------

def _detect_gpu() -> bool:
    """Check whether a usable GPU is available via CuPy."""
    try:
        import cupy as cp  # noqa: F401
        cp.cuda.Device(0).compute_capability
        return True
    except Exception:
        return False


_GPU_AVAILABLE: bool = _detect_gpu()


def available_mode() -> str:
    """Return the highest available execution tier."""
    return "gpu" if _GPU_AVAILABLE else "cpu"


# ---------------------------------------------------------------------------
# Compute Operations
# ---------------------------------------------------------------------------

def vector_similarity_batch(
    query: np.ndarray,
    corpus: np.ndarray,
    *,
    top_k: int = 10,
    mode: str | None = None,
) -> dict[str, Any]:
    """
    Batch cosine-similarity search.

    Parameters
    ----------
    query : np.ndarray
        1-D query vector.
    corpus : np.ndarray
        2-D matrix of corpus vectors (rows).
    top_k : int
        Number of top results to return.
    mode : str or None
        Force execution tier ("cpu" | "gpu"). None = auto-detect.

    Returns
    -------
    dict  {"status", "data", "mode", "latency_ms"}
        Frozen caller contract shape.
    """
    effective_mode = mode or available_mode()
    t0 = time.perf_counter()

    try:
        if effective_mode == "gpu" and _GPU_AVAILABLE:
            result_data = _vector_similarity_gpu(query, corpus, top_k)
        else:
            effective_mode = "cpu"
            result_data = _vector_similarity_cpu(query, corpus, top_k)

        latency = (time.perf_counter() - t0) * 1000.0
        return {
            "status": "success",
            "data": result_data,
            "mode": effective_mode,
            "latency_ms": round(latency, 3),
            "fallback_used": (mode == "gpu" and effective_mode == "cpu"),
        }
    except Exception as exc:
        # Fallback to CPU on any GPU failure
        if effective_mode == "gpu":
            logger.warning("GPU execution failed, falling back to CPU: %s", exc)
            result_data = _vector_similarity_cpu(query, corpus, top_k)
            latency = (time.perf_counter() - t0) * 1000.0
            return {
                "status": "success",
                "data": result_data,
                "mode": "cpu",
                "latency_ms": round(latency, 3),
                "fallback_used": True,
            }
        raise


def dense_matrix_multiply(
    a: np.ndarray,
    b: np.ndarray,
    *,
    mode: str | None = None,
) -> dict[str, Any]:
    """
    Bounded dense matrix multiplication.

    Parameters
    ----------
    a, b : np.ndarray
        Input matrices.
    mode : str or None
        Force execution tier. None = auto-detect.

    Returns
    -------
    dict  {"status", "data", "mode", "latency_ms"}
    """
    effective_mode = mode or available_mode()
    t0 = time.perf_counter()

    try:
        if effective_mode == "gpu" and _GPU_AVAILABLE:
            result_data = _matmul_gpu(a, b)
        else:
            effective_mode = "cpu"
            result_data = _matmul_cpu(a, b)

        latency = (time.perf_counter() - t0) * 1000.0
        return {
            "status": "success",
            "data": result_data,
            "mode": effective_mode,
            "latency_ms": round(latency, 3),
            "fallback_used": (mode == "gpu" and effective_mode == "cpu"),
        }
    except Exception as exc:
        if effective_mode == "gpu":
            logger.warning("GPU matmul failed, falling back to CPU: %s", exc)
            result_data = _matmul_cpu(a, b)
            latency = (time.perf_counter() - t0) * 1000.0
            return {
                "status": "success",
                "data": result_data,
                "mode": "cpu",
                "latency_ms": round(latency, 3),
                "fallback_used": True,
            }
        raise


# ---------------------------------------------------------------------------
# CPU Implementations
# ---------------------------------------------------------------------------

def _vector_similarity_cpu(
    query: np.ndarray, corpus: np.ndarray, top_k: int
) -> dict[str, Any]:
    """CPU cosine similarity — the baseline that always works."""
    query_norm = query / (np.linalg.norm(query) + 1e-10)
    corpus_norms = corpus / (
        np.linalg.norm(corpus, axis=1, keepdims=True) + 1e-10
    )
    similarities = corpus_norms @ query_norm
    top_indices = np.argsort(similarities)[-top_k:][::-1]
    return {
        "indices": top_indices.tolist(),
        "scores": similarities[top_indices].tolist(),
    }


def _matmul_cpu(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """CPU matrix multiplication — the baseline that always works."""
    return np.matmul(a, b)


# ---------------------------------------------------------------------------
# GPU Implementations
# ---------------------------------------------------------------------------

def _vector_similarity_gpu(
    query: np.ndarray, corpus: np.ndarray, top_k: int
) -> dict[str, Any]:
    """GPU cosine similarity via CuPy."""
    import cupy as cp

    q_gpu = cp.asarray(query)
    c_gpu = cp.asarray(corpus)
    q_norm = q_gpu / (cp.linalg.norm(q_gpu) + 1e-10)
    c_norms = c_gpu / (cp.linalg.norm(c_gpu, axis=1, keepdims=True) + 1e-10)
    sims = c_norms @ q_norm
    top_idx = cp.argsort(sims)[-top_k:][::-1]
    return {
        "indices": cp.asnumpy(top_idx).tolist(),
        "scores": cp.asnumpy(sims[top_idx]).tolist(),
    }


def _matmul_gpu(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """GPU matrix multiplication via CuPy."""
    import cupy as cp

    return cp.asnumpy(cp.matmul(cp.asarray(a), cp.asarray(b)))
