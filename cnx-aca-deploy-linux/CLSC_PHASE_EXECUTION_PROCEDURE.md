---
© 2026 Carlonoscopen, LLC. All rights reserved.
PROPRIETARY AND CONFIDENTIAL — Internal use only.
Unauthorized disclosure, reproduction, or distribution is prohibited.

Document:    Phase Execution Operating Procedure
Class:       DS (Documentation Standard)
Identifier:  CLSC-OPS-001
Version:     1.1
Date:        2026-04-06
Status:      Draft v1.1 — pending operator final approval
Owner:       Carlonoscopen, LLC
Scope:       All phase-gated development under the ACA PNM RSP program
---

# Phase Execution Operating Procedure

## CLSC-OPS-001 v1.1

---

## 1. Purpose

This document defines the mandatory operating procedure for all
phase-gated development work under the Carlonoscopen, LLC ACA
Phase-Native Memory (PNM) program and any related RSP-governed
workstreams.

The procedure ensures that every phase is implemented, reviewed,
reworked, verified, frozen, and delivered through a rigorous,
repeatable, auditable, and operationally complete cycle.

No phase may be considered complete unless all steps in this
procedure have been executed and all required artifacts have
been produced.

---

## 2. Phase Execution Cycle

Every phase follows this eight-step cycle in strict order.

```
Step 1  IMPLEMENT        Build deliverables per RSP phase scope
Step 2  DELIVER          Package and status summary to operator
Step 3  PEER REVIEW      Structured internal review against checklist
Step 4  PUBLISH FINDINGS Written review artifact delivered to operator
Step 5  REWORK           Resolve findings against review recommendations
Step 6  VERIFY           Rework summary and verification evidence delivered
Step 7  FREEZE           Operator approves freeze after reviewing evidence
Step 8  PACKAGE          Produce formal downloadable handoff package
```

No step may be skipped. No step may proceed before the prior
step is complete.

---

## 3. Global Rule — No Silent Failure

If any step in this procedure is incomplete, blocked, partial,
failed, or uncertain, that condition must be reported explicitly.
No step may proceed under the assumption that an unreported
condition is acceptable.

Every non-success condition must be reported with:

| Field | Requirement |
|---|---|
| **Status** | The current state of the step (e.g., blocked, partial, failed, uncertain) |
| **Reason** | What caused the condition |
| **Impact** | What is affected by this condition (downstream steps, freeze eligibility, baseline integrity) |
| **Next required action** | What must happen before the step can proceed or the condition can be resolved |

**Success must never be implied when success is not verified.**

This rule applies to every step in the execution cycle, every
item in the peer review checklist, every test execution, and
every artifact delivery. It applies equally to implementation,
review, rework, verification, and packaging.

Silent omission of a known issue is treated as a process
violation, not as a judgment call.

---

## 4. Step Definitions

### 4.1 Step 1 — Implement

Build all deliverables defined in the approved RSP phase scope.
Run the test suite. Produce the implementation package.

**Outputs:**
- Source code and deliverables for the phase
- Test suite execution results
- Implementation status summary

### 4.2 Step 2 — Deliver

Present the implementation package and status summary. This is
the raw deliverable before review — not a freeze candidate.

**Outputs:**
- Implementation package (source, tests, docs)
- Status summary with test counts and known issues
- Downloadable archive of current state

### 4.3 Step 3 — Peer Review

Conduct a structured internal peer review of the implementation
package against the standard review checklist (§5). The review
must be thorough, technically honest, and written for auditability.

The reviewer operates as a senior engineer performing a genuine
quality gate — not a rubber stamp.

**Outputs:**
- Completed review checklist
- Findings classified by severity
- Blocking and non-blocking recommendations

### 4.4 Step 4 — Publish Findings

Deliver the written peer review artifact to the operator. The
operator must be able to see the review findings before any
rework occurs and before any freeze decision is made.

**Outputs:**
- `PHASE_N_PEER_REVIEW.md` placed in the phase project folder
- Findings visible to operator before rework proceeds

### 4.5 Step 5 — Rework

Resolve all blocking findings identified in the peer review.
Address non-blocking recommendations where practical. Document
what was changed and why.

Rework must not silently expand the approved phase scope. Any
finding that implies scope expansion must be classified per §6.

**Outputs:**
- Reworked source code and deliverables
- Changes traceable to specific review findings

### 4.6 Step 6 — Verify

Confirm the reworked deliverable satisfies all peer review
recommendations classified as blocking. Run the full test suite
including regression against all prior frozen baselines. Produce
the verification evidence.

**Outputs:**
- `PHASE_N_REWORK_SUMMARY.md` — what changed, which findings addressed
- Full test results (current phase + regression)
- Confirmation that all blocking findings are resolved
- Confirmation that prior frozen baselines are clean

### 4.7 Step 7 — Freeze

The operator reviews the verification package and makes the
freeze decision. A phase may be frozen only when all conditions
in §8 are met.

**Outputs:**
- Operator freeze approval
- Freeze label applied

### 4.8 Step 8 — Package

Produce the formal downloadable handoff package. This is the
official frozen artifact for the phase. It must be complete,
reproducible, and self-contained.

**Outputs:**
- Formal downloadable archive (§9)
- Phase completion statement

---

## 5. Peer Review Checklist

Every phase review must evaluate the following categories. Each
category must receive an explicit pass, fail, or not-applicable
determination with supporting rationale.

### 5.1 RSP Scope and Contract Compliance

| Item | Check |
|---|---|
| 5.1.1 | All required outputs for this phase are delivered |
| 5.1.2 | No outputs are delivered that belong to a later phase |
| 5.1.3 | Interface contracts match the frozen Phase 0 baseline |
| 5.1.4 | Phase acceptance criteria are addressed |
| 5.1.5 | Non-goals remain respected — no prohibited claims or designs |

### 5.2 Architectural Invariant Preservation

| Item | Check |
|---|---|
| 5.2.1 | All 12 ACA architectural invariants are preserved |
| 5.2.2 | All 10 PNM engineering rules are preserved |
| 5.2.3 | Previously frozen baselines are not modified without authorization |
| 5.2.4 | Subsystem boundaries remain clean (no scope leakage) |
| 5.2.5 | Caller contracts remain frozen where applicable |

### 5.3 Correctness of Metrics, Validation, and Status Language

| Item | Check |
|---|---|
| 5.3.1 | Test counts are accurate and match actual execution |
| 5.3.2 | Metric implementations match their mathematical definitions |
| 5.3.3 | Status labels (passed, failed, skipped) are correctly applied |
| 5.3.4 | No overstatement of validated capability |
| 5.3.5 | Evidence boundary is explicit (validated / supported / not validated) |

### 5.4 Test Coverage and Edge Cases

| Item | Check |
|---|---|
| 5.4.1 | All required acceptance criteria have corresponding tests |
| 5.4.2 | Boundary conditions and edge cases are exercised |
| 5.4.3 | Degenerate inputs (zeros, NaN, extreme values) are handled |
| 5.4.4 | Regression tests cover all prior frozen baselines |
| 5.4.5 | Failure paths and refusal conditions are tested |
| 5.4.6 | Determinism and reproducibility are verified |

### 5.5 File Discipline, Naming, and Documentation

| Item | Check |
|---|---|
| 5.5.1 | File names follow established project conventions |
| 5.5.2 | Directory structure matches provisioning specification |
| 5.5.3 | Copyright headers are present on all source files |
| 5.5.4 | Formal documents follow CLSC documentation standard |
| 5.5.5 | Code docstrings are accurate and complete |
| 5.5.6 | Operator-facing documentation is clear and actionable |

### 5.6 Security, Fail-Closed, Recovery, and Rollback

| Item | Check |
|---|---|
| 5.6.1 | Fail-closed behavior is implemented where required |
| 5.6.2 | Refusal conditions are enforced and logged |
| 5.6.3 | No silent fallback to unsafe modes |
| 5.6.4 | Rollback to prior checkpoint is documented and feasible |
| 5.6.5 | No sensitive data in logs or metadata |

---

## 6. Scope Discipline During Rework

Peer review findings that imply work beyond the approved phase
scope must be explicitly classified as one of:

| Classification | Meaning | Action |
|---|---|---|
| **Mandatory for correctness** | Required to make the current phase sound | Implement during rework |
| **Recommended for later phase** | Valuable but belongs to a future phase | Record in review, defer |
| **Optional enhancement** | Nice-to-have, outside current scope | Record in review, defer |

The rework step must not introduce features, interfaces, or
capabilities that are not part of the approved phase scope
unless classified as mandatory for correctness.

---

## 7. Review Artifact Format

Each phase peer review must produce a document named
`PHASE_N_PEER_REVIEW.md` (where N is the phase number) placed
in the phase project folder.

The review artifact must contain:

| Section | Content |
|---|---|
| Header | Standard CLSC document header (class: VR) |
| Scope | What was reviewed (files, tests, docs) |
| Checklist results | Pass/fail/N-A for each item in §5 |
| Findings — blocking | Issues that must be resolved before freeze |
| Findings — non-blocking | Recommendations that should be addressed |
| Open risks | Known risks, assumptions, or uncertainties |
| Follow-up items | Deferred items for later phases |
| Rework scope classification | Per §6 for any scope-adjacent findings |
| Recommendation | Proceed to rework / major rework required / reject |

---

## 8. Freeze Criteria

A phase may be frozen only when **all** of the following are true:

| # | Criterion |
|---|---|
| F-1 | All blocking peer review findings are resolved |
| F-2 | All verification checks pass (current phase tests) |
| F-3 | All prior frozen baselines remain clean (regression) |
| F-4 | The rework summary documents what changed and why |
| F-5 | The full checkpoint package is complete (manifest, validation report, integrity hashes) |
| F-6 | Rollback guidance to the prior checkpoint is documented |
| F-7 | The operator has reviewed the evidence and approved the freeze |

### 8.1 No Freeze by Silence or Assumption

Freeze requires **affirmative operator approval**. The following
must never be interpreted as approval or successful completion:

- Lack of objection
- Lack of comment
- Lack of reported issues
- Passage of time without response
- Absence of explicit rejection

If the operator has not affirmatively stated that the phase is
approved for freeze, the phase is not frozen. This rule has no
exceptions.

---

## 9. Formal Downloadable Handoff Package

Each frozen phase must produce a formal downloadable archive
that serves as the official frozen artifact. The package must
be complete, reproducible, and self-contained.

### 9.1 Required Contents

| Item | Description |
|---|---|
| Phase project folder | All implementation, review, and freeze materials |
| Source changes | All source code and deliverables for this phase |
| Status summary | Current state with test counts and gate status |
| Peer review artifact | `PHASE_N_PEER_REVIEW.md` |
| Rework summary | `PHASE_N_REWORK_SUMMARY.md` |
| Validation report | `PHASE_N_VALIDATION_REPORT.md` with full results |
| Manifest | `PHASE_N_MANIFEST.md` with file inventory |
| Integrity hashes | Per-file MD5 or SHA hashes for all delivered files |
| Rollback guidance | Explicit instructions to revert to prior checkpoint |
| Freeze label | Named freeze tag (e.g., `PHASE_1_MATH_KERNEL_FROZEN`) |
| Completion statement | Formal statement that the phase is verified and frozen |

### 9.2 Package Naming

```
cnx-aca-fork-phase-N-frozen.tar.gz
```

### 9.3 Completeness Rule

"Phase complete" means:
1. Phase verified against all acceptance criteria
2. Phase frozen with operator approval
3. Formal downloadable handoff package produced and delivered

All three conditions must be true. If any is missing, the phase
is not complete.

---

## 10. Phase Project Folder Structure

Each phase must maintain an organized project folder so the full
lifecycle is self-contained and auditable.

```
phase_N/
  PHASE_N_SCOPE.md                  ← Approved scope for this phase
  PHASE_N_PEER_REVIEW.md            ← Peer review findings
  PHASE_N_REWORK_SUMMARY.md         ← What changed during rework
  PHASE_N_VALIDATION_REPORT.md      ← Test results and acceptance evidence
  PHASE_N_MANIFEST.md               ← Delivered artifact inventory
  PHASE_N_CHECKPOINT.md             ← Integrity hashes and rollback guidance
  PHASE_N_COMPLETION.md             ← Formal completion statement
  src/                              ← Source deliverables (or references)
  tests/                            ← Test files (or references)
```

Phase history must be inspectable later without reconstructing
context from chat transcripts.

---

## 11. Applicability

### 11.1 Primary Scope

This procedure is the mandatory operating standard for all
phase-gated development under the Carlonoscopen, LLC ACA
Phase-Native Memory (PNM) RSP program. In this context, the
full procedure applies without exception, including the formal
downloadable handoff package requirement.

This procedure applies to:

- All phases of the ACA PNM program (Phase 0 through Phase 8)
- Any additional phase-gated work added to the RSP program
- Any retroactive review of previously delivered phases if
  directed by operator

### 11.2 Derived Use in Lighter Environments

This procedure may be adopted or adapted for use in lighter
operational environments (such as OpenClaw-managed in-place
project work) where the core discipline — structured review,
visible findings, rework, verification, and affirmative freeze
— is valuable, but where the operating context already preserves
project state in a governed environment.

In such environments, a derived variant may be defined by
operator directive in which the official frozen artifact is the
assigned phase folder at its recorded file location, rather than
a downloadable archive. The derived variant must still satisfy
all other requirements of this procedure.

### 11.3 Exclusions

This procedure does not apply to:

- Informal exploration or prototyping outside the RSP program
- Operator communications and status updates
- Chat-level discussion and planning

---

## 12. Environment-Specific Packaging Exception

For systems that already preserve the complete project folder
in a governed environment with integrity controls, the formal
handoff packaging requirement (§9) may be satisfied by:

1. A complete frozen phase folder at its governed location
2. A manifest listing all delivered files with integrity hashes
3. A checkpoint document with rollback guidance
4. A completion statement confirming the phase is verified and frozen

In this case, a downloadable archive (`.tar.gz`) is not required
unless explicitly requested by the operator or unless the frozen
artifact must be transferred to an environment outside the
governed project location.

This exception does not reduce any other requirement of this
procedure. The phase folder must still contain all required
artifacts (§10), all freeze criteria (§8) must still be met,
and the no-silent-failure rule (§3) still applies.

---

## 13. Version History

| Version | Date | Change |
|---|---|---|
| 1.0 | 2026-04-06 | Initial draft |
| 1.1 | 2026-04-06 | Added no-silent-failure rule (§3), affirmative freeze approval (§8.1), expanded applicability (§11), environment-specific packaging exception (§12) |

---

## 14. Amendment

This procedure may be amended only by operator directive. Any
amendment must be documented, versioned, and reflected in this
document before taking effect.

---

**End of operating procedure.**

**Status:** Draft v1.1 — pending operator final approval before first application.

**v1.1 amendments (from v1.0):**
1. Added §3 — Global "no silent failure" rule with mandatory reporting structure
2. Added §8.1 — Affirmative freeze approval rule (no freeze by silence or assumption)
3. Expanded §11 — Explicit primary scope (ACA PNM RSP) with derived-use provision for lighter environments
4. Added §12 — Environment-specific packaging exception for governed project locations
