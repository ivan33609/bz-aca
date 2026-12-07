# Copyright (c) 2026 Carlonoscopen, LLC. All rights reserved.
"""
Test Suite: ACA GPU Tier

Validates GPU execution tier when hardware is present.
All tests skip gracefully (not fail) when no GPU is detected.

Invariant #4: CPU is the baseline. GPU is optional and
environment-dependent.
"""

import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from extensions.aca import aca_local_server as server
from extensions.aca.aca_client import ACAClient


@unittest.skipUnless(server._GPU_AVAILABLE, "No GPU detected — skipping GPU tier tests")
class TestACAGPU(unittest.TestCase):
    """GPU tier tests — run only when GPU hardware is present."""

    def test_gpu_vector_similarity_numerical_equivalence(self):
        query = np.random.randn(128).astype(np.float64)
        corpus = np.random.randn(500, 128).astype(np.float64)

        cpu_client = ACAClient(mode="cpu")
        gpu_client = ACAClient(mode="gpu")

        cpu_r = cpu_client.vector_similarity_batch(query, corpus, top_k=10)
        gpu_r = gpu_client.vector_similarity_batch(query, corpus, top_k=10)

        self.assertEqual(gpu_r["mode"], "gpu")
        self.assertEqual(
            cpu_r["data"]["indices"], gpu_r["data"]["indices"]
        )
        np.testing.assert_allclose(
            cpu_r["data"]["scores"], gpu_r["data"]["scores"], atol=1e-6
        )

    def test_gpu_matmul_numerical_equivalence(self):
        a = np.random.randn(256, 256).astype(np.float64)
        b = np.random.randn(256, 256).astype(np.float64)

        cpu_client = ACAClient(mode="cpu")
        gpu_client = ACAClient(mode="gpu")

        cpu_r = cpu_client.dense_matrix_multiply(a, b)
        gpu_r = gpu_client.dense_matrix_multiply(a, b)

        self.assertEqual(gpu_r["mode"], "gpu")
        np.testing.assert_allclose(cpu_r["data"], gpu_r["data"], atol=1e-6)

    def test_gpu_contract_shape(self):
        query = np.random.randn(64).astype(np.float64)
        corpus = np.random.randn(100, 64).astype(np.float64)

        gpu_client = ACAClient(mode="gpu")
        result = gpu_client.vector_similarity_batch(query, corpus, top_k=5)

        required = {"status", "data", "mode", "latency_ms", "fallback_used"}
        self.assertTrue(required.issubset(set(result.keys())))


class TestACAGPUDetection(unittest.TestCase):
    """GPU detection tests — always run."""

    def test_available_mode_returns_valid_tier(self):
        mode = server.available_mode()
        self.assertIn(mode, ("cpu", "gpu"))

    def test_gpu_flag_is_boolean(self):
        self.assertIsInstance(server._GPU_AVAILABLE, bool)


if __name__ == "__main__":
    unittest.main()
