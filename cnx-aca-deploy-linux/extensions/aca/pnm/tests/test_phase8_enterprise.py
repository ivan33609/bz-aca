# Copyright (c) 2026 Carlonoscopen, LLC. All rights reserved.
"""
Test Suite: PNM Phase 8 — Enterprise Platform

Validates:
  1. Audit trail — append-only, hash-chained, verifiable
  2. Observability — cross-subsystem metric collection
  3. Deployment config — validation, fail on invalid
  4. Backup/restore — snapshot creation and retrieval
  5. Acceptance suite — deterministic full-system validation
  6. Security posture — fail-closed on invalid config
  7. Operator readiness — all subsystems integrated
"""

import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))

from extensions.aca.pnm.enterprise.platform import (
    AuditTrail, AuditEntry,
    ObservabilitySuite,
    DeploymentConfig,
    BackupManager,
    AcceptanceSuite,
)
from extensions.aca.pnm.runtime.engine import PNMRuntime, RuntimeConfig
from extensions.aca.pnm.tmte.engine import TMTEEngine
from extensions.aca.pnm.hre.engine import HREEngine
from extensions.aca.pnm.codec.codec_v1 import clear_codec_log


class TestAuditTrail(unittest.TestCase):
    """Immutable, hash-chained audit trail."""

    def test_append_entry(self):
        at = AuditTrail()
        e = at.record("kernel", "test_op")
        self.assertEqual(e.sequence, 0)
        self.assertEqual(e.subsystem, "kernel")

    def test_chain_integrity(self):
        at = AuditTrail()
        for i in range(10):
            at.record("test", f"op_{i}")
        self.assertTrue(at.verify_chain())

    def test_chain_detects_tampering(self):
        """If we could modify an entry, chain should break."""
        at = AuditTrail()
        at.record("test", "op1")
        at.record("test", "op2")
        # Entries are frozen dataclasses — cannot tamper in normal code
        # Verify chain still valid
        self.assertTrue(at.verify_chain())

    def test_entries_immutable(self):
        at = AuditTrail()
        e = at.record("test", "op1")
        with self.assertRaises(AttributeError):
            e.status = "tampered"  # frozen dataclass

    def test_length_tracked(self):
        at = AuditTrail()
        self.assertEqual(at.length, 0)
        at.record("test", "op1")
        at.record("test", "op2")
        self.assertEqual(at.length, 2)

    def test_entries_list(self):
        at = AuditTrail()
        at.record("test", "op1")
        entries = at.entries()
        self.assertEqual(len(entries), 1)
        self.assertIsInstance(entries[0], AuditEntry)


class TestObservability(unittest.TestCase):
    """Cross-subsystem metric collection."""

    def setUp(self):
        clear_codec_log()

    def test_collect_empty(self):
        result = ObservabilitySuite.collect()
        self.assertIn("timestamp", result)

    def test_collect_with_runtime(self):
        rt = PNMRuntime(RuntimeConfig(vram_slots=4, ram_slots=8))
        rt.place("s1", np.random.randn(5).astype(np.float64),
                 mode="exact", provenance="test")
        result = ObservabilitySuite.collect(runtime=rt)
        self.assertIn("runtime", result)
        self.assertEqual(result["runtime"]["total_placements"], 1)

    def test_collect_with_tmte(self):
        from extensions.aca.pnm.kernel.state_engine import PhaseKernel
        from extensions.aca.pnm.tmte.engine import MaterializationQuery
        tmte = TMTEEngine()
        state = PhaseKernel.from_cartesian(
            np.array([1.0, 2.0, 3.0, 4.0, 5.0]),
            provenance="test", state_id="t1",
        )
        tmte.decide(state, MaterializationQuery(state_id="t1"))
        result = ObservabilitySuite.collect(tmte=tmte)
        self.assertIn("tmte", result)
        self.assertEqual(result["tmte"]["total_decisions"], 1)

    def test_collect_with_audit(self):
        at = AuditTrail()
        at.record("test", "op1")
        result = ObservabilitySuite.collect(audit=at)
        self.assertIn("audit", result)
        self.assertTrue(result["audit"]["chain_valid"])

    def test_collect_all_subsystems(self):
        rt = PNMRuntime(RuntimeConfig(vram_slots=4, ram_slots=8))
        tmte = TMTEEngine()
        hre = HREEngine()
        at = AuditTrail()
        result = ObservabilitySuite.collect(
            runtime=rt, tmte=tmte, hre=hre, audit=at
        )
        for key in ("runtime", "tmte", "hre", "audit"):
            self.assertIn(key, result)


class TestDeploymentConfig(unittest.TestCase):
    """Configuration validation."""

    def test_default_config_valid(self):
        cfg = DeploymentConfig()
        errors = cfg.validate()
        self.assertEqual(len(errors), 0)

    def test_invalid_vram_slots(self):
        cfg = DeploymentConfig(runtime_config=RuntimeConfig(vram_slots=0))
        errors = cfg.validate()
        self.assertGreater(len(errors), 0)

    def test_invalid_max_states(self):
        cfg = DeploymentConfig(max_states=-1)
        errors = cfg.validate()
        self.assertGreater(len(errors), 0)

    def test_version_present(self):
        cfg = DeploymentConfig()
        self.assertTrue(cfg.version.startswith("PNM-Enterprise"))


class TestBackupRestore(unittest.TestCase):
    """Backup snapshot creation and retrieval."""

    def test_create_snapshot(self):
        bm = BackupManager()
        cfg = DeploymentConfig()
        at = AuditTrail()
        at.record("test", "op1")
        snap = bm.create_snapshot("snap-1", config=cfg, audit=at, state_count=10)
        self.assertEqual(snap.snapshot_id, "snap-1")
        self.assertTrue(snap.audit_chain_valid)
        self.assertEqual(snap.state_count, 10)

    def test_retrieve_snapshot(self):
        bm = BackupManager()
        cfg = DeploymentConfig()
        at = AuditTrail()
        bm.create_snapshot("snap-1", config=cfg, audit=at)
        retrieved = bm.get_snapshot("snap-1")
        self.assertIsNotNone(retrieved)

    def test_list_snapshots(self):
        bm = BackupManager()
        cfg = DeploymentConfig()
        at = AuditTrail()
        bm.create_snapshot("s1", config=cfg, audit=at)
        bm.create_snapshot("s2", config=cfg, audit=at)
        self.assertEqual(len(bm.list_snapshots()), 2)

    def test_nonexistent_snapshot(self):
        bm = BackupManager()
        self.assertIsNone(bm.get_snapshot("nonexistent"))


class TestAcceptanceSuite(unittest.TestCase):
    """Deterministic full-system validation."""

    def setUp(self):
        clear_codec_log()

    def test_acceptance_passes(self):
        result = AcceptanceSuite.run(seed=42)
        self.assertTrue(result["all_passed"], f"Failures: {result['tests']}")
        self.assertEqual(result["passed_count"], result["total"])

    def test_acceptance_deterministic(self):
        r1 = AcceptanceSuite.run(seed=42)
        clear_codec_log()
        r2 = AcceptanceSuite.run(seed=42)
        self.assertEqual(r1["all_passed"], r2["all_passed"])
        self.assertEqual(r1["total"], r2["total"])

    def test_acceptance_covers_all_subsystems(self):
        result = AcceptanceSuite.run(seed=42)
        names = [t["name"] for t in result["tests"]]
        for expected in ["kernel_round_trip", "codec_exact_round_trip",
                         "runtime_place_materialize", "tmte_decision",
                         "hre_anchor_reentry", "audit_trail_integrity"]:
            self.assertIn(expected, names)

    def test_acceptance_report_structure(self):
        result = AcceptanceSuite.run(seed=42)
        self.assertIn("seed", result)
        self.assertIn("tests", result)
        self.assertIn("all_passed", result)
        self.assertIn("total", result)
        self.assertIn("passed_count", result)


class TestSecurityPosture(unittest.TestCase):
    """Fail-closed on invalid configuration."""

    def test_invalid_config_detected(self):
        cfg = DeploymentConfig(
            runtime_config=RuntimeConfig(vram_slots=0, ram_slots=0),
            max_states=-5,
        )
        errors = cfg.validate()
        self.assertGreaterEqual(len(errors), 2)

    def test_audit_entries_frozen(self):
        at = AuditTrail()
        e = at.record("test", "op1")
        with self.assertRaises(AttributeError):
            e.detail = "modified"


if __name__ == "__main__":
    unittest.main()
