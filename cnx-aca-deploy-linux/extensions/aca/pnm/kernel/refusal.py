# Copyright (c) 2026 Carlonoscopen, LLC. All rights reserved.
"""
PNM Refusal Model — Fail-Closed Behavior

Implements refusal rules from Internal Developer Handoff §4.5 and §13.3.

The system MUST fail closed and log the refusal reason when:
  - exact mode requested and byte equality cannot be guaranteed
  - reconstruction error exceeds threshold
  - coherence below minimum admissible threshold
  - drift exceeds maximum allowed bound
  - source provenance missing
  - unsupported representation version

Engineering rule 2: Fail closed on undefined decode.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any

import numpy as np

from ..kernel.state_engine import PhaseStateV1, PhaseKernel
from ..metrics.coherence import (
    triadic_coherence,
    reconstruction_error,
)

logger = logging.getLogger(__name__)


class RefusalError(Exception):
    """Raised when the system refuses a decode/materialization."""

    def __init__(self, reason: str, details: dict[str, Any] | None = None):
        self.reason = reason
        self.details = details or {}
        super().__init__(f"REFUSAL: {reason}")


@dataclass(frozen=True)
class RefusalThresholds:
    """Configurable thresholds for refusal decisions."""
    max_reconstruction_error: float = 1e-3    # εₓ threshold for approximate mode
    min_coherence: float = -0.5               # C minimum admissible
    max_drift: float = 0.5                    # Maximum allowed drift from reference
    require_provenance: bool = True           # Refuse if provenance missing
    supported_versions: tuple[str, ...] = ("PhaseStateV1",)


DEFAULT_THRESHOLDS = RefusalThresholds()


def validate_for_exact_decode(
    state: PhaseStateV1,
    original_X: np.ndarray,
    *,
    thresholds: RefusalThresholds = DEFAULT_THRESHOLDS,
) -> None:
    """
    Validate that a phase state can be decoded in exact mode.

    Raises RefusalError if byte equality cannot be guaranteed.
    """
    _check_version(state, thresholds)
    _check_provenance(state, thresholds)

    # Exact mode: reconstruction must be byte-exact (within float precision)
    eps = reconstruction_error(original_X, state)
    if eps.value > 1e-10:
        _refuse(
            "exact_mode_reconstruction_not_byte_equal",
            {"reconstruction_error": eps.value, "threshold": 1e-10},
        )


def validate_for_approximate_decode(
    state: PhaseStateV1,
    original_X: np.ndarray | None = None,
    *,
    thresholds: RefusalThresholds = DEFAULT_THRESHOLDS,
) -> None:
    """
    Validate that a phase state can be decoded in approximate mode.

    Raises RefusalError if error or coherence bounds are violated.
    """
    _check_version(state, thresholds)
    _check_provenance(state, thresholds)
    _check_coherence(state, thresholds)

    if original_X is not None:
        eps = reconstruction_error(original_X, state)
        if eps.value > thresholds.max_reconstruction_error:
            _refuse(
                "reconstruction_error_exceeds_threshold",
                {
                    "reconstruction_error": eps.value,
                    "threshold": thresholds.max_reconstruction_error,
                },
            )


def validate_state_integrity(
    state: PhaseStateV1,
    *,
    thresholds: RefusalThresholds = DEFAULT_THRESHOLDS,
) -> None:
    """
    Validate structural integrity of a phase state.

    This is a general-purpose check suitable for any operation.
    """
    _check_version(state, thresholds)

    if not state.is_valid():
        _refuse("invalid_state_structure", {
            "rho": state.rho,
            "u1_norm": float(np.linalg.norm(state.u1)),
            "u2_norm": float(np.linalg.norm(state.u2)),
            "u3_norm": float(np.linalg.norm(state.u3)),
        })

    _check_coherence(state, thresholds)


def check_drift(
    current: PhaseStateV1,
    reference: PhaseStateV1,
    *,
    thresholds: RefusalThresholds = DEFAULT_THRESHOLDS,
) -> float:
    """
    Check drift between current state and a reference state.

    Returns the drift magnitude. Raises RefusalError if it
    exceeds the maximum allowed bound.
    """
    X_current = PhaseKernel.to_cartesian(current)
    X_reference = PhaseKernel.to_cartesian(reference)
    drift = float(np.linalg.norm(X_current - X_reference))

    if drift > thresholds.max_drift:
        _refuse(
            "drift_exceeds_maximum_bound",
            {"drift": drift, "threshold": thresholds.max_drift},
        )

    return drift


# -------------------------------------------------------------------
# Internal refusal helpers
# -------------------------------------------------------------------

def _check_version(state: PhaseStateV1, thresholds: RefusalThresholds) -> None:
    if state.metadata.version not in thresholds.supported_versions:
        _refuse(
            "unsupported_representation_version",
            {"version": state.metadata.version,
             "supported": list(thresholds.supported_versions)},
        )


def _check_provenance(state: PhaseStateV1, thresholds: RefusalThresholds) -> None:
    if thresholds.require_provenance and not state.metadata.provenance:
        _refuse("source_provenance_missing", {})


def _check_coherence(state: PhaseStateV1, thresholds: RefusalThresholds) -> None:
    C = triadic_coherence(state)
    if C.value < thresholds.min_coherence:
        _refuse(
            "coherence_below_minimum_admissible",
            {"coherence": C.value, "threshold": thresholds.min_coherence},
        )


def _refuse(reason: str, details: dict[str, Any]) -> None:
    """Log and raise a refusal."""
    logger.warning("PNM REFUSAL: %s — %s", reason, details)
    raise RefusalError(reason, details)
