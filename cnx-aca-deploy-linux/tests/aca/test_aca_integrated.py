# Copyright (c) 2026 Carlonoscopen, LLC. All rights reserved.
"""
Test Suite: ACA CNX-Integrated Mode

Validates the adapter-mediated path:
  CNX consumer → hre_aca_adapter → aca_client → aca_local_server

Covers: preflight, compute, fallback, logging.
"""

import os
import sys
import unittest

import numpy as np

# Ensure fork root is importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from extensions.aca.hre_aca_adapter import HREACAAdapter


class TestACAIntegrated(unittest.TestCase):
    """CNX-integrated mode tests via HREACAAdapter."""

    def setUp(self):
        self.adapter = HREACAAdapter()
        self.query = np.random.randn(64).astype(np.float64)
        self.corpus = np.random.randn(200, 64).astype(np.float64)

    # --- Preflight ---

    def test_preflight_passes(self):
        result = self.adapter.preflight()
        self.assertTrue(result["passed"])
        self.assertIsInstance(result["checks"], list)
        self.assertEqual(len(result["errors"]), 0)

    # --- Vector similarity ---

    def test_vector_similarity_success(self):
        result = self.adapter.vector_similarity_batch(
            self.query, self.corpus, top_k=5
        )
        self.assertEqual(result["status"], "success")
        self.assertIn(result["mode"], ("cpu", "gpu"))
        self.assertIsNotNone(result["data"])
        self.assertEqual(len(result["data"]["indices"]), 5)

    def test_vector_similarity_contract_shape(self):
        result = self.adapter.vector_similarity_batch(
            self.query, self.corpus, top_k=3
        )
        required = {"status", "data", "mode", "latency_ms", "fallback_used"}
        self.assertTrue(required.issubset(set(result.keys())))

    def test_vector_similarity_deterministic(self):
        r1 = self.adapter.vector_similarity_batch(
            self.query, self.corpus, top_k=5
        )
        r2 = self.adapter.vector_similarity_batch(
            self.query, self.corpus, top_k=5
        )
        self.assertEqual(r1["data"]["indices"], r2["data"]["indices"])
        np.testing.assert_allclose(
            r1["data"]["scores"], r2["data"]["scores"], atol=1e-10
        )

    # --- Matrix multiplication ---

    def test_matmul_success(self):
        a = np.random.randn(64, 64).astype(np.float64)
        b = np.random.randn(64, 64).astype(np.float64)
        result = self.adapter.dense_matrix_multiply(a, b)
        self.assertEqual(result["status"], "success")
        expected = np.matmul(a, b)
        np.testing.assert_allclose(result["data"], expected, atol=1e-10)

    def test_matmul_contract_shape(self):
        a = np.random.randn(32, 32)
        b = np.random.randn(32, 32)
        result = self.adapter.dense_matrix_multiply(a, b)
        required = {"status", "data", "mode", "latency_ms", "fallback_used"}
        self.assertTrue(required.issubset(set(result.keys())))

    # --- Health ---

    def test_health(self):
        h = self.adapter.health()
        self.assertTrue(h["available"])
        self.assertIn(h["mode"], ("cpu", "gpu"))

    # --- Unavailable fallback ---

    def test_unavailable_when_preflight_fails(self):
        self.adapter._preflight_passed = False
        result = self.adapter.vector_similarity_batch(
            self.query, self.corpus, top_k=5
        )
        self.assertEqual(result["status"], "unavailable")
        self.assertIsNone(result["data"])


if __name__ == "__main__":
    unittest.main()
