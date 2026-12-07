---
© 2026 Carlonoscopen, LLC. All rights reserved.

Document:    ACA Standalone — Usage Guide
Class:       OD (Operator Documentation)
Version:     1.0
Date:        2026-04-05
Status:      Operator documentation
Owner:       Carlonoscopen, LLC
---

# ACA Standalone — Usage Guide

## Overview

ACA Standalone provides bounded numerical compute operations
(vector similarity, dense matrix multiplication) as a local
compute feature without requiring the CNX platform.

This is a **bounded compute feature**, not a general-purpose
service or broad platform.

## Usage

```python
from aca_standalone.aca_standalone_entry import ACAStandalone
import numpy as np

aca = ACAStandalone()

# Preflight (optional — auto-runs on first compute call)
print(aca.preflight())

# Vector similarity
query = np.random.randn(128)
corpus = np.random.randn(1000, 128)
result = aca.vector_similarity_batch(query, corpus, top_k=10)
print(result["status"], result["mode"])

# Matrix multiplication
a = np.random.randn(256, 256)
b = np.random.randn(256, 256)
result = aca.dense_matrix_multiply(a, b)
print(result["status"], result["mode"])
```

## Contract

Every call returns:
```python
{
    "status": "success" | "unavailable",
    "data": <result> | None,
    "mode": "cpu" | "gpu",
    "latency_ms": float,
    "fallback_used": bool,
}
```

## Requirements

- Python 3.10+
- NumPy
- CuPy (optional, for GPU tier)
