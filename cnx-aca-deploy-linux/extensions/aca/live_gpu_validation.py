# Copyright (c) 2026 Carlonoscopen, LLC. All rights reserved.
"""
ACA Live GPU Validation

Validates GPU execution tier when hardware is present.
Skips gracefully when no GPU is detected.

Invariants:
  4. CPU is the baseline. GPU is optional and environment-dependent.
  7. Validation is isolated. No live-session validation.
"""

from __future__ import annotations

import logging
from typing import Any

import numpy as np

from .aca_client import ACAClient
from . import aca_local_server as server

logger = logging.getLogger(__name__)


def validate_gpu_tier() -> dict[str, Any]:
    """
    Validate GPU execution when hardware is present.

    If GPU is not available, returns a skip result (not a failure).
    If GPU is available, verifies numerical equivalence between
    GPU and CPU results within tolerance.
    """
    if not server._GPU_AVAILABLE:
        return {
            "test": "gpu_tier",
            "passed": True,  # Skip is not failure
            "skipped": True,
            "reason": "No GPU detected — GPU tier validation skipped.",
        }

    query = np.random.randn(128).astype(np.float64)
    corpus = np.random.randn(500, 128).astype(np.float64)
    top_k = 10

    client_cpu = ACAClient(mode="cpu")
    client_gpu = ACAClient(mode="gpu")

    cpu_result = client_cpu.vector_similarity_batch(query, corpus, top_k=top_k)
    gpu_result = client_gpu.vector_similarity_batch(query, corpus, top_k=top_k)

    # Numerical equivalence within tolerance
    cpu_scores = np.array(cpu_result["data"]["scores"])
    gpu_scores = np.array(gpu_result["data"]["scores"])
    score_match = np.allclose(cpu_scores, gpu_scores, atol=1e-6)

    index_match = cpu_result["data"]["indices"] == gpu_result["data"]["indices"]

    return {
        "test": "gpu_tier",
        "passed": score_match and index_match,
        "skipped": False,
        "cpu_mode": cpu_result["mode"],
        "gpu_mode": gpu_result["mode"],
        "score_match": bool(score_match),
        "index_match": bool(index_match),
        "cpu_latency_ms": cpu_result["latency_ms"],
        "gpu_latency_ms": gpu_result["latency_ms"],
    }


def validate_gpu_matmul() -> dict[str, Any]:
    """
    Validate GPU dense matrix multiplication against CPU baseline.
    """
    if not server._GPU_AVAILABLE:
        return {
            "test": "gpu_matmul",
            "passed": True,
            "skipped": True,
            "reason": "No GPU detected.",
        }

    a = np.random.randn(256, 256).astype(np.float64)
    b = np.random.randn(256, 256).astype(np.float64)

    client_cpu = ACAClient(mode="cpu")
    client_gpu = ACAClient(mode="gpu")

    cpu_result = client_cpu.dense_matrix_multiply(a, b)
    gpu_result = client_gpu.dense_matrix_multiply(a, b)

    match = np.allclose(cpu_result["data"], gpu_result["data"], atol=1e-6)

    return {
        "test": "gpu_matmul",
        "passed": bool(match),
        "skipped": False,
        "numerical_match": bool(match),
    }
