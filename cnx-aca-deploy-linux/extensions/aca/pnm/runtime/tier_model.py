# Copyright (c) 2026 Carlonoscopen, LLC. All rights reserved.
"""
PNM Runtime — Memory Tier Model

Implements the memory hierarchy from RSP §9:
  VRAM (hot) → RAM (warm) → [SSD cold — Phase 4] → [ACA mesh — Phase 5]

Phase 3 implements VRAM and RAM tiers only.

Constraints enforced:
  - Hot-set constraint: M_hot ≤ M_VRAM (§9.2)
  - Prefetch condition: T_fetch ≤ T_compute_slack (§9.3)
"""

from __future__ import annotations

import time
import logging
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

logger = logging.getLogger(__name__)


class Tier(Enum):
    """Memory tier enumeration."""
    VRAM = "vram"   # Hot — bounded capacity, lowest latency
    RAM = "ram"     # Warm — larger capacity, higher latency
    SSD = "ssd"     # Cold — largest capacity, highest latency (Phase 4)


@dataclass
class TierConfig:
    """Configuration for a single memory tier."""
    tier: Tier
    capacity_slots: int         # Maximum number of phase states
    access_latency_ms: float    # Simulated access latency

    def __post_init__(self):
        if self.capacity_slots <= 0:
            raise ValueError(f"Tier {self.tier.value} capacity must be > 0")


@dataclass
class TierState:
    """Runtime state of a single tier."""
    config: TierConfig
    contents: dict[str, float] = field(default_factory=dict)
    # Maps state_id → insertion_timestamp

    @property
    def used(self) -> int:
        return len(self.contents)

    @property
    def available(self) -> int:
        return self.config.capacity_slots - self.used

    @property
    def full(self) -> bool:
        return self.used >= self.config.capacity_slots

    def contains(self, state_id: str) -> bool:
        return state_id in self.contents

    def insert(self, state_id: str) -> None:
        if self.full:
            raise RuntimeError(
                f"Tier {self.config.tier.value} is full "
                f"({self.used}/{self.config.capacity_slots})"
            )
        self.contents[state_id] = time.monotonic()

    def remove(self, state_id: str) -> None:
        if state_id not in self.contents:
            raise KeyError(f"State {state_id} not in tier {self.config.tier.value}")
        del self.contents[state_id]

    def oldest(self) -> str | None:
        """Return the state_id with the oldest insertion time (LRU candidate)."""
        if not self.contents:
            return None
        return min(self.contents, key=self.contents.get)

    def touch(self, state_id: str) -> None:
        """Update access time (for LRU tracking)."""
        if state_id in self.contents:
            self.contents[state_id] = time.monotonic()


@dataclass
class RuntimeConfig:
    """Configuration for the three-tier single-node runtime."""
    vram_slots: int = 16        # Hot tier capacity
    ram_slots: int = 64         # Warm tier capacity
    ssd_slots: int = 256        # Cold tier capacity (Phase 4)
    vram_latency_ms: float = 0.1
    ram_latency_ms: float = 1.0
    ssd_latency_ms: float = 10.0   # Cold tier — highest latency
    prefetch_budget_ms: float = 5.0   # Max time for prefetch
    ssd_enabled: bool = False   # Phase 4: opt-in cold tier

    def build_tiers(self) -> tuple[TierState, TierState]:
        """Build VRAM and RAM tiers (Phase 3 compatible)."""
        vram = TierState(config=TierConfig(Tier.VRAM, self.vram_slots, self.vram_latency_ms))
        ram = TierState(config=TierConfig(Tier.RAM, self.ram_slots, self.ram_latency_ms))
        return vram, ram

    def build_ssd_tier(self) -> TierState:
        """Build SSD cold tier (Phase 4)."""
        return TierState(config=TierConfig(Tier.SSD, self.ssd_slots, self.ssd_latency_ms))
