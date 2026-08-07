# Phase 8 final review record

Date: 2026-08-07

Phase 8 closed after independent mathematics/scope and engineering review,
including a second engineering repair cycle.  The first review found the
missing audit-E11 unlabeled colored-`K_{3,3}` research endpoint and seven
integration defects covering strict typing, repository confinement, finding
lifecycle evidence, staged no-write execution, isolated Python startup,
process/output containment, and the exact Plan-4 status map.  Re-review then
found that a descendant creating a new session could escape process-group-only
cleanup.  The final runner tracks Linux PID/start-time identities and adopted
descendants without signaling pre-existing children.

- `P8-MATH-FINAL` — clear, zero findings; closes `P8-MATH-F001`.
- `P8-ENG-FINAL` — clear, zero findings; closes `P8-ENG-F001` through
  `P8-ENG-F007`, including follow-up `P8-ENG-F006-R1`.

The exact Phase-8 acceptance command passed under its complete-state ledger:

```text
python verify_all.py --suite full --mode both
```

The four pinned external Phase-6 corpus objects were also fetched into a
temporary cache and passed the complete-corpus gate under normal and optimized
Python.  Their SHA-256 names and byte sizes were:

- `6a1445b377c9e8ccd2c393972162204d1cb48cafe237749f8e777394fffb695e.exp` — 997 bytes
- `6ef8c30ae29570e24435aeb7e268dff8263f63eedd75a5234e5db78b7429e6e1.exp` — 933 bytes
- `dc553d6a57a7c1df78489410a9512a9e08065576884ef86e113cdddff92ff87b.exp` — 1128 bytes
- `9d17465cc4b804c4d3de505b69323f82795a1a3615aa1f929fd1e7698d01ac54.exp` — 840 bytes

The optional `P5-THEOREMS` program and every research-registry endpoint remain
explicitly **OPEN**; finite engineering completion does not claim those
theorems.

Frozen implementation hashes reviewed before ledger transition:

- `verify_all.py`: `ab64b96bea5cf81a7ff5492407ed9d57b04aaa0cb1796083f3e8761fc036ca73`
- `validate_claims.py`: `54cf978f0ff50e6e2cf620c87bc1aceee3dfadf03e1d2750b7adad4a99aee32b`
- `phase7_checks.py`: `9262f27080a3edb6e1dc4beb8f42ddbe04bd4d46ee51ee09cb0aa9a83eb02229`
- `research-registry.md`: `30eb6c8f1f6217e0c81086391cbfdbad11090036547e6e485e2ca00ff0614582`
