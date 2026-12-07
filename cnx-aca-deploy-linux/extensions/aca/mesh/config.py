# Copyright (c) 2026 Carlonoscopen, LLC. All rights reserved.
"""
ACA Mesh — Static Configuration

Defines the bounded mesh configuration for Phase 2. All values
here are frozen as Phase 2 baseline constants per the design
freeze document §2.2.

Design freeze constraints:
  - Partition thresholds are frozen constants, not tunable.
  - Phase 2 operates on a single node (local-0).
  - No service discovery, no dynamic node registration.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


# -----------------------------------------------------------------------
# Frozen Phase 2 Baseline Constants (Design Freeze §2.2)
# These must not be changed during Phase 2 unless explicitly
# reviewed and approved.
# -----------------------------------------------------------------------

VECTOR_PARTITION_MIN: int = 64          # Minimum vectors for partitioning
VECTOR_DEFAULT_PARTITIONS: int = 4      # Default partition count

MATRIX_PARTITION_MIN: int = 128         # Minimum dimension for partitioning
MATRIX_DEFAULT_PARTITIONS: int = 4      # Default quadrant blocks

# -----------------------------------------------------------------------


@dataclass(frozen=True)
class MeshConfig:
    """
    Static mesh configuration.

    Phase 2: single-node, deterministic, bounded.
    """
    mesh_enabled: bool = False
    node_ids: tuple[str, ...] = ("local-0",)
    vector_partition_min: int = VECTOR_PARTITION_MIN
    vector_default_partitions: int = VECTOR_DEFAULT_PARTITIONS
    matrix_partition_min: int = MATRIX_PARTITION_MIN
    matrix_default_partitions: int = MATRIX_DEFAULT_PARTITIONS

    def is_vector_partitionable(self, vector_count: int) -> bool:
        """Check if a vector batch meets the minimum for partitioning."""
        return (
            self.mesh_enabled
            and vector_count >= self.vector_partition_min
        )

    def is_matrix_partitionable(self, dim: int) -> bool:
        """Check if a matrix meets the minimum dimension for partitioning."""
        return (
            self.mesh_enabled
            and dim >= self.matrix_partition_min
        )


# Default configuration instance — single-node, mesh disabled
DEFAULT_CONFIG = MeshConfig(mesh_enabled=False)
