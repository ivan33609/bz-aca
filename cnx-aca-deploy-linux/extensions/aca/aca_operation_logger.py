# Copyright (c) 2026 Carlonoscopen, LLC. All rights reserved.
"""
ACA Operation Logger — Bounded Metadata-Only Logging

Invariants:
  6. Logging is bounded and metadata-only. No payload logging.

Log entries contain only operational metadata: operation name,
execution tier, status, latency, and fallback state. No input
data, output data, or intermediate values are ever logged.
"""

from __future__ import annotations

import json
import logging
import os
import time
from datetime import datetime, timezone
from typing import Any

logger = logging.getLogger(__name__)

# Log directory — bounded, local
_LOG_DIR = os.path.join(os.path.dirname(__file__), "logs")
_LOG_FILE = os.path.join(_LOG_DIR, "aca_operations.jsonl")


def _ensure_log_dir() -> None:
    """Create log directory if it does not exist."""
    os.makedirs(_LOG_DIR, exist_ok=True)


def log_operation(
    *,
    operation: str,
    mode: str,
    status: str,
    latency_ms: float,
    fallback_used: bool,
    mesh_enabled: bool = False,
    mesh_meta: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """
    Log a bounded metadata-only operation record.

    Parameters
    ----------
    operation : str
        Operation name (e.g. "vector_similarity_batch").
    mode : str
        Execution tier used ("cpu", "gpu", "mesh").
    status : str
        Result status ("success", "partial", "unavailable").
    latency_ms : float
        Total operation latency in milliseconds.
    fallback_used : bool
        Whether fallback was triggered.
    mesh_enabled : bool
        Whether mesh routing was enabled.
    mesh_meta : dict or None
        Mesh metadata (Phase 2). Nested under "mesh" key.

    Returns
    -------
    dict — the log entry that was written.
    """
    entry: dict[str, Any] = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "operation": operation,
        "mode": mode,
        "status": status,
        "latency_ms": round(latency_ms, 3),
        "fallback_used": fallback_used,
    }

    # Phase 2: mesh metadata nested under "mesh" key (§3 of design freeze)
    if mesh_enabled and mesh_meta is not None:
        entry["mesh"] = {
            "enabled": True,
            "partitions": mesh_meta.get("partitions", 0),
            "node_id": mesh_meta.get("node_id", "local-0"),
            "aggregation_method": mesh_meta.get("aggregation_method", "none"),
            "fallback_used": mesh_meta.get("fallback_used", False),
        }

    _ensure_log_dir()
    try:
        with open(_LOG_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")
    except OSError as exc:
        logger.warning("Failed to write ACA operation log: %s", exc)

    return entry
