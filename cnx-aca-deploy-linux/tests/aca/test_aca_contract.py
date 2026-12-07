# Copyright (c) 2026 Carlonoscopen, LLC. All rights reserved.
"""
Test Suite: ACA Caller Contract

Validates that the frozen caller contract (result, mode) is
satisfied by both modes and that the interface is stable.

Invariant #11: Caller contract (result, mode) is frozen.
Invariant #12: Behavior must not diverge between modes.
"""

import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from extensions.aca.hre_aca_adapter import HREACAAdapter
from aca_standalone.aca_standalone_entry import ACAStandalone


REQUIRED_KEYS = {"status", "data", "mode", "latency_ms", "fallback_used"}


class TestACAContract(unittest.TestCase):
    """Contract symmetry and freeze tests."""

    def setUp(self):
        self.adapter = HREACAAdapter()
        self.standalone = ACAStandalone()
        self.query = np.random.randn(64).astype(np.float64)
        self.corpus = np.random.randn(200, 64).astype(np.float64)

    # --- Contract shape ---

    def test_integrated_vector_contract(self):
        result = self.adapter.vector_similarity_batch(
            self.query, self.corpus, top_k=5
        )
        self.assertTrue(REQUIRED_KEYS.issubset(set(result.keys())))

    def test_standalone_vector_contract(self):
        result = self.standalone.vector_similarity_batch(
            self.query, self.corpus, top_k=5
        )
        self.assertTrue(REQUIRED_KEYS.issubset(set(result.keys())))

    def test_integrated_matmul_contract(self):
        a = np.random.randn(32, 32)
        b = np.random.randn(32, 32)
        result = self.adapter.dense_matrix_multiply(a, b)
        self.assertTrue(REQUIRED_KEYS.issubset(set(result.keys())))

    def test_standalone_matmul_contract(self):
        a = np.random.randn(32, 32)
        b = np.random.randn(32, 32)
        result = self.standalone.dense_matrix_multiply(a, b)
        self.assertTrue(REQUIRED_KEYS.issubset(set(result.keys())))

    # --- Behavioral symmetry ---

    def test_vector_results_match_between_modes(self):
        """Same input → same output in both modes."""
        r_int = self.adapter.vector_similarity_batch(
            self.query, self.corpus, top_k=5
        )
        r_std = self.standalone.vector_similarity_batch(
            self.query, self.corpus, top_k=5
        )
        self.assertEqual(r_int["status"], r_std["status"])
        self.assertEqual(r_int["data"]["indices"], r_std["data"]["indices"])
        np.testing.assert_allclose(
            r_int["data"]["scores"], r_std["data"]["scores"], atol=1e-10
        )

    def test_matmul_results_match_between_modes(self):
        a = np.random.randn(64, 64).astype(np.float64)
        b = np.random.randn(64, 64).astype(np.float64)
        r_int = self.adapter.dense_matrix_multiply(a, b)
        r_std = self.standalone.dense_matrix_multiply(a, b)
        self.assertEqual(r_int["status"], r_std["status"])
        np.testing.assert_allclose(r_int["data"], r_std["data"], atol=1e-10)

    # --- Unavailable contract shape ---

    def test_unavailable_contract_integrated(self):
        self.adapter._preflight_passed = False
        result = self.adapter.vector_similarity_batch(
            self.query, self.corpus, top_k=5
        )
        self.assertEqual(result["status"], "unavailable")
        self.assertIsNone(result["data"])
        self.assertIn("reason", result)

    def test_unavailable_contract_standalone(self):
        self.standalone._preflight_passed = False
        result = self.standalone.vector_similarity_batch(
            self.query, self.corpus, top_k=5
        )
        self.assertEqual(result["status"], "unavailable")
        self.assertIsNone(result["data"])
        self.assertIn("reason", result)

    # --- Status values bounded ---

    def test_status_values_are_bounded(self):
        """Status must be one of the known values."""
        allowed = {"success", "unavailable", "partial"}
        r = self.adapter.vector_similarity_batch(
            self.query, self.corpus, top_k=5
        )
        self.assertIn(r["status"], allowed)

    # --- Mode values bounded ---

    def test_mode_values_are_bounded(self):
        """Mode must be one of the known tiers."""
        allowed = {"cpu", "gpu", "mesh", "none"}
        r = self.adapter.vector_similarity_batch(
            self.query, self.corpus, top_k=5
        )
        self.assertIn(r["mode"], allowed)


if __name__ == "__main__":
    unittest.main()
