# Copyright (c) 2026 Carlonoscopen, LLC. All rights reserved.
"""
Test Suite: PNM Phase 4 — SSD Cold-Tier

Validates:
  1. SSD cold store — states survive RAM eviction
  2. Cold-state indexing — states findable in SSD tier
  3. Eviction policy — VRAM → RAM → SSD → drop chain
  4. Prefetch from cold — SSD → VRAM recovery
  5. Recovery tests — cold state materializes correctly
  6. Latency impact — cold recovery works but is observable
  7. Acceptance: SSD never required for hot inner loop
  8. Acceptance: cold-state recovery works
  9. Acceptance: SSD policy measurable and bounded
  10. Acceptance: no silent dependency on SSD for correctness
"""

import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))

from extensions.aca.pnm.runtime.tier_model import Tier, RuntimeConfig
from extensions.aca.pnm.runtime.engine import PNMRuntime
from extensions.aca.pnm.codec.codec_v1 import clear_codec_log


def make_ssd_runtime(vram=2, ram=4, ssd=16):
    """Create a runtime with SSD enabled and small tiers for testing."""
    return PNMRuntime(RuntimeConfig(
        vram_slots=vram, ram_slots=ram, ssd_slots=ssd, ssd_enabled=True
    ))


class TestSSDColdStore(unittest.TestCase):
    """States survive RAM eviction by demoting to SSD."""

    def setUp(self):
        clear_codec_log()
        self.rt = make_ssd_runtime(vram=2, ram=4, ssd=16)

    def test_state_demotes_to_ssd(self):
        """When VRAM and RAM are full, new states go to SSD."""
        for i in range(10):
            self.rt.place(f"s{i}", np.random.randn(5).astype(np.float64),
                          mode="exact", provenance="test")
        status = self.rt.tier_status()
        self.assertIn("ssd", status)
        self.assertGreater(status["ssd"]["used"], 0)

    def test_evicted_from_ram_preserved_in_ssd(self):
        """States evicted from RAM land in SSD, not dropped."""
        for i in range(10):
            self.rt.place(f"s{i}", np.random.randn(5).astype(np.float64),
                          mode="exact", provenance="test")
        # Total stored should equal 10 (nothing dropped with ssd=16)
        self.assertEqual(self.rt.tier_status()["total_stored"], 10)

    def test_without_ssd_states_are_dropped(self):
        """Without SSD, RAM eviction drops states from store."""
        rt_no_ssd = PNMRuntime(RuntimeConfig(vram_slots=2, ram_slots=4, ssd_enabled=False))
        for i in range(10):
            rt_no_ssd.place(f"s{i}", np.random.randn(5).astype(np.float64),
                            mode="exact", provenance="test")
        # Some states should have been dropped
        self.assertLess(rt_no_ssd.tier_status()["total_stored"], 10)


class TestColdStateIndexing(unittest.TestCase):
    """States in SSD are findable and trackable."""

    def setUp(self):
        clear_codec_log()
        self.rt = make_ssd_runtime(vram=2, ram=2, ssd=8)

    def test_ssd_tier_status_reported(self):
        for i in range(6):
            self.rt.place(f"s{i}", np.random.randn(5).astype(np.float64),
                          mode="exact", provenance="test")
        status = self.rt.tier_status()
        self.assertIn("ssd", status)
        self.assertIn("used", status["ssd"])
        self.assertIn("capacity", status["ssd"])

    def test_ssd_capacity_bounded(self):
        self.rt = make_ssd_runtime(vram=2, ram=2, ssd=4)
        for i in range(20):
            self.rt.place(f"s{i}", np.random.randn(5).astype(np.float64),
                          mode="exact", provenance="test")
        status = self.rt.tier_status()
        self.assertLessEqual(status["ssd"]["used"], 4)


class TestEvictionChain(unittest.TestCase):
    """Full eviction chain: VRAM → RAM → SSD → drop."""

    def setUp(self):
        clear_codec_log()
        # Tiny tiers to force full eviction chain
        self.rt = make_ssd_runtime(vram=1, ram=2, ssd=3)

    def test_full_chain_evicts_to_ssd(self):
        for i in range(6):
            self.rt.place(f"s{i}", np.random.randn(5).astype(np.float64),
                          mode="exact", provenance="test")
        status = self.rt.tier_status()
        self.assertEqual(status["vram"]["used"], 1)
        self.assertEqual(status["ram"]["used"], 2)
        self.assertEqual(status["ssd"]["used"], 3)
        # Total = 1+2+3 = 6, all preserved
        self.assertEqual(status["total_stored"], 6)

    def test_beyond_all_tiers_drops_oldest(self):
        for i in range(10):
            self.rt.place(f"s{i}", np.random.randn(5).astype(np.float64),
                          mode="exact", provenance="test")
        # Combined capacity is 1+2+3=6, so 4 states should be dropped
        status = self.rt.tier_status()
        self.assertLessEqual(status["total_stored"], 6)
        m = self.rt.get_metrics()
        self.assertGreater(m.total_evictions, 0)


class TestColdRecovery(unittest.TestCase):
    """Cold-state recovery: materialize from SSD."""

    def setUp(self):
        clear_codec_log()
        self.rt = make_ssd_runtime(vram=2, ram=2, ssd=16)

    def test_materialize_from_ssd(self):
        """State in SSD can be materialized (promoted to VRAM first)."""
        data = np.array([10.0, 20.0, 30.0, 40.0, 50.0], dtype=np.float64)
        self.rt.place("cold_state", data, mode="exact", provenance="test")
        # Fill VRAM and RAM to push cold_state to SSD
        for i in range(6):
            self.rt.place(f"filler{i}", np.random.randn(5).astype(np.float64),
                          mode="exact", provenance="test")

        # cold_state should be in SSD now
        result = self.rt.materialize("cold_state", mode="exact")
        self.assertEqual(result["status"], "success")
        np.testing.assert_array_equal(data, result["data"])

    def test_prefetch_from_ssd(self):
        """Prefetch can recover from SSD tier."""
        self.rt.place("cold", np.random.randn(5).astype(np.float64),
                      mode="exact", provenance="test")
        for i in range(6):
            self.rt.place(f"f{i}", np.random.randn(5).astype(np.float64),
                          mode="exact", provenance="test")

        result = self.rt.prefetch("cold")
        self.assertIn(result["status"], ("promoted_from_cold", "promoted", "already_hot"))

    def test_cold_recovery_preserves_dtype(self):
        data = np.array([1, 2, 3, 4, 5], dtype=np.int32)
        self.rt.place("typed", data, mode="exact", provenance="test")
        for i in range(6):
            self.rt.place(f"f{i}", np.random.randn(5).astype(np.float64),
                          mode="exact", provenance="test")
        result = self.rt.materialize("typed", mode="exact")
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["data"].dtype, np.int32)


class TestAcceptanceSSDNeverHot(unittest.TestCase):
    """Acceptance: SSD never required for hot inner loop."""

    def test_hot_set_still_bounded_in_vram(self):
        """VRAM constraint M_hot ≤ M_VRAM still holds with SSD enabled."""
        rt = make_ssd_runtime(vram=4, ram=8, ssd=32)
        for i in range(50):
            rt.place(f"s{i}", np.random.randn(5).astype(np.float64),
                     mode="exact", provenance="test")
            status = rt.tier_status()
            self.assertLessEqual(
                status["vram"]["used"], status["vram"]["capacity"],
                f"Hot-set violated at step {i}"
            )

    def test_materialize_always_from_vram(self):
        """Materialization always happens from VRAM (promoted first)."""
        rt = make_ssd_runtime(vram=2, ram=2, ssd=8)
        data = np.array([1.0, 2.0, 3.0, 4.0, 5.0], dtype=np.float64)
        rt.place("target", data, mode="exact", provenance="test")
        for i in range(6):
            rt.place(f"f{i}", np.random.randn(5).astype(np.float64),
                     mode="exact", provenance="test")

        result = rt.materialize("target", mode="exact")
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["tier"], "vram")


class TestAcceptanceSSDPolicy(unittest.TestCase):
    """Acceptance: SSD policy measurable and bounded."""

    def test_ssd_evictions_tracked(self):
        rt = make_ssd_runtime(vram=1, ram=2, ssd=3)
        for i in range(15):
            rt.place(f"s{i}", np.random.randn(5).astype(np.float64),
                     mode="exact", provenance="test")
        m = rt.get_metrics()
        self.assertGreater(m.total_evictions, 0)

    def test_ssd_events_in_trace(self):
        rt = make_ssd_runtime(vram=1, ram=2, ssd=3)
        for i in range(10):
            rt.place(f"s{i}", np.random.randn(5).astype(np.float64),
                     mode="exact", provenance="test")
        trace = rt.get_trace()
        ssd_events = [e for e in trace if "ssd" in e.from_tier or "ssd" in e.to_tier]
        self.assertGreater(len(ssd_events), 0)

    def test_no_silent_ssd_dependency(self):
        """Runtime works identically when SSD is disabled."""
        rt_with = PNMRuntime(RuntimeConfig(vram_slots=4, ram_slots=8, ssd_enabled=True))
        rt_without = PNMRuntime(RuntimeConfig(vram_slots=4, ram_slots=8, ssd_enabled=False))

        data = np.array([1.0, 2.0, 3.0, 4.0, 5.0], dtype=np.float64)
        rt_with.place("s1", data.copy(), mode="exact", provenance="test")
        rt_without.place("s1", data.copy(), mode="exact", provenance="test")

        r1 = rt_with.materialize("s1", mode="exact")
        r2 = rt_without.materialize("s1", mode="exact")

        self.assertEqual(r1["status"], "success")
        self.assertEqual(r2["status"], "success")
        np.testing.assert_array_equal(r1["data"], r2["data"])


class TestExplicitEvictWithSSD(unittest.TestCase):
    """Explicit evict from SSD tier."""

    def setUp(self):
        clear_codec_log()
        self.rt = make_ssd_runtime(vram=1, ram=2, ssd=8)

    def test_evict_from_ssd(self):
        # Place enough to push target through VRAM → RAM → SSD
        self.rt.place("target", np.random.randn(5).astype(np.float64),
                      mode="exact", provenance="test")
        for i in range(8):
            self.rt.place(f"f{i}", np.random.randn(5).astype(np.float64),
                          mode="exact", provenance="test")
        # Evict — wherever it is, it should be removed from store
        result = self.rt.evict("target")
        self.assertIn(result["evicted_from"], ("vram", "ram", "ssd"))
        # Materialize should now fail
        r = self.rt.materialize("target")
        self.assertEqual(r["status"], "error")


if __name__ == "__main__":
    unittest.main()
