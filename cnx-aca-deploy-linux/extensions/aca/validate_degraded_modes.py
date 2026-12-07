# Copyright (c) 2026 Carlonoscopen, LLC. All rights reserved.
"""
ACA Degraded-Mode Validation

Tests that ACA behaves correctly under degraded conditions:
- ACA compute surface unavailable
- GPU unavailable (CPU fallback)
- Partial failures during computation

Invariants:
  2. ACA is optional by default.
  3. Fallback preserves correctness.
  4. CPU is the baseline.
"""

from __future__ import annotations

import logging
from typing import Any
from unittest.mock import patch

import numpy as np

from .aca_client import ACAClient
from . import aca_local_server as server

logger = logging.getLogger(__name__)


def validate_cpu_fallback_on_gpu_failure() -> dict[str, Any]:
    """
    Validate that when GPU is detected but fails during execution,
    the system falls back to CPU and returns a correct result.
    """
    query = np.random.randn(64).astype(np.float64)
    corpus = np.random.randn(100, 64).astype(np.float64)

    # Get CPU baseline result
    client_cpu = ACAClient(mode="cpu")
    cpu_result = client_cpu.vector_similarity_batch(query, corpus, top_k=5)

    # Simulate GPU being "available" but failing at execution
    with patch.object(server, "_GPU_AVAILABLE", True):
        with patch.object(
            server, "_vector_similarity_gpu",
            side_effect=RuntimeError("Simulated GPU failure"),
        ):
            client_gpu = ACAClient(mode="gpu")
            gpu_result = client_gpu.vector_similarity_batch(query, corpus, top_k=5)

    return {
        "test": "cpu_fallback_on_gpu_failure",
        "passed": (
            gpu_result["status"] == "success"
            and gpu_result["mode"] == "cpu"
            and gpu_result["fallback_used"] is True
            and gpu_result["data"]["indices"] == cpu_result["data"]["indices"]
        ),
        "cpu_result_mode": cpu_result["mode"],
        "fallback_result_mode": gpu_result["mode"],
        "fallback_used": gpu_result["fallback_used"],
    }


def validate_aca_optional() -> dict[str, Any]:
    """
    Validate that ACA being unavailable does not crash the caller.
    The adapter returns a safe 'unavailable' result.
    """
    from .hre_aca_adapter import HREACAAdapter

    adapter = HREACAAdapter()

    # Force preflight to fail
    with patch.object(
        adapter, "preflight",
        return_value={"passed": False, "checks": [], "errors": ["forced"]},
    ):
        adapter._preflight_passed = False
        query = np.array([1.0, 0.0, 0.0])
        corpus = np.array([[1.0, 0.0, 0.0]])
        result = adapter.vector_similarity_batch(query, corpus, top_k=1)

    return {
        "test": "aca_optional",
        "passed": (
            result["status"] == "unavailable"
            and result["data"] is None
            and result["reason"] == "aca_preflight_failed"
        ),
        "result_status": result["status"],
    }


def run_all_degraded_validations() -> list[dict[str, Any]]:
    """Run all degraded-mode validations and return results."""
    results = [
        validate_cpu_fallback_on_gpu_failure(),
        validate_aca_optional(),
    ]
    return results
