---
© 2026 Carlonoscopen, LLC. All rights reserved.
PROPRIETARY AND CONFIDENTIAL — Internal use only.

Document:    Codec and Schema Versioning
Version:     1.0
Date:        2026-04-06
Owner:       Carlonoscopen, LLC
---

# PNM Codec and Schema Versioning

## Boundary Transforms

- Encoder E: M_exact → M_phase (numpy array → PhaseStateV1 + metadata)
- Decoder D: M_phase → M̂_exact (PhaseStateV1 → numpy array)

## Exact Mode

Original bytes stored in payload. Decode reconstructs from stored bytes. SHA-256 hash verified on decode. Byte-for-byte equality guaranteed or refused.

## Approximate Mode

Phase-native representation only (no stored bytes). Reconstruction via PhaseKernel.to_cartesian. Limited to first 5 elements of the 5D projection. Remaining values zero-filled.

## Schema Version

Current: PNMCodecV1. Unsupported schemas are refused (fail-closed).

## Codec Log

Metadata-only: operation, schema, mode, hash, reconstruction error, coherence, resonance, status, refusal reason. No payload data logged.
