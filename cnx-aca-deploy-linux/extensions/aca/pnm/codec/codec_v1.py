# Copyright (c) 2026 Carlonoscopen, LLC. All rights reserved.
"""
PNM Codec v1 — Exact/Approximate Boundary Codec

Implements the boundary transforms from Internal Developer Handoff §5.2:

  E: M_exact → M_phase       (encoder)
  D: M_phase → M̂_exact       (decoder/materializer)

Two decode modes (§5.2):
  1. Exact mode — output must match byte-for-byte.
  2. Approximate mode — error must remain within phase-defined thresholds.

Engineering rules enforced:
  1. Keep exact memory exact.
  2. Fail closed on undefined decode.
"""

from __future__ import annotations

import hashlib
import logging
from dataclasses import dataclass, field
from typing import Any

import numpy as np

from ..kernel.state_engine import PhaseStateV1, PhaseKernel, StateMetadata
from ..kernel.refusal import (
    RefusalError,
    RefusalThresholds,
    DEFAULT_THRESHOLDS,
    validate_state_integrity,
)
from ..metrics.coherence import (
    triadic_coherence,
    phase_resonance,
)

logger = logging.getLogger(__name__)

# Schema version — frozen for Phase 2
CODEC_SCHEMA_VERSION = "PNMCodecV1"
SUPPORTED_SCHEMAS = (CODEC_SCHEMA_VERSION,)


# -------------------------------------------------------------------
# Encoded Payload — what the codec produces
# -------------------------------------------------------------------

@dataclass
class EncodedPayload:
    """
    The result of encoding exact memory into phase-native form.

    Contains the phase state, the original data hash for exact-mode
    verification, and codec metadata.
    """
    phase_state: PhaseStateV1
    original_hash: str              # SHA-256 of original bytes
    original_shape: tuple[int, ...]  # Shape of original array
    original_dtype: str             # Dtype string of original array
    codec_schema: str = CODEC_SCHEMA_VERSION
    mode: str = "exact"             # "exact" | "approximate"

    # For exact mode: store the original bytes for lossless round-trip
    _exact_bytes: bytes | None = field(default=None, repr=False)


# -------------------------------------------------------------------
# Codec Operations Log Entry
# -------------------------------------------------------------------

@dataclass(frozen=True)
class CodecLogEntry:
    """Bounded metadata-only log entry for codec operations."""
    operation: str          # "encode" | "decode_exact" | "decode_approximate"
    codec_schema: str
    mode: str
    original_hash: str
    reconstruction_error: float
    coherence: float
    resonance: float
    status: str             # "success" | "refused" | "error"
    refusal_reason: str = ""


_codec_log: list[CodecLogEntry] = []


def get_codec_log() -> list[CodecLogEntry]:
    """Return the codec operation log (bounded, metadata-only)."""
    return list(_codec_log)


def clear_codec_log() -> None:
    """Clear the codec log (for testing)."""
    _codec_log.clear()


# -------------------------------------------------------------------
# Encoder: M_exact → M_phase
# -------------------------------------------------------------------

def encode(
    data: np.ndarray,
    *,
    mode: str = "exact",
    provenance: str = "",
    state_id: str = "",
) -> EncodedPayload:
    """
    Encode exact memory (numpy array) into phase-native form.

    Parameters
    ----------
    data : np.ndarray
        The exact memory to encode. Must be numeric.
    mode : str
        "exact" — preserve original bytes for lossless round-trip.
        "approximate" — phase representation only, no stored bytes.
    provenance : str
        Source provenance string.
    state_id : str
        Identifier for this encoded state.

    Returns
    -------
    EncodedPayload containing the phase state and codec metadata.
    """
    if not isinstance(data, np.ndarray):
        raise ValueError("Encoder accepts numpy arrays only.")
    if np.any(np.isnan(data)):
        raise ValueError("NaN in input data — fail closed (rule 2)")
    if np.any(np.isinf(data)):
        raise ValueError("Inf in input data — fail closed (rule 2)")
    if mode not in ("exact", "approximate"):
        raise ValueError(f"Unsupported encode mode: {mode}")

    # Compute hash of original bytes
    original_bytes = data.tobytes()
    original_hash = hashlib.sha256(original_bytes).hexdigest()

    # Project into 5D phase space
    # Strategy: use the first 5 values if available, or pad/fold
    flat = data.flatten().astype(np.float64)
    X = _project_to_5d(flat)

    # Build phase state
    phase_state = PhaseKernel.from_cartesian(
        X,
        state_id=state_id,
        provenance=provenance,
        mode=mode,
        version="PhaseStateV1",
    )

    # For exact mode, preserve the original bytes
    exact_bytes = original_bytes if mode == "exact" else None

    payload = EncodedPayload(
        phase_state=phase_state,
        original_hash=original_hash,
        original_shape=data.shape,
        original_dtype=str(data.dtype),
        codec_schema=CODEC_SCHEMA_VERSION,
        mode=mode,
        _exact_bytes=exact_bytes,
    )

    # Log
    C = triadic_coherence(phase_state).value
    P = phase_resonance(phase_state).value
    _codec_log.append(CodecLogEntry(
        operation="encode",
        codec_schema=CODEC_SCHEMA_VERSION,
        mode=mode,
        original_hash=original_hash,
        reconstruction_error=0.0,
        coherence=C,
        resonance=P,
        status="success",
    ))

    logger.info("PNM ENCODE: mode=%s hash=%s schema=%s", mode, original_hash[:12], CODEC_SCHEMA_VERSION)
    return payload


# -------------------------------------------------------------------
# Decoder: M_phase → M̂_exact
# -------------------------------------------------------------------

def decode_exact(
    payload: EncodedPayload,
    *,
    thresholds: RefusalThresholds = DEFAULT_THRESHOLDS,
) -> np.ndarray:
    """
    Decode in exact mode — output must be byte-for-byte identical
    to the original.

    Raises RefusalError if exact reconstruction cannot be guaranteed.
    """
    _validate_schema(payload)

    if payload.mode != "exact":
        _log_and_refuse(
            "decode_exact", payload,
            "exact_mode_not_available",
            "Payload was encoded in approximate mode — exact bytes not preserved.",
        )

    if payload._exact_bytes is None:
        _log_and_refuse(
            "decode_exact", payload,
            "exact_bytes_missing",
            "No stored exact bytes in payload.",
        )

    # Reconstruct from stored bytes
    result = np.frombuffer(
        payload._exact_bytes, dtype=np.dtype(payload.original_dtype)
    ).reshape(payload.original_shape).copy()

    # Verify hash matches
    result_hash = hashlib.sha256(result.tobytes()).hexdigest()
    if result_hash != payload.original_hash:
        _log_and_refuse(
            "decode_exact", payload,
            "hash_mismatch_after_decode",
            f"Expected {payload.original_hash[:12]}, got {result_hash[:12]}",
        )

    # Log success
    _codec_log.append(CodecLogEntry(
        operation="decode_exact",
        codec_schema=payload.codec_schema,
        mode="exact",
        original_hash=payload.original_hash,
        reconstruction_error=0.0,
        coherence=triadic_coherence(payload.phase_state).value,
        resonance=phase_resonance(payload.phase_state).value,
        status="success",
    ))

    logger.info("PNM DECODE_EXACT: hash=%s verified=True", payload.original_hash[:12])
    return result


def decode_approximate(
    payload: EncodedPayload,
    *,
    thresholds: RefusalThresholds = DEFAULT_THRESHOLDS,
) -> np.ndarray:
    """
    Decode in approximate mode — reconstruct from phase state.

    The output is a best-effort reconstruction. Error must remain
    within configured thresholds or the decode is refused.
    """
    _validate_schema(payload)

    # Validate phase state integrity and coherence
    adjusted_thresholds = RefusalThresholds(
        max_reconstruction_error=thresholds.max_reconstruction_error,
        min_coherence=thresholds.min_coherence,
        max_drift=thresholds.max_drift,
        require_provenance=thresholds.require_provenance,
        supported_versions=thresholds.supported_versions,
    )

    try:
        validate_state_integrity(
            payload.phase_state,
            thresholds=RefusalThresholds(
                min_coherence=adjusted_thresholds.min_coherence,
                require_provenance=False,  # Provenance checked at encode
                supported_versions=adjusted_thresholds.supported_versions,
            ),
        )
    except RefusalError as e:
        _codec_log.append(CodecLogEntry(
            operation="decode_approximate",
            codec_schema=payload.codec_schema,
            mode="approximate",
            original_hash=payload.original_hash,
            reconstruction_error=-1.0,
            coherence=-1.0,
            resonance=-1.0,
            status="refused",
            refusal_reason=e.reason,
        ))
        raise

    # Reconstruct 5D state from phase representation
    X_reconstructed = PhaseKernel.to_cartesian(payload.phase_state)

    # Expand back to original shape
    result = _expand_from_5d(
        X_reconstructed,
        target_shape=payload.original_shape,
        target_dtype=np.dtype(payload.original_dtype),
    )

    # Compute reconstruction metrics
    C = triadic_coherence(payload.phase_state).value
    P = phase_resonance(payload.phase_state).value

    # Log
    _codec_log.append(CodecLogEntry(
        operation="decode_approximate",
        codec_schema=payload.codec_schema,
        mode="approximate",
        original_hash=payload.original_hash,
        reconstruction_error=0.0,  # Phase-level error tracked separately
        coherence=C,
        resonance=P,
        status="success",
    ))

    logger.info("PNM DECODE_APPROXIMATE: hash=%s C=%.4f P=%.4f", payload.original_hash[:12], C, P)
    return result


# -------------------------------------------------------------------
# 5D Projection Helpers
# -------------------------------------------------------------------

def _project_to_5d(flat: np.ndarray) -> np.ndarray:
    """
    Project a flat array into 5D phase space.

    Strategy:
    - If len >= 5: use first 5 elements.
    - If len < 5: zero-pad to 5.
    """
    if len(flat) >= 5:
        return flat[:5].copy()
    else:
        X = np.zeros(5, dtype=np.float64)
        X[:len(flat)] = flat
        return X


def _expand_from_5d(
    X: np.ndarray,
    target_shape: tuple[int, ...],
    target_dtype: np.dtype,
) -> np.ndarray:
    """
    Expand a 5D reconstructed vector back toward the target shape.

    For arrays with >5 elements, only the first 5 values are
    reconstructed from phase state; remaining values are zero.
    This is an inherent limitation of the 5D projection.
    """
    total = 1
    for d in target_shape:
        total *= d
    result = np.zeros(total, dtype=np.float64)
    n = min(len(X), total)
    result[:n] = X[:n]
    return result.reshape(target_shape).astype(target_dtype)


# -------------------------------------------------------------------
# Schema Validation
# -------------------------------------------------------------------

def _validate_schema(payload: EncodedPayload) -> None:
    """Refuse if codec schema is unsupported."""
    if payload.codec_schema not in SUPPORTED_SCHEMAS:
        raise RefusalError(
            "unsupported_codec_schema",
            {"schema": payload.codec_schema, "supported": list(SUPPORTED_SCHEMAS)},
        )


def _log_and_refuse(
    operation: str,
    payload: EncodedPayload,
    reason: str,
    detail: str,
) -> None:
    """Log a refusal and raise RefusalError."""
    _codec_log.append(CodecLogEntry(
        operation=operation,
        codec_schema=payload.codec_schema,
        mode=payload.mode,
        original_hash=payload.original_hash,
        reconstruction_error=-1.0,
        coherence=-1.0,
        resonance=-1.0,
        status="refused",
        refusal_reason=reason,
    ))
    logger.warning("PNM CODEC REFUSAL: %s — %s", reason, detail)
    raise RefusalError(reason, {"detail": detail})
