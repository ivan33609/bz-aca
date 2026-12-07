# Carlonoscopen, LLC — Documentation Standard

**Document:** CLSC-DOC-STD-001
**Version:** 1.0
**Date:** 2026-04-05
**Status:** Approved
**Owner:** Carlonoscopen, LLC

---

## 1. Purpose

This document defines the standard documentation pattern for all
formal documents produced within Carlonoscopen, LLC product and
engineering workstreams. Documentation is part of the enterprise-grade
product control surface and must reflect ownership, legal posture,
and document governance appropriate to the work.

---

## 2. Document Classes

| Class | Code | Description | Examples |
|---|---|---|---|
| Architectural Governance | AG | Frozen rules, invariants, design constraints | Architectural invariants, design freezes |
| Canonical Handoff | CH | Capability definitions, integration guidance | Standard capability handoff |
| Provisioning | PV | Fork structure, project setup, baseline refs | Fork provisioning, frozen baseline ref |
| Validation Record | VR | Test results, acceptance evidence | Validation reports |
| Checkpoint | CP | Frozen state markers with integrity hashes | Gate checkpoints |
| Manifest | MF | Delivered artifact inventories | Gate manifests |
| Freeze Note | FN | Capability scope and label records | Mesh baseline freeze |
| Architectural Note | AN | Forward-looking design considerations | Hardware note, distributed compute note |
| Status Tracker | ST | Living progress documents | Fork status |
| Operator Documentation | OD | Usage guides, deployment guides | Standalone README |
| Documentation Standard | DS | This document class | This file |

---

## 3. Standard Header Block

All formal documents (classes AG, CH, PV, VR, CP, MF, FN, AN, DS)
must include a header block following this pattern:

```
---
© 2026 Carlonoscopen, LLC. All rights reserved.
PROPRIETARY AND CONFIDENTIAL — Internal use only.
Unauthorized disclosure, reproduction, or distribution is prohibited.

Document:    [Document title]
Class:       [Class code — e.g. VR, CP, MF]
Version:     [Version or revision number]
Date:        [Date]
Status:      [Status label — see §4]
Owner:       Carlonoscopen, LLC
Gate/Phase:  [Related gate or phase, if applicable]
---
```

### 3.1 Lighter Header (Status Trackers, Operator Docs)

Status trackers (ST) and operator documentation (OD) use a lighter
header that omits the proprietary notice but retains ownership:

```
---
© 2026 Carlonoscopen, LLC. All rights reserved.

Document:    [Title]
Class:       [ST or OD]
Version:     [Version]
Date:        [Date]
Status:      [Status label]
Owner:       Carlonoscopen, LLC
---
```

### 3.2 Source File Copyright

Python source files retain the existing one-line copyright header:

```python
# Copyright (c) 2026 Carlonoscopen, LLC. All rights reserved.
```

This is already applied to all source files and requires no change.

---

## 4. Status Labels

| Label | Meaning |
|---|---|
| Draft | Work in progress, not reviewed |
| Internal | Reviewed, internal use, not frozen |
| Approved | Reviewed and approved by operator directive |
| Frozen baseline | Approved and integrity-locked |
| Approved checkpoint | Gate checkpoint, integrity-locked |
| Validation record | Formal test evidence |
| Implementation artifact | Supporting engineering record |
| Operator documentation | End-user or operator guidance |
| Placeholder | Structure reserved, content pending |

---

## 5. Distribution Discipline

All formal documents are internal to Carlonoscopen, LLC unless
explicitly authorized for external disclosure. The proprietary
notice in the standard header block communicates this restriction.

Documents classified as Operator Documentation (OD) may be
distributed to authorized operators and deployment targets as
part of normal product delivery.

No document may be published, redistributed, or disclosed
externally without explicit written authorization from
Carlonoscopen, LLC.

---

## 6. Excluded from Formal Headers

The following file types do not require formal document headers:

- Python `__init__.py` files (one-line copyright is sufficient)
- Test files (one-line copyright is sufficient)
- Generated artifacts (build outputs, log files)
- `.pytest_cache` and other tooling artifacts

---

**End of documentation standard.**
