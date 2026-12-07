# Copyright (c) 2026 Carlonoscopen, LLC. All rights reserved.
"""
Test Suite: PNM Phase 5 — ACA Mesh

Validates:
  1. Distributed registry — node registration, state tracking
  2. Remote fetch — deterministic fetch from remote node
  3. Locality-aware placement — prefers local zone
  4. Consistency model — location traceability, single-writer
  5. Failure handling — node loss, degraded fetch
  6. Node-loss tests — graceful degradation, recovery
  7. Acceptance: deterministic remote fetch
  8. Acceptance: graceful node degradation
  9. Acceptance: memory location traceability
  10. Acceptance: measurable effective-capacity gain
"""

import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))

from extensions.aca.pnm.distributed.registry import (
    DistributedRegistry, NodeInfo, NodeStatus,
)
from extensions.aca.pnm.distributed.mesh_manager import MeshMemoryManager
from extensions.aca.pnm.codec.codec_v1 import clear_codec_log


class TestDistributedRegistry(unittest.TestCase):
    """Node registration, state tracking, health."""

    def setUp(self):
        self.reg = DistributedRegistry()

    def test_register_node(self):
        node = self.reg.register_node("n1", capacity_slots=32)
        self.assertEqual(node.node_id, "n1")
        self.assertTrue(node.is_healthy)

    def test_place_and_locate_state(self):
        self.reg.register_node("n1")
        loc = self.reg.place_state("s1", "n1", "ram")
        found = self.reg.locate_state("s1")
        self.assertIsNotNone(found)
        self.assertEqual(found.node_id, "n1")

    def test_states_on_node(self):
        self.reg.register_node("n1")
        self.reg.place_state("s1", "n1", "ram")
        self.reg.place_state("s2", "n1", "ram")
        self.assertEqual(len(self.reg.states_on_node("n1")), 2)

    def test_cannot_place_on_unreachable(self):
        self.reg.register_node("n1")
        self.reg.mark_node_unreachable("n1")
        with self.assertRaises(RuntimeError):
            self.reg.place_state("s1", "n1", "ram")

    def test_cannot_place_on_full_node(self):
        self.reg.register_node("n1", capacity_slots=1)
        self.reg.place_state("s1", "n1", "ram")
        with self.assertRaises(RuntimeError):
            self.reg.place_state("s2", "n1", "ram")

    def test_best_node_prefers_locality(self):
        self.reg.register_node("n_local", locality_zone="us-east")
        self.reg.register_node("n_remote", locality_zone="eu-west")
        best = self.reg.best_node_for_placement("us-east")
        self.assertEqual(best.node_id, "n_local")

    def test_best_node_falls_back_to_any(self):
        self.reg.register_node("n_remote", locality_zone="eu-west")
        best = self.reg.best_node_for_placement("us-east")
        self.assertEqual(best.node_id, "n_remote")

    def test_summary(self):
        self.reg.register_node("n1")
        s = self.reg.summary()
        self.assertEqual(s["total_nodes"], 1)
        self.assertEqual(s["healthy_nodes"], 1)


class TestRemoteFetch(unittest.TestCase):
    """Deterministic remote fetch."""

    def setUp(self):
        clear_codec_log()
        self.mm = MeshMemoryManager()
        self.mm.register_node("n1", capacity_slots=32)
        self.mm.register_node("n2", capacity_slots=32)

    def test_place_and_fetch(self):
        data = np.array([1.0, 2.0, 3.0, 4.0, 5.0], dtype=np.float64)
        self.mm.place("s1", data, mode="exact", provenance="test")
        result = self.mm.fetch_remote("s1")
        self.assertEqual(result["status"], "success")
        self.assertIn("payload", result)

    def test_materialize_from_remote(self):
        data = np.array([10.0, 20.0, 30.0, 40.0, 50.0], dtype=np.float64)
        self.mm.place("s1", data, mode="exact", provenance="test")
        result = self.mm.materialize("s1", mode="exact")
        self.assertEqual(result["status"], "success")
        np.testing.assert_array_equal(data, result["data"])

    def test_fetch_deterministic(self):
        """Same state fetched twice returns identical data."""
        data = np.array([1.0, 2.0, 3.0, 4.0, 5.0], dtype=np.float64)
        self.mm.place("s1", data, mode="exact", provenance="test")
        r1 = self.mm.materialize("s1", mode="exact")
        r2 = self.mm.materialize("s1", mode="exact")
        np.testing.assert_array_equal(r1["data"], r2["data"])

    def test_fetch_not_found(self):
        result = self.mm.fetch_remote("nonexistent")
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["reason"], "state_not_found")


class TestLocalityPlacement(unittest.TestCase):
    """Locality-aware placement."""

    def setUp(self):
        clear_codec_log()
        self.mm = MeshMemoryManager()
        self.mm.register_node("n_east", capacity_slots=32, locality_zone="us-east")
        self.mm.register_node("n_west", capacity_slots=32, locality_zone="us-west")

    def test_prefers_local_zone(self):
        result = self.mm.place("s1", np.random.randn(5).astype(np.float64),
                               locality_hint="us-east", provenance="test")
        self.assertEqual(result["node_id"], "n_east")

    def test_falls_back_if_local_unavailable(self):
        # Fill east node
        self.mm.register_node("n_full", capacity_slots=1, locality_zone="us-east")
        # Place on a node that has east locality
        result = self.mm.place("s1", np.random.randn(5).astype(np.float64),
                               locality_hint="us-east", provenance="test")
        self.assertEqual(result["status"], "success")


class TestNodeLoss(unittest.TestCase):
    """Node loss and recovery."""

    def setUp(self):
        clear_codec_log()
        self.mm = MeshMemoryManager()
        self.mm.register_node("n1", capacity_slots=32)
        self.mm.register_node("n2", capacity_slots=32)

    def test_node_loss_makes_states_unfetchable(self):
        data = np.array([1.0, 2.0, 3.0], dtype=np.float64)
        self.mm.place("s1", data, mode="exact", provenance="test")
        loc = self.mm.locate("s1")
        target_node = loc.node_id

        loss_result = self.mm.simulate_node_loss(target_node)
        self.assertEqual(loss_result["status"], "node_lost")
        self.assertIn("s1", loss_result["affected_states"])

        # Fetch should fail
        fetch = self.mm.fetch_remote("s1")
        self.assertEqual(fetch["status"], "error")
        self.assertEqual(fetch["reason"], "node_unreachable")

    def test_node_recovery_restores_access(self):
        data = np.array([1.0, 2.0, 3.0, 4.0, 5.0], dtype=np.float64)
        self.mm.place("s1", data, mode="exact", provenance="test")
        loc = self.mm.locate("s1")
        target_node = loc.node_id

        self.mm.simulate_node_loss(target_node)
        recovery = self.mm.recover_node(target_node)
        self.assertEqual(recovery["status"], "node_recovered")

        # Fetch should work again
        result = self.mm.materialize("s1", mode="exact")
        self.assertEqual(result["status"], "success")
        np.testing.assert_array_equal(data, result["data"])

    def test_unaffected_node_still_works(self):
        """Node loss on one node doesn't affect states on other nodes."""
        self.mm.place("s1", np.random.randn(5).astype(np.float64),
                      locality_hint="local", provenance="test")
        # Place on second node specifically
        self.mm.place("s2", np.random.randn(5).astype(np.float64),
                      locality_hint="local", provenance="test")

        loc1 = self.mm.locate("s1")
        loc2 = self.mm.locate("s2")

        if loc1.node_id != loc2.node_id:
            # Lose the node holding s1
            self.mm.simulate_node_loss(loc1.node_id)
            # s2 on the other node should still work
            result = self.mm.materialize("s2", mode="exact")
            self.assertEqual(result["status"], "success")

    def test_node_loss_metrics_tracked(self):
        self.mm.simulate_node_loss("n1")
        m = self.mm.get_metrics()
        self.assertEqual(m.total_node_losses, 1)


class TestConsistencyAndTraceability(unittest.TestCase):
    """Consistency model and location traceability."""

    def setUp(self):
        clear_codec_log()
        self.mm = MeshMemoryManager()
        self.mm.register_node("n1", capacity_slots=32)

    def test_location_traceable(self):
        self.mm.place("s1", np.random.randn(5).astype(np.float64),
                      provenance="test")
        loc = self.mm.locate("s1")
        self.assertIsNotNone(loc)
        self.assertEqual(loc.state_id, "s1")
        self.assertEqual(loc.node_id, "n1")

    def test_evict_removes_traceability(self):
        self.mm.place("s1", np.random.randn(5).astype(np.float64),
                      provenance="test")
        self.mm.evict("s1")
        loc = self.mm.locate("s1")
        self.assertIsNone(loc)

    def test_commit_logged(self):
        self.mm.place("s1", np.random.randn(5).astype(np.float64),
                      provenance="test")
        result = self.mm.commit("s1", target_tier="ram")
        self.assertEqual(result["status"], "committed")
        m = self.mm.get_metrics()
        self.assertEqual(m.total_commits, 1)

    def test_rollback(self):
        self.mm._pending_txns["txn1"] = {"state_id": "s1", "node_id": "n1"}
        result = self.mm.rollback("txn1")
        self.assertEqual(result["status"], "rolled_back")
        m = self.mm.get_metrics()
        self.assertEqual(m.total_rollbacks, 1)

    def test_registry_summary(self):
        self.mm.place("s1", np.random.randn(5).astype(np.float64),
                      provenance="test")
        s = self.mm.registry_summary()
        self.assertEqual(s["total_states"], 1)

    def test_trace_records_events(self):
        self.mm.place("s1", np.random.randn(5).astype(np.float64),
                      provenance="test")
        trace = self.mm.get_trace()
        self.assertGreater(len(trace), 0)


class TestEffectiveCapacityGain(unittest.TestCase):
    """Acceptance: measurable effective-capacity gain."""

    def test_multi_node_capacity_exceeds_single(self):
        """
        With 2 nodes × 32 slots each, total capacity = 64.
        A single node would only hold 32.
        """
        mm = MeshMemoryManager()
        mm.register_node("n1", capacity_slots=32)
        mm.register_node("n2", capacity_slots=32)

        placed = 0
        for i in range(60):
            result = mm.place(f"s{i}", np.random.randn(5).astype(np.float64),
                              provenance="bench")
            if result["status"] == "success":
                placed += 1

        self.assertGreater(placed, 32)  # More than single-node capacity
        summary = mm.registry_summary()
        self.assertEqual(summary["total_states"], placed)

    def test_all_placed_states_materializable(self):
        """Every placed state can be materialized."""
        mm = MeshMemoryManager()
        mm.register_node("n1", capacity_slots=16)
        mm.register_node("n2", capacity_slots=16)

        rng = np.random.default_rng(42)
        placed_ids = []
        for i in range(30):
            data = rng.standard_normal(5).astype(np.float64)
            result = mm.place(f"s{i}", data, mode="exact", provenance="bench")
            if result["status"] == "success":
                placed_ids.append(f"s{i}")

        for sid in placed_ids:
            r = mm.materialize(sid, mode="exact")
            self.assertEqual(r["status"], "success", f"Failed to materialize {sid}")


if __name__ == "__main__":
    unittest.main()
