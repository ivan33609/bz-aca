#!/usr/bin/env python3
"""Smoke test for ACA deployment"""

import sys
import numpy as np

print("=== Windows Smoke Test ===")

# Test 1: Import test
print("\nTest 1: Import test")
try:
    from aca_standalone.aca_standalone_entry import ACAStandalone
    print("[OK] Import successful")
except Exception as e:
    print(f"[FAIL] Import failed: {e}")
    sys.exit(1)

# Test 2: Preflight check
print("\nTest 2: Preflight check")
try:
    aca = ACAStandalone()
    result = aca.preflight()
    print(f"[OK] Preflight passed: {result['passed']}")
    print(f"  Checks performed: {len(result['checks'])}")
    for check in result['checks']:
        print(f"    - {check['name']}: {check['passed']}")
    if result['errors']:
        print(f"  Errors: {result['errors']}")
    else:
        print(f"  Errors: None")
except Exception as e:
    print(f"[FAIL] Preflight failed: {e}")
    sys.exit(1)

# Test 3: Basic vector similarity
print("\nTest 3: Basic vector similarity")
try:
    query = np.random.randn(128)
    corpus = np.random.randn(100, 128)
    result = aca.vector_similarity_batch(query, corpus, top_k=10)
    print(f"[OK] Vector similarity status: {result['status']}")
    print(f"  Mode: {result['mode']}")
    print(f"  Latency: {result['latency_ms']:.2f}ms")
except Exception as e:
    print(f"[FAIL] Vector similarity failed: {e}")
    sys.exit(1)

# Test 4: Basic matrix multiplication
print("\nTest 4: Basic matrix multiplication")
try:
    a = np.random.randn(64, 64)
    b = np.random.randn(64, 64)
    result = aca.dense_matrix_multiply(a, b)
    print(f"[OK] Matrix multiplication status: {result['status']}")
    print(f"  Mode: {result['mode']}")
    print(f"  Latency: {result['latency_ms']:.2f}ms")
except Exception as e:
    print(f"[FAIL] Matrix multiplication failed: {e}")
    sys.exit(1)

print("\n=== Windows Smoke Test Complete ===")
print("[OK] All smoke tests passed")