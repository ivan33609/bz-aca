---
© 2026 Carlonoscopen, LLC. All rights reserved.
PROPRIETARY AND CONFIDENTIAL — Internal use only.

Document:    Configuration and Validation Guide
Version:     1.0
Date:        2026-04-06
Owner:       Carlonoscopen, LLC
---

# Configuration and Validation Guide

## DeploymentConfig

| Parameter | Default | Validation |
|---|---|---|
| vram_slots | 16 | Must be > 0 |
| ram_slots | 64 | Must be > 0 |
| ssd_slots | 256 | Must be > 0 (when enabled) |
| ssd_enabled | False | Boolean |
| mesh_enabled | False | Boolean |
| tmte_enabled | True | Boolean |
| hre_enabled | True | Boolean |
| audit_enabled | True | Boolean |
| max_states | 10000 | Must be > 0 |

Call config.validate() before use. Returns list of errors (empty = valid).

## RuntimeConfig

| Parameter | Default | Purpose |
|---|---|---|
| vram_latency_ms | 0.1 | Configuration metadata |
| ram_latency_ms | 1.0 | Configuration metadata |
| ssd_latency_ms | 10.0 | Configuration metadata |
| prefetch_budget_ms | 5.0 | Max time for prefetch operation |

## TMTEWeights

| Weight | Default | Purpose |
|---|---|---|
| w_quality | 1.0 | Task utility importance |
| w_latency | 0.3 | Latency cost importance |
| w_materialization | 0.4 | Memory movement cost |
| w_risk | 0.3 | Reconstruction risk |

## RefusalThresholds

| Threshold | Default | Purpose |
|---|---|---|
| max_reconstruction_error | 1e-3 | Approximate mode ceiling |
| min_coherence | -0.5 | Minimum admissible coherence |
| max_drift | 0.5 | Maximum drift from reference |
| require_provenance | True | Refuse if provenance missing |

## Validation Suite

Run: AcceptanceSuite.run(seed=42). Deterministic — same seed always produces same result.
