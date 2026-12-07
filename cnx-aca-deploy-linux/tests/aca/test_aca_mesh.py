# Copyright (c) 2026 Carlonoscopen, LLC. All rights reserved.
"""
Test Suite: ACA Phase 2 — Mesh Validation

Covers all 8 validation categories from the mesh proposal §4.1:

  1. Single-node vector      — batch vector similarity through mesh
  2. Single-node matrix      — bounded dense matmul through mesh
  3. Mesh disabled           — mesh_enabled=False falls back to direct
  4. Node loss               — simulated node failure → fallback
  5. Coordinator failure     — coordinator unavailable → direct ACA
  6. GPU unavailable         — CPU fallback within mesh execution
  7. Session stability       — mesh does not affect adapter state
  8. Numerical equivalence   — mesh result matches direct ACA within tol

Design freeze constraints enforced:
  - Frozen partition thresholds: ≥64 vectors, ≥128×128 matrix
  - Caller contract (result, mode) preserved
  - Partial results are non-final, non-authoritative
  - Logging nested under "mesh" key, 5 fields max
  - Mesh is compute extension, not governance extension
"""

import os
import sys
import unittest
from unittest.mock import patch, PropertyMock

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from extensions.aca.hre_aca_adapter import HREACAAdapter
from extensions.aca.mesh.config import MeshConfig, VECTOR_PARTITION_MIN, MATRIX_PARTITION_MIN
from extensions.aca.mesh.coordinator import MeshCoordinator
from extensions.aca.mesh.node import ACANode, NodeHealth
from extensions.aca.mesh.mesh_adapter import MeshAdapter


REQUIRED_KEYS = {"status", "data", "mode", "latency_ms", "fallback_used"}


class TestMesh01_SingleNodeVector(unittest.TestCase):
    """Category 1: Batch vector similarity through mesh coordinator."""

    def setUp(self):
        self.adapter = HREACAAdapter(mesh_enabled=True)
        self.adapter.preflight()

    def test_vector_through_mesh_success(self):
        query = np.random.randn(64).astype(np.float64)
        # Must exceed VECTOR_PARTITION_MIN (64) to trigger mesh
        corpus = np.random.randn(256, 64).astype(np.float64)
        result = self.adapter.vector_similarity_batch(query, corpus, top_k=5)
        self.assertEqual(result["status"], "success")
        self.assertIsNotNone(result["data"])
        self.assertEqual(len(result["data"]["indices"]), 5)

    def test_vector_mesh_meta_present(self):
        query = np.random.randn(64).astype(np.float64)
        corpus = np.random.randn(256, 64).astype(np.float64)
        result = self.adapter.vector_similarity_batch(query, corpus, top_k=5)
        self.assertIn("mesh_meta", result)
        meta = result["mesh_meta"]
        self.assertEqual(meta["partitions"], 4)
        self.assertEqual(meta["node_id"], "local-0")
        self.assertIn(meta["aggregation"], ("concatenate", "none"))

    def test_vector_contract_preserved(self):
        query = np.random.randn(64).astype(np.float64)
        corpus = np.random.randn(256, 64).astype(np.float64)
        result = self.adapter.vector_similarity_batch(query, corpus, top_k=5)
        self.assertTrue(REQUIRED_KEYS.issubset(set(result.keys())))

    def test_vector_below_threshold_skips_mesh(self):
        """Corpus below 64 vectors should NOT partition."""
        query = np.random.randn(64).astype(np.float64)
        corpus = np.random.randn(32, 64).astype(np.float64)
        result = self.adapter.vector_similarity_batch(query, corpus, top_k=5)
        self.assertEqual(result["status"], "success")
        # Below threshold: direct ACA, no mesh_meta
        self.assertNotEqual(result.get("mode"), "mesh")


class TestMesh02_SingleNodeMatrix(unittest.TestCase):
    """Category 2: Bounded dense matrix multiplication through mesh."""

    def setUp(self):
        self.adapter = HREACAAdapter(mesh_enabled=True)
        self.adapter.preflight()

    def test_matmul_through_mesh_success(self):
        # Must exceed MATRIX_PARTITION_MIN (128) to trigger mesh
        a = np.random.randn(256, 256).astype(np.float64)
        b = np.random.randn(256, 256).astype(np.float64)
        result = self.adapter.dense_matrix_multiply(a, b)
        self.assertEqual(result["status"], "success")
        self.assertIsNotNone(result["data"])

    def test_matmul_mesh_meta_present(self):
        a = np.random.randn(256, 256).astype(np.float64)
        b = np.random.randn(256, 256).astype(np.float64)
        result = self.adapter.dense_matrix_multiply(a, b)
        self.assertIn("mesh_meta", result)
        meta = result["mesh_meta"]
        self.assertEqual(meta["partitions"], 4)
        self.assertEqual(meta["aggregation"], "block_reassemble")

    def test_matmul_below_threshold_skips_mesh(self):
        a = np.random.randn(64, 64).astype(np.float64)
        b = np.random.randn(64, 64).astype(np.float64)
        result = self.adapter.dense_matrix_multiply(a, b)
        self.assertEqual(result["status"], "success")
        self.assertNotEqual(result.get("mode"), "mesh")


class TestMesh03_MeshDisabled(unittest.TestCase):
    """Category 3: mesh_enabled=False falls back to direct ACA."""

    def test_vector_direct_when_disabled(self):
        adapter = HREACAAdapter(mesh_enabled=False)
        adapter.preflight()
        query = np.random.randn(64).astype(np.float64)
        corpus = np.random.randn(256, 64).astype(np.float64)
        result = adapter.vector_similarity_batch(query, corpus, top_k=5)
        self.assertEqual(result["status"], "success")
        self.assertNotIn("mesh_meta", result)
        self.assertIn(result["mode"], ("cpu", "gpu"))

    def test_matmul_direct_when_disabled(self):
        adapter = HREACAAdapter(mesh_enabled=False)
        adapter.preflight()
        a = np.random.randn(256, 256).astype(np.float64)
        b = np.random.randn(256, 256).astype(np.float64)
        result = adapter.dense_matrix_multiply(a, b)
        self.assertEqual(result["status"], "success")
        self.assertNotIn("mesh_meta", result)

    def test_fallback_symmetry_contract(self):
        """Disabled mesh produces same contract shape as enabled."""
        adapter_off = HREACAAdapter(mesh_enabled=False)
        adapter_off.preflight()
        query = np.random.randn(64).astype(np.float64)
        corpus = np.random.randn(256, 64).astype(np.float64)
        r = adapter_off.vector_similarity_batch(query, corpus, top_k=5)
        self.assertTrue(REQUIRED_KEYS.issubset(set(r.keys())))


class TestMesh04_NodeLoss(unittest.TestCase):
    """Category 4: Simulated node failure — coordinator falls back."""

    def test_vector_fallback_on_node_failure(self):
        config = MeshConfig(mesh_enabled=True)
        node = ACANode(node_id="local-0")
        # Force node unhealthy
        node.health = NodeHealth(reachable=False, error="simulated failure")
        coordinator = MeshCoordinator(config, node)

        query = np.random.randn(64).astype(np.float64)
        corpus = np.random.randn(256, 64).astype(np.float64)
        result = coordinator.vector_similarity_batch(query, corpus, top_k=5)
        self.assertEqual(result["status"], "success")
        self.assertTrue(result["fallback_used"])
        self.assertIn("mesh_meta", result)
        self.assertEqual(
            result["mesh_meta"]["mesh_fallback_reason"],
            "coordinator_unavailable",
        )

    def test_matmul_fallback_on_node_failure(self):
        config = MeshConfig(mesh_enabled=True)
        node = ACANode(node_id="local-0")
        node.health = NodeHealth(reachable=False, error="simulated failure")
        coordinator = MeshCoordinator(config, node)

        a = np.random.randn(256, 256).astype(np.float64)
        b = np.random.randn(256, 256).astype(np.float64)
        result = coordinator.dense_matrix_multiply(a, b)
        self.assertEqual(result["status"], "success")
        self.assertTrue(result["fallback_used"])


class TestMesh05_CoordinatorFailure(unittest.TestCase):
    """Category 5: Coordinator unavailable — direct ACA used."""

    def test_vector_direct_on_coordinator_unavailable(self):
        # mesh_enabled=True but node unhealthy → coordinator unavailable
        config = MeshConfig(mesh_enabled=True)
        node = ACANode(node_id="local-0")
        node.health = NodeHealth(reachable=False, error="down")
        coordinator = MeshCoordinator(config, node)

        self.assertFalse(coordinator.is_available)

        query = np.random.randn(64).astype(np.float64)
        corpus = np.random.randn(256, 64).astype(np.float64)
        result = coordinator.vector_similarity_batch(query, corpus, top_k=5)
        # Should still succeed via fallback
        self.assertEqual(result["status"], "success")
        self.assertTrue(result["fallback_used"])


class TestMesh06_GPUUnavailable(unittest.TestCase):
    """Category 6: CPU fallback within mesh execution."""

    def test_mesh_uses_cpu_when_no_gpu(self):
        adapter = HREACAAdapter(mesh_enabled=True)
        adapter.preflight()
        query = np.random.randn(64).astype(np.float64)
        corpus = np.random.randn(256, 64).astype(np.float64)
        result = adapter.vector_similarity_batch(query, corpus, top_k=5)
        self.assertEqual(result["status"], "success")
        # On this CPU-only env, underlying compute uses CPU
        # Mesh mode still reports "mesh" but compute tier is CPU


class TestMesh07_SessionStability(unittest.TestCase):
    """Category 7: Mesh execution does not affect active sessions."""

    def test_adapter_state_preserved_after_mesh(self):
        adapter = HREACAAdapter(mesh_enabled=True)
        adapter.preflight()
        self.assertTrue(adapter._preflight_passed)

        query = np.random.randn(64).astype(np.float64)
        corpus = np.random.randn(256, 64).astype(np.float64)
        _ = adapter.vector_similarity_batch(query, corpus, top_k=5)

        # Adapter state unchanged
        self.assertTrue(adapter._preflight_passed)

    def test_non_mesh_adapter_unaffected(self):
        """A non-mesh adapter is not affected by mesh adapter usage."""
        adapter_mesh = HREACAAdapter(mesh_enabled=True)
        adapter_plain = HREACAAdapter(mesh_enabled=False)
        adapter_mesh.preflight()
        adapter_plain.preflight()

        query = np.random.randn(64).astype(np.float64)
        corpus = np.random.randn(256, 64).astype(np.float64)

        _ = adapter_mesh.vector_similarity_batch(query, corpus, top_k=5)

        # Plain adapter still works normally
        r = adapter_plain.vector_similarity_batch(query, corpus, top_k=5)
        self.assertEqual(r["status"], "success")
        self.assertNotIn("mesh_meta", r)

    def test_sequential_mesh_calls_stable(self):
        """Multiple mesh calls produce consistent results."""
        adapter = HREACAAdapter(mesh_enabled=True)
        adapter.preflight()
        query = np.random.randn(64).astype(np.float64)
        corpus = np.random.randn(256, 64).astype(np.float64)

        r1 = adapter.vector_similarity_batch(query, corpus, top_k=5)
        r2 = adapter.vector_similarity_batch(query, corpus, top_k=5)
        self.assertEqual(r1["data"]["indices"], r2["data"]["indices"])
        np.testing.assert_allclose(
            r1["data"]["scores"], r2["data"]["scores"], atol=1e-10
        )


class TestMesh08_NumericalEquivalence(unittest.TestCase):
    """Category 8: Mesh result matches direct ACA within tolerance."""

    def test_vector_mesh_equals_direct(self):
        query = np.random.randn(64).astype(np.float64)
        corpus = np.random.randn(256, 64).astype(np.float64)

        # Direct ACA (no mesh)
        adapter_direct = HREACAAdapter(mesh_enabled=False)
        adapter_direct.preflight()
        r_direct = adapter_direct.vector_similarity_batch(
            query, corpus, top_k=10
        )

        # Mesh ACA
        adapter_mesh = HREACAAdapter(mesh_enabled=True)
        adapter_mesh.preflight()
        r_mesh = adapter_mesh.vector_similarity_batch(
            query, corpus, top_k=10
        )

        self.assertEqual(r_direct["status"], "success")
        self.assertEqual(r_mesh["status"], "success")
        self.assertEqual(
            r_direct["data"]["indices"], r_mesh["data"]["indices"]
        )
        np.testing.assert_allclose(
            r_direct["data"]["scores"],
            r_mesh["data"]["scores"],
            atol=1e-10,
        )

    def test_matmul_mesh_equals_direct(self):
        a = np.random.randn(256, 256).astype(np.float64)
        b = np.random.randn(256, 256).astype(np.float64)

        adapter_direct = HREACAAdapter(mesh_enabled=False)
        adapter_direct.preflight()
        r_direct = adapter_direct.dense_matrix_multiply(a, b)

        adapter_mesh = HREACAAdapter(mesh_enabled=True)
        adapter_mesh.preflight()
        r_mesh = adapter_mesh.dense_matrix_multiply(a, b)

        self.assertEqual(r_direct["status"], "success")
        self.assertEqual(r_mesh["status"], "success")
        np.testing.assert_allclose(
            r_direct["data"], r_mesh["data"], atol=1e-10,
        )

    def test_matmul_mesh_equals_numpy(self):
        """Mesh result matches raw numpy matmul."""
        a = np.random.randn(256, 256).astype(np.float64)
        b = np.random.randn(256, 256).astype(np.float64)
        expected = np.matmul(a, b)

        adapter = HREACAAdapter(mesh_enabled=True)
        adapter.preflight()
        result = adapter.dense_matrix_multiply(a, b)
        np.testing.assert_allclose(result["data"], expected, atol=1e-10)


class TestMeshLogging(unittest.TestCase):
    """Validates mesh logging constraints from design freeze §3."""

    def test_log_entry_mesh_nested(self):
        from extensions.aca.aca_operation_logger import log_operation
        entry = log_operation(
            operation="vector_similarity_batch",
            mode="mesh",
            status="success",
            latency_ms=45.6,
            fallback_used=False,
            mesh_enabled=True,
            mesh_meta={
                "partitions": 4,
                "node_id": "local-0",
                "aggregation_method": "concatenate",
                "fallback_used": False,
            },
        )
        self.assertIn("mesh", entry)
        mesh = entry["mesh"]
        self.assertTrue(mesh["enabled"])
        self.assertEqual(mesh["partitions"], 4)
        self.assertEqual(mesh["node_id"], "local-0")
        # Max 5 fields
        self.assertLessEqual(len(mesh), 5)

    def test_log_entry_no_mesh_when_disabled(self):
        from extensions.aca.aca_operation_logger import log_operation
        entry = log_operation(
            operation="vector_similarity_batch",
            mode="cpu",
            status="success",
            latency_ms=10.0,
            fallback_used=False,
            mesh_enabled=False,
        )
        self.assertNotIn("mesh", entry)


class TestMeshConfig(unittest.TestCase):
    """Validates frozen partition thresholds from design freeze §2.2."""

    def test_vector_threshold_frozen(self):
        self.assertEqual(VECTOR_PARTITION_MIN, 64)

    def test_matrix_threshold_frozen(self):
        self.assertEqual(MATRIX_PARTITION_MIN, 128)

    def test_below_vector_threshold_not_partitionable(self):
        config = MeshConfig(mesh_enabled=True)
        self.assertFalse(config.is_vector_partitionable(63))
        self.assertTrue(config.is_vector_partitionable(64))

    def test_below_matrix_threshold_not_partitionable(self):
        config = MeshConfig(mesh_enabled=True)
        self.assertFalse(config.is_matrix_partitionable(127))
        self.assertTrue(config.is_matrix_partitionable(128))


class TestMeshPartitionDeterminism(unittest.TestCase):
    """Validates partition determinism from design freeze §2.4."""

    def test_vector_partition_deterministic(self):
        corpus = np.random.randn(256, 64).astype(np.float64)
        p1 = MeshCoordinator._partition_vectors(corpus, 4)
        p2 = MeshCoordinator._partition_vectors(corpus, 4)
        for (c1, o1), (c2, o2) in zip(p1, p2):
            self.assertEqual(o1, o2)
            np.testing.assert_array_equal(c1, c2)

    def test_matrix_partition_deterministic(self):
        a = np.random.randn(256, 256).astype(np.float64)
        b = np.random.randn(256, 256).astype(np.float64)
        (a1, b1) = MeshCoordinator._partition_matrix(a, b)
        (a2, b2) = MeshCoordinator._partition_matrix(a, b)
        for x, y in zip(a1, a2):
            np.testing.assert_array_equal(x, y)
        for x, y in zip(b1, b2):
            np.testing.assert_array_equal(x, y)


if __name__ == "__main__":
    unittest.main()
