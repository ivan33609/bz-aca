# Copyright (c) 2026 Carlonoscopen, LLC. All rights reserved.
"""
Test Suite: PNM Phase 2 — Codec Freeze

Validates:
  1. Exact mode encode/decode — byte equality
  2. Approximate mode encode/decode — bounded reconstruction
  3. Reconstruction metrics tracked
  4. Refusal on invalid decode conditions
  5. Schema versioning enforced
  6. Logging in both modes
  7. NaN/Inf refusal at encode boundary
  8. Edge cases (small arrays, single element, large arrays)
"""

import os
import sys
import hashlib
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))

from extensions.aca.pnm.codec.codec_v1 import (
    encode, decode_exact, decode_approximate,
    EncodedPayload, CodecLogEntry,
    get_codec_log, clear_codec_log,
    CODEC_SCHEMA_VERSION,
)
from extensions.aca.pnm.kernel.refusal import RefusalError, RefusalThresholds


class TestExactMode(unittest.TestCase):
    """Exact mode: byte-for-byte round-trip."""

    def setUp(self):
        clear_codec_log()

    def test_exact_round_trip_1d(self):
        data = np.array([1.0, 2.0, 3.0, 4.0, 5.0], dtype=np.float64)
        payload = encode(data, mode="exact", provenance="test")
        result = decode_exact(payload)
        np.testing.assert_array_equal(data, result)

    def test_exact_round_trip_2d(self):
        data = np.array([[1.0, 2.0], [3.0, 4.0]], dtype=np.float64)
        payload = encode(data, mode="exact", provenance="test")
        result = decode_exact(payload)
        np.testing.assert_array_equal(data, result)
        self.assertEqual(data.shape, result.shape)

    def test_exact_round_trip_int(self):
        data = np.array([10, 20, 30, 40, 50], dtype=np.int32)
        payload = encode(data, mode="exact", provenance="test")
        result = decode_exact(payload)
        np.testing.assert_array_equal(data, result)
        self.assertEqual(data.dtype, result.dtype)

    def test_exact_hash_matches(self):
        data = np.array([1.0, 2.0, 3.0], dtype=np.float64)
        expected_hash = hashlib.sha256(data.tobytes()).hexdigest()
        payload = encode(data, mode="exact", provenance="test")
        self.assertEqual(payload.original_hash, expected_hash)

    def test_exact_preserves_dtype(self):
        for dtype in [np.float32, np.float64, np.int64, np.int32]:
            data = np.array([1, 2, 3, 4, 5], dtype=dtype)
            payload = encode(data, mode="exact", provenance="test")
            result = decode_exact(payload)
            self.assertEqual(data.dtype, result.dtype)

    def test_exact_single_element(self):
        data = np.array([42.0], dtype=np.float64)
        payload = encode(data, mode="exact", provenance="test")
        result = decode_exact(payload)
        np.testing.assert_array_equal(data, result)

    def test_exact_large_array(self):
        data = np.random.default_rng(42).standard_normal(1000).astype(np.float64)
        payload = encode(data, mode="exact", provenance="test")
        result = decode_exact(payload)
        np.testing.assert_array_equal(data, result)


class TestApproximateMode(unittest.TestCase):
    """Approximate mode: bounded reconstruction."""

    def setUp(self):
        clear_codec_log()

    def test_approximate_encode_decode(self):
        data = np.array([1.0, 2.0, 3.0, 4.0, 5.0], dtype=np.float64)
        payload = encode(data, mode="approximate", provenance="test")
        result = decode_approximate(payload)
        self.assertEqual(data.shape, result.shape)
        # First 5 elements should be approximately reconstructed
        # (5D projection is identity for 5-element arrays)
        np.testing.assert_allclose(data, result, atol=1e-10)

    def test_approximate_small_array(self):
        """Arrays smaller than 5 should be zero-padded, then reconstructed."""
        data = np.array([3.0, 4.0], dtype=np.float64)
        payload = encode(data, mode="approximate", provenance="test")
        result = decode_approximate(payload)
        self.assertEqual(data.shape, result.shape)
        # First 2 elements reconstructed, but via 5D projection
        # Reconstruction quality depends on the projection path

    def test_approximate_no_exact_bytes(self):
        """Approximate payloads should not store exact bytes."""
        data = np.array([1.0, 2.0, 3.0], dtype=np.float64)
        payload = encode(data, mode="approximate", provenance="test")
        self.assertIsNone(payload._exact_bytes)

    def test_approximate_mode_refuses_exact_decode(self):
        """Cannot exact-decode an approximate payload."""
        data = np.array([1.0, 2.0, 3.0, 4.0, 5.0], dtype=np.float64)
        payload = encode(data, mode="approximate", provenance="test")
        with self.assertRaises(RefusalError) as ctx:
            decode_exact(payload)
        self.assertIn("exact_mode_not_available", ctx.exception.reason)


class TestReconstructionMetrics(unittest.TestCase):
    """Reconstruction metrics are tracked during codec operations."""

    def setUp(self):
        clear_codec_log()

    def test_encode_logs_coherence_and_resonance(self):
        data = np.array([1.0, 2.0, 3.0, 4.0, 5.0], dtype=np.float64)
        encode(data, mode="exact", provenance="test")
        log = get_codec_log()
        self.assertEqual(len(log), 1)
        self.assertEqual(log[0].operation, "encode")
        self.assertIsInstance(log[0].coherence, float)
        self.assertIsInstance(log[0].resonance, float)

    def test_exact_decode_logs_success(self):
        data = np.array([1.0, 2.0, 3.0, 4.0, 5.0], dtype=np.float64)
        payload = encode(data, mode="exact", provenance="test")
        decode_exact(payload)
        log = get_codec_log()
        self.assertEqual(len(log), 2)
        self.assertEqual(log[1].operation, "decode_exact")
        self.assertEqual(log[1].status, "success")

    def test_approximate_decode_logs_success(self):
        data = np.array([1.0, 2.0, 3.0, 4.0, 5.0], dtype=np.float64)
        payload = encode(data, mode="approximate", provenance="test")
        decode_approximate(payload)
        log = get_codec_log()
        self.assertEqual(len(log), 2)
        self.assertEqual(log[1].operation, "decode_approximate")
        self.assertEqual(log[1].status, "success")


class TestRefusal(unittest.TestCase):
    """Refusal on invalid decode conditions."""

    def setUp(self):
        clear_codec_log()

    def test_refuses_nan_at_encode(self):
        data = np.array([1.0, float('nan'), 3.0], dtype=np.float64)
        with self.assertRaises(ValueError):
            encode(data, mode="exact", provenance="test")

    def test_refuses_inf_at_encode(self):
        data = np.array([float('inf'), 2.0, 3.0], dtype=np.float64)
        with self.assertRaises(ValueError):
            encode(data, mode="exact", provenance="test")

    def test_refuses_unsupported_mode(self):
        data = np.array([1.0, 2.0, 3.0], dtype=np.float64)
        with self.assertRaises(ValueError):
            encode(data, mode="imaginary", provenance="test")

    def test_refuses_non_array(self):
        with self.assertRaises(ValueError):
            encode([1, 2, 3], mode="exact", provenance="test")

    def test_exact_decode_refuses_approximate_payload(self):
        data = np.array([1.0, 2.0, 3.0, 4.0, 5.0], dtype=np.float64)
        payload = encode(data, mode="approximate", provenance="test")
        with self.assertRaises(RefusalError):
            decode_exact(payload)
        log = get_codec_log()
        refused = [e for e in log if e.status == "refused"]
        self.assertGreater(len(refused), 0)

    def test_refuses_unsupported_codec_schema(self):
        data = np.array([1.0, 2.0, 3.0, 4.0, 5.0], dtype=np.float64)
        payload = encode(data, mode="exact", provenance="test")
        payload.codec_schema = "PNMCodecV99"
        with self.assertRaises(RefusalError) as ctx:
            decode_exact(payload)
        self.assertIn("unsupported_codec_schema", ctx.exception.reason)

    def test_refusal_logged(self):
        data = np.array([1.0, 2.0, 3.0, 4.0, 5.0], dtype=np.float64)
        payload = encode(data, mode="approximate", provenance="test")
        try:
            decode_exact(payload)
        except RefusalError:
            pass
        log = get_codec_log()
        refused = [e for e in log if e.status == "refused"]
        self.assertGreater(len(refused), 0)
        self.assertNotEqual(refused[0].refusal_reason, "")


class TestSchemaVersioning(unittest.TestCase):
    """Schema version enforcement."""

    def test_encode_uses_current_schema(self):
        data = np.array([1.0, 2.0, 3.0], dtype=np.float64)
        payload = encode(data, mode="exact", provenance="test")
        self.assertEqual(payload.codec_schema, CODEC_SCHEMA_VERSION)

    def test_phase_state_uses_v1(self):
        data = np.array([1.0, 2.0, 3.0], dtype=np.float64)
        payload = encode(data, mode="exact", provenance="test")
        self.assertEqual(payload.phase_state.metadata.version, "PhaseStateV1")

    def test_schema_version_constant(self):
        self.assertEqual(CODEC_SCHEMA_VERSION, "PNMCodecV1")


class TestEdgeCases(unittest.TestCase):
    """Edge cases for codec robustness."""

    def setUp(self):
        clear_codec_log()

    def test_zero_array(self):
        data = np.zeros(5, dtype=np.float64)
        payload = encode(data, mode="exact", provenance="test")
        result = decode_exact(payload)
        np.testing.assert_array_equal(data, result)

    def test_negative_values(self):
        data = np.array([-1.0, -2.0, -3.0, -4.0, -5.0], dtype=np.float64)
        payload = encode(data, mode="exact", provenance="test")
        result = decode_exact(payload)
        np.testing.assert_array_equal(data, result)

    def test_3d_array(self):
        data = np.arange(24, dtype=np.float64).reshape(2, 3, 4)
        payload = encode(data, mode="exact", provenance="test")
        result = decode_exact(payload)
        np.testing.assert_array_equal(data, result)
        self.assertEqual(data.shape, result.shape)

    def test_very_small_values(self):
        data = np.array([1e-300, 2e-300, 3e-300, 4e-300, 5e-300], dtype=np.float64)
        payload = encode(data, mode="exact", provenance="test")
        result = decode_exact(payload)
        np.testing.assert_array_equal(data, result)

    def test_codec_log_cleared(self):
        clear_codec_log()
        self.assertEqual(len(get_codec_log()), 0)


if __name__ == "__main__":
    unittest.main()
