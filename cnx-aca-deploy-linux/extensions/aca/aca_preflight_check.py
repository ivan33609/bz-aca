# Copyright (c) 2026 Carlonoscopen, LLC. All rights reserved.
"""
ACA Preflight Check — Validation Before Compute Operations

Invariants:
  7. Validation is isolated. No live-session validation.

Preflight verifies that ACA is ready to serve compute requests
without affecting any live sessions or external state.
"""

from __future__ import annotations

import logging
from typing import Any, TYPE_CHECKING

import numpy as np

if TYPE_CHECKING:
    from .aca_client import ACAClient

logger = logging.getLogger(__name__)


class PreflightFailure(Exception):
    """Raised when preflight checks fail."""


def run_preflight(client: "ACAClient") -> dict[str, Any]:
    """
    Run preflight checks against an ACA client.

    Checks:
      1. Health — ACA compute surface is reachable.
      2. CPU baseline — A minimal CPU computation succeeds.
      3. Contract shape — Result matches the frozen contract.

    Returns
    -------
    dict with {passed: bool, checks: list[dict], errors: list[str]}
    """
    checks: list[dict[str, Any]] = []
    errors: list[str] = []

    # Check 1: Health
    try:
        health = client.health()
        passed = health.get("available", False)
        checks.append({"name": "health", "passed": passed, "detail": health})
        if not passed:
            errors.append("ACA compute surface reports unavailable.")
    except Exception as exc:
        checks.append({"name": "health", "passed": False, "detail": str(exc)})
        errors.append(f"Health check exception: {exc}")

    # Check 2: CPU baseline computation
    try:
        query = np.array([1.0, 0.0, 0.0], dtype=np.float64)
        corpus = np.array(
            [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]],
            dtype=np.float64,
        )
        result = client.vector_similarity_batch(query, corpus, top_k=1)
        passed = (
            result.get("status") == "success"
            and result.get("data") is not None
        )
        checks.append({"name": "cpu_baseline", "passed": passed})
        if not passed:
            errors.append("CPU baseline computation failed.")
    except Exception as exc:
        checks.append({"name": "cpu_baseline", "passed": False, "detail": str(exc)})
        errors.append(f"CPU baseline exception: {exc}")

    # Check 3: Contract shape
    try:
        required_keys = {"status", "data", "mode", "latency_ms", "fallback_used"}
        # Re-use the result from check 2 if available
        if "result" in dir() and result is not None:
            actual_keys = set(result.keys())
            passed = required_keys.issubset(actual_keys)
        else:
            passed = False
        checks.append({"name": "contract_shape", "passed": passed})
        if not passed:
            errors.append("Result does not match frozen caller contract.")
    except Exception as exc:
        checks.append({"name": "contract_shape", "passed": False, "detail": str(exc)})
        errors.append(f"Contract shape check exception: {exc}")

    all_passed = all(c["passed"] for c in checks)
    return {"passed": all_passed, "checks": checks, "errors": errors}
