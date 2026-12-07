# Copyright (c) 2026 Carlonoscopen, LLC. All rights reserved.
"""
Test Suite: ACA Degraded Modes

Validates behavior under degraded conditions:
- GPU failure → CPU fallback
- ACA completely unavailable → safe unavailable result
- Preflight failure → no compute

Invariants:
  2. ACA is optional by default.
  3. Fallback preserves correctness.
  4. CPU is the baseline.
"""

import os
import sys
import unittest
from unittest.mock import patch

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from extensions.aca import aca_local_server as server
from extensions.aca.aca_client import ACAClient
from extensions.aca.hre_aca_adapter import HREACAAdapter


class TestACADegraded(unittest.TestCase):
    """Degraded-mode tests."""

    def setUp(self):
        self.query = np.random.randn(64).astype(np.float64)
        self.corpus = np.random.randn(200, 64).astype(np.float64)

    def test_cpu_fallback_on_gpu_failure(self):
        """GPU detected but fails → CPU fallback with correct result."""
        # CPU baseline
        client_cpu = ACAClient(mode="cpu")
        cpu_result = client_cpu.vector_similarity_batch(
            self.query, self.corpus, top_k=5
        )

        # Simulated GPU failure
        with patch.object(server, "_GPU_AVAILABLE", True):
            with patch.object(
                server, "_vector_similarity_gpu",
                side_effect=RuntimeError("Simulated GPU failure"),
            ):
                client_gpu = ACAClient(mode="gpu")
                gpu_result = client_gpu.vector_similarity_batch(
                    self.query, self.corpus, top_k=5
                )

        self.assertEqual(gpu_result["status"], "success")
        self.assertEqual(gpu_result["mode"], "cpu")
        self.assertTrue(gpu_result["fallback_used"])
        self.assertEqual(
            gpu_result["data"]["indices"], cpu_result["data"]["indices"]
        )

    def test_cpu_fallback_on_gpu_matmul_failure(self):
        """GPU matmul fails → CPU fallback."""
        a = np.random.randn(64, 64).astype(np.float64)
        b = np.random.randn(64, 64).astype(np.float64)

        with patch.object(server, "_GPU_AVAILABLE", True):
            with patch.object(
                server, "_matmul_gpu",
                side_effect=RuntimeError("Simulated GPU matmul failure"),
            ):
                client = ACAClient(mode="gpu")
                result = client.dense_matrix_multiply(a, b)

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["mode"], "cpu")
        self.assertTrue(result["fallback_used"])
        np.testing.assert_allclose(result["data"], np.matmul(a, b), atol=1e-10)

    def test_adapter_unavailable_on_preflight_failure(self):
        """Preflight fails → adapter returns unavailable, not crash."""
        adapter = HREACAAdapter()
        adapter._preflight_passed = False
        result = adapter.vector_similarity_batch(
            self.query, self.corpus, top_k=5
        )
        self.assertEqual(result["status"], "unavailable")
        self.assertIsNone(result["data"])
        self.assertEqual(result["mode"], "none")

    def test_adapter_unavailable_matmul(self):
        """Preflight fails → matmul also returns unavailable."""
        adapter = HREACAAdapter()
        adapter._preflight_passed = False
        a = np.random.randn(32, 32)
        b = np.random.randn(32, 32)
        result = adapter.dense_matrix_multiply(a, b)
        self.assertEqual(result["status"], "unavailable")
        self.assertIsNone(result["data"])

    def test_cpu_mode_always_works(self):
        """CPU mode returns success regardless of GPU state."""
        client = ACAClient(mode="cpu")
        result = client.vector_similarity_batch(
            self.query, self.corpus, top_k=5
        )
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["mode"], "cpu")
        self.assertFalse(result["fallback_used"])


if __name__ == "__main__":
    unittest.main()
