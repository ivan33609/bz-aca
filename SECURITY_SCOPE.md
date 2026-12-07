# BZ-PUF Security Scope

## Overview

The BZ-PUF provides attestation through **physical entropy**, not
computational hardness. This document clarifies what the PUF
protects, what it does not protect, and how it complements
existing cryptographic infrastructure.

## What BZ-PUF Protects

| Property | Mechanism |
|----------|-----------|
| Device identity | PUF-derived key from physical entropy |
| Session integrity | Coherence-attested handshake (SHA-256 over C, phi, ts) |
| Telemetry authenticity | PUF signature on each packet |
| Replay resistance | Timestamp + skew window (3s) |
| Coherence verification | C >= 0.94 threshold |

## Post-Computational Security

BZ-PUF security is **independent of computational hardness**:

| Threat | RSA/ECC | BZ-PUF |
|--------|---------|---------|
| P = NP | Breaks | Survives |
| Quantum (Shor) | Breaks | Survives |
| SAT in P (BZ conditional) | Breaks (indirect) | Survives |

The PUF operates at the **physical layer**:
- Unclonability from manufacturing entropy
- Coherence attestation from measured C and phi
- No dependence on factoring, discrete log, or SAT complexity

## Relationship to BZ P vs NP Framework

The BZ conditional theorem targets **SAT specifically**.
The BZ-PUF is **orthogonal** to this chain:
- PUF security does not use SAT, factoring, or discrete log
- PUF uses physical unclonability
- PUF survives regardless of P vs NP outcome

## Complementary Architecture

Application Layer:    User authentication, API access
Cryptographic Layer:  RSA/ECC (breaks if P=NP or quantum)
Physical Layer:       BZ-PUF (survives P=NP and quantum)
Hardware:             RTX 3070 Ti / future graphene-BN ASIC

## Patent

USPTO 63/906,296 (pending)

## Contact

Ivan Silva, Carlonoscopen LLC
ORCID: 0009-0005-2284-8891
