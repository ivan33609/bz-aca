# Copyright (c) 2026 Carlonoscopen, LLC. All rights reserved.
"""
PNM Runtime — Single-Node RAM-Tier Runtime Engine

Integrates the Phase 1 kernel and Phase 2 codec into a runtime
with VRAM (hot) and RAM (warm) tiers.

Components:
  - Working-set tracker: monitors which states are hot vs warm
  - Materialization scheduler: decides when to materialize
  - Prefetch logic: promotes warm→hot before access
  - Eviction policy: LRU-based demotion hot→warm
  - Observability: metrics and trace output

Constraints:
  - M_hot ≤ M_VRAM (§9.2) — enforced by tier capacity
  - T_fetch ≤ T_compute_slack (§9.3) — checked per prefetch
  - No uncontrolled thrashing — tracked and reported
"""

from __future__ import annotations

import time
import logging
from dataclasses import dataclass, field
from typing import Any

import numpy as np

from ..kernel.state_engine import PhaseStateV1, PhaseKernel
from ..codec.codec_v1 import encode, decode_exact, decode_approximate, EncodedPayload
from ..metrics.coherence import compute_all_metrics
from .tier_model import Tier, TierState, RuntimeConfig

logger = logging.getLogger(__name__)


# -------------------------------------------------------------------
# Trace / Observability
# -------------------------------------------------------------------

@dataclass(frozen=True)
class RuntimeEvent:
    """Single observable event in the runtime."""
    timestamp: float
    event_type: str     # "place" | "promote" | "evict" | "materialize" | "prefetch" | "thrash_warning"
    state_id: str
    from_tier: str
    to_tier: str
    latency_ms: float
    detail: str = ""


@dataclass
class RuntimeMetrics:
    """Aggregated runtime observability metrics."""
    total_placements: int = 0
    total_promotions: int = 0
    total_evictions: int = 0
    total_materializations: int = 0
    total_prefetches: int = 0
    prefetch_hits: int = 0
    prefetch_misses: int = 0
    thrash_warnings: int = 0
    vram_high_watermark: int = 0
    ram_high_watermark: int = 0

    def to_dict(self) -> dict[str, int]:
        return {
            "total_placements": self.total_placements,
            "total_promotions": self.total_promotions,
            "total_evictions": self.total_evictions,
            "total_materializations": self.total_materializations,
            "total_prefetches": self.total_prefetches,
            "prefetch_hits": self.prefetch_hits,
            "prefetch_misses": self.prefetch_misses,
            "thrash_warnings": self.thrash_warnings,
            "vram_high_watermark": self.vram_high_watermark,
            "ram_high_watermark": self.ram_high_watermark,
        }


# -------------------------------------------------------------------
# Runtime Engine
# -------------------------------------------------------------------

class PNMRuntime:
    """
    Single-node runtime for phase-native memory.

    Manages a three-tier memory hierarchy:
      VRAM (hot) → RAM (warm) → SSD (cold, Phase 4)

    SSD is opt-in via config.ssd_enabled. When disabled, the
    runtime behaves identically to Phase 3 (two-tier).
    """

    def __init__(self, config: RuntimeConfig | None = None):
        self._config = config or RuntimeConfig()
        self._vram, self._ram = self._config.build_tiers()
        self._ssd: TierState | None = None
        if self._config.ssd_enabled:
            self._ssd = self._config.build_ssd_tier()
        self._store: dict[str, EncodedPayload] = {}  # All encoded states
        self._metrics = RuntimeMetrics()
        self._trace: list[RuntimeEvent] = []
        self._recent_evictions: list[tuple[str, float]] = []  # For thrash detection

    # --- Public API ---

    def place(
        self,
        state_id: str,
        data: np.ndarray,
        *,
        mode: str = "exact",
        provenance: str = "",
    ) -> dict[str, Any]:
        """
        Place data into the runtime as phase-native memory.

        Encodes via codec, stores payload, and places in the
        highest available tier (VRAM first, then RAM).
        """
        t0 = time.perf_counter()

        payload = encode(data, mode=mode, provenance=provenance, state_id=state_id)
        self._store[state_id] = payload

        # Place in VRAM if possible, else RAM, else SSD
        if not self._vram.full:
            self._vram.insert(state_id)
            target_tier = Tier.VRAM
        elif not self._ram.full:
            self._ram.insert(state_id)
            target_tier = Tier.RAM
        elif self._ssd is not None and not self._ssd.full:
            self._ssd.insert(state_id)
            target_tier = Tier.SSD
        elif self._ssd is not None:
            # All three tiers full — evict LRU from SSD, place there
            self._evict_from_ssd()
            self._ssd.insert(state_id)
            target_tier = Tier.SSD
        else:
            # No SSD — evict LRU from RAM, place there
            self._evict_from_ram()
            self._ram.insert(state_id)
            target_tier = Tier.RAM

        latency = (time.perf_counter() - t0) * 1000
        self._metrics.total_placements += 1
        self._update_watermarks()
        self._record_event("place", state_id, "none", target_tier.value, latency)

        return {"state_id": state_id, "tier": target_tier.value, "latency_ms": round(latency, 3)}

    def materialize(
        self,
        state_id: str,
        *,
        mode: str = "exact",
    ) -> dict[str, Any]:
        """
        Materialize a phase-native state back to conventional form.

        If the state is in RAM (warm), promotes to VRAM (hot) first
        via prefetch. Returns the decoded data.
        """
        t0 = time.perf_counter()

        if state_id not in self._store:
            return {"status": "error", "reason": "state_not_found", "state_id": state_id}

        # Prefetch: promote to VRAM if not already there
        if not self._vram.contains(state_id):
            if self._ram.contains(state_id):
                self._promote_to_vram(state_id)
            elif self._ssd is not None and self._ssd.contains(state_id):
                # Cold recovery: SSD → VRAM (skip RAM — direct promotion)
                self._promote_from_ssd_to_vram(state_id)
            else:
                return {"status": "error", "reason": "state_not_in_any_tier", "state_id": state_id}

        # Touch for LRU
        self._vram.touch(state_id)

        # Decode
        payload = self._store[state_id]
        if mode == "exact":
            data = decode_exact(payload)
        else:
            data = decode_approximate(payload)

        latency = (time.perf_counter() - t0) * 1000
        self._metrics.total_materializations += 1
        self._record_event("materialize", state_id, "vram", "output", latency, detail=f"mode={mode}")

        return {
            "status": "success",
            "state_id": state_id,
            "data": data,
            "mode": mode,
            "tier": "vram",
            "latency_ms": round(latency, 3),
        }

    def prefetch(self, state_id: str) -> dict[str, Any]:
        """
        Prefetch a state from RAM to VRAM (warm → hot).

        Checks the prefetch budget constraint (§9.3).
        """
        t0 = time.perf_counter()
        self._metrics.total_prefetches += 1

        if state_id not in self._store:
            self._metrics.prefetch_misses += 1
            return {"status": "miss", "reason": "state_not_found"}

        if self._vram.contains(state_id):
            self._metrics.prefetch_hits += 1
            self._vram.touch(state_id)
            return {"status": "already_hot", "state_id": state_id}

        if not self._ram.contains(state_id):
            # Check SSD cold tier
            if self._ssd is not None and self._ssd.contains(state_id):
                elapsed = (time.perf_counter() - t0) * 1000
                if elapsed > self._config.prefetch_budget_ms:
                    self._metrics.prefetch_misses += 1
                    return {"status": "budget_exceeded", "elapsed_ms": round(elapsed, 3)}
                self._promote_from_ssd_to_vram(state_id)
                latency = (time.perf_counter() - t0) * 1000
                self._metrics.prefetch_hits += 1
                self._record_event("prefetch", state_id, "ssd", "vram", latency, detail="cold_recovery")
                return {"status": "promoted_from_cold", "state_id": state_id, "latency_ms": round(latency, 3)}
            self._metrics.prefetch_misses += 1
            return {"status": "miss", "reason": "state_not_in_any_tier"}

        # Check prefetch budget
        elapsed = (time.perf_counter() - t0) * 1000
        if elapsed > self._config.prefetch_budget_ms:
            self._metrics.prefetch_misses += 1
            return {"status": "budget_exceeded", "elapsed_ms": round(elapsed, 3)}

        self._promote_to_vram(state_id)
        latency = (time.perf_counter() - t0) * 1000
        self._metrics.prefetch_hits += 1
        self._record_event("prefetch", state_id, "ram", "vram", latency)

        return {"status": "promoted", "state_id": state_id, "latency_ms": round(latency, 3)}

    def evict(self, state_id: str, *, reason: str = "explicit") -> dict[str, Any]:
        """Explicitly evict a state from all tiers."""
        evicted_from = "none"
        if self._vram.contains(state_id):
            self._vram.remove(state_id)
            evicted_from = "vram"
        elif self._ram.contains(state_id):
            self._ram.remove(state_id)
            evicted_from = "ram"
        elif self._ssd is not None and self._ssd.contains(state_id):
            self._ssd.remove(state_id)
            evicted_from = "ssd"

        if state_id in self._store:
            del self._store[state_id]

        self._metrics.total_evictions += 1
        self._record_event("evict", state_id, evicted_from, "none", 0.0, detail=reason)
        return {"state_id": state_id, "evicted_from": evicted_from, "reason": reason}

    def get_metrics(self) -> RuntimeMetrics:
        """Return current runtime observability metrics."""
        return self._metrics

    def get_trace(self) -> list[RuntimeEvent]:
        """Return the full event trace."""
        return list(self._trace)

    def tier_status(self) -> dict[str, Any]:
        """Return current tier occupancy."""
        status = {
            "vram": {"used": self._vram.used, "capacity": self._vram.config.capacity_slots},
            "ram": {"used": self._ram.used, "capacity": self._ram.config.capacity_slots},
            "total_stored": len(self._store),
        }
        if self._ssd is not None:
            status["ssd"] = {"used": self._ssd.used, "capacity": self._ssd.config.capacity_slots}
        return status

    # --- Internal mechanics ---

    def _promote_to_vram(self, state_id: str) -> None:
        """Promote a state from RAM to VRAM. Evicts VRAM LRU if needed."""
        if self._vram.full:
            self._evict_lru_from_vram()

        if self._ram.contains(state_id):
            self._ram.remove(state_id)

        self._vram.insert(state_id)
        self._metrics.total_promotions += 1
        self._update_watermarks()
        self._record_event("promote", state_id, "ram", "vram", 0.0)

    def _evict_lru_from_vram(self) -> None:
        """Evict the least recently used state from VRAM to RAM."""
        victim = self._vram.oldest()
        if victim is None:
            return

        self._vram.remove(victim)

        # Demote to RAM if RAM has space; otherwise drop from RAM LRU first
        if self._ram.full:
            self._evict_from_ram()
        self._ram.insert(victim)

        self._metrics.total_evictions += 1
        self._record_event("evict", victim, "vram", "ram", 0.0, detail="lru_demotion")
        self._check_thrashing(victim)

    def _evict_from_ram(self) -> None:
        """Evict the LRU state from RAM — demote to SSD if available, else drop."""
        victim = self._ram.oldest()
        if victim is None:
            return
        self._ram.remove(victim)

        if self._ssd is not None:
            # Demote to SSD cold tier instead of dropping
            if self._ssd.full:
                self._evict_from_ssd()
            self._ssd.insert(victim)
            self._metrics.total_evictions += 1
            self._record_event("evict", victim, "ram", "ssd", 0.0, detail="ram_to_ssd_demotion")
        else:
            # No SSD — drop from store
            if victim in self._store:
                del self._store[victim]
            self._metrics.total_evictions += 1
            self._record_event("evict", victim, "ram", "none", 0.0, detail="ram_lru_evict")

    def _evict_from_ssd(self) -> None:
        """Evict the LRU state from SSD entirely (final drop)."""
        if self._ssd is None:
            return
        victim = self._ssd.oldest()
        if victim is None:
            return
        self._ssd.remove(victim)
        if victim in self._store:
            del self._store[victim]
        self._metrics.total_evictions += 1
        self._record_event("evict", victim, "ssd", "none", 0.0, detail="ssd_lru_evict")

    def _promote_from_ssd_to_vram(self, state_id: str) -> None:
        """Promote a state from SSD cold tier directly to VRAM hot tier."""
        if self._ssd is None or not self._ssd.contains(state_id):
            return

        self._ssd.remove(state_id)

        # Make room in VRAM if needed
        if self._vram.full:
            self._evict_lru_from_vram()

        self._vram.insert(state_id)
        self._metrics.total_promotions += 1
        self._update_watermarks()
        self._record_event("promote", state_id, "ssd", "vram", 0.0, detail="cold_recovery")

    def _check_thrashing(self, state_id: str) -> None:
        """Detect if recent evictions suggest thrashing."""
        now = time.monotonic()
        self._recent_evictions.append((state_id, now))
        # Keep only last 2 seconds
        self._recent_evictions = [(s, t) for s, t in self._recent_evictions if now - t < 2.0]
        # Thrash if same state evicted >2 times in window
        count = sum(1 for s, _ in self._recent_evictions if s == state_id)
        if count > 2:
            self._metrics.thrash_warnings += 1
            self._record_event("thrash_warning", state_id, "vram", "ram", 0.0,
                               detail=f"evicted {count} times in 2s")
            logger.warning("PNM THRASH WARNING: %s evicted %d times in 2s", state_id, count)

    def _update_watermarks(self) -> None:
        self._metrics.vram_high_watermark = max(self._metrics.vram_high_watermark, self._vram.used)
        self._metrics.ram_high_watermark = max(self._metrics.ram_high_watermark, self._ram.used)

    def _record_event(
        self, event_type: str, state_id: str,
        from_tier: str, to_tier: str, latency_ms: float,
        detail: str = "",
    ) -> None:
        self._trace.append(RuntimeEvent(
            timestamp=time.monotonic(),
            event_type=event_type,
            state_id=state_id,
            from_tier=from_tier,
            to_tier=to_tier,
            latency_ms=round(latency_ms, 3),
            detail=detail,
        ))
