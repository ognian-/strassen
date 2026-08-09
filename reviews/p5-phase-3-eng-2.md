# Plan 5 Phase 3 engineering review — round 2

Review ID: `P5A-P3-ENG-2`  
Reviewer: `/root/phase3_eng_review`  
Deliverable: `P5A-TRANSITION-PRESENTATION`  
Outcome: **CLEAR**  
Counts: 0 blockers, 0 majors, 0 minors

## Final disposition

The repaired frozen Phase-3 candidate is engineering-clear. This review found
no new defect and closes exactly these three round-1 findings:

- `P5A3-ENG-001`
- `P5A3-ENG-002`
- `P5A3-ENG-003`

No other finding is closed, reopened, or created by this review.

## Finding closure

- `P5A3-ENG-001` is closed. `verify_bridge_record` now admits only an exact
  tuple of at most 936 exact integers, rejects zero and coordinates outside the
  1,000-dimensional gadget module, and requires every word to occur in the
  pinned atom table. For all four chartable branches it independently rebuilds
  the source and target chart states and requires the XOR of the complete word
  to equal their difference. Independent probes rejected zero,
  `1 << 1000`, an in-range unregistered value, a registered atom for the wrong
  endpoints, a multiword wrong XOR, a list, a tuple subclass, a Boolean, a
  hostile object, and a 937-word input, all as `RelationBridgeError`. All seven
  canonical records still verify.
- `P5A3-ENG-002` is closed. `_trusted_atom_table`,
  `_trusted_transition_bundle`, and `_trusted_signed_lift_certificate` perform
  complete fixed-size, primitive-first validation before equality, hashing,
  shifting, indexing, set construction, or arithmetic. They reconstruct
  trusted primitive-only dataclasses before certificate comparison. An
  independent matrix substituted both Boolean aliases and hostile
  equality/hash/index objects at atom coordinates, pivot and nonpivot indices,
  reconstruction masks, path words, all three signed-variant scalars, all four
  lifted-atom scalar fields, both occurrence fields, aggregate work, complete
  variant/lift objects, and occurrence containers/objects. Every mutation
  raised only `TransitionVerificationError`; a negative occurrence row also
  raised the declared error rather than leaking `OverflowError`.
- `P5A3-ENG-003` is closed. `signed_lift_certificate` accepts either `None` or
  an exact tuple override; the override passes through the fixed 34,500-row
  atom schema before any value comparison. Oversized and infinite
  caller-controlled iterators were rejected as `TransitionVerificationError`
  with exactly zero pulls. The exact canonical tuple override produced all
  34,500 lifts, while a 34,501-row exact tuple was rejected immediately by its
  fixed-length admission check.

## Independent engineering evidence

- `python p5_phase3_checks.py` — PASS, ending with
  `P5 PHASE 3 CHECKS PASS` in 30.730 seconds.
- `python -O p5_phase3_checks.py` — PASS, ending with
  `P5 PHASE 3 CHECKS PASS` in 30.753 seconds.
- Those gates also passed the prior `phase4_checks.py` and registry validators
  in normal and optimized modes, preserved the signed Phase-2 prerequisite,
  kept Phase 3 in progress and unsigned, and kept every Phase-4-or-later Plan-5
  deliverable pending and empty.
- Independent bridge mutations covered exact container/scalar admission,
  nonzero and coordinate bounds, pinned membership, endpoint XOR, and the word
  length cap. No caller-controlled equality or hash method ran.
- Independent transition/signed-certificate mutations covered the full nested
  primitive schema, including fields not individually exercised by the
  acceptance script. Every reviewed malformed input normalized to
  `TransitionVerificationError`.
- Independent stale-input probes rejected a changed transition report with
  both its stale digest and a refreshed digest against the canonical expected
  report, a report symlink, one-bit atom and path fixtures under their stale
  hashes, and an atom-fixture symlink. The report depth, node, and integer-digit
  caps rejected their first over-cap probes. Per-atom signing work 513 and
  aggregate work 8,000,001 were rejected; canonical aggregate work is 364,656.
- Both pretty-printed evidence files reproduced byte-for-byte from fresh
  computations. Their SHA-256 values equal the frozen constants below.
- Across `PYTHONHASHSEED=0` and `1`, in normal and optimized execution,
  `transition_presentation.py` stdout had the identical SHA-256
  `4b40654b36a65fa1521a79efc8cc8c844fff14ba71930ffee2b63725509f27e1`,
  and `relation_bridges.py` stdout had the identical SHA-256
  `21987a9c9934a669b54384161bad66ba26b93a8eec62401949c356cd1c1b47d1`.
- Importing `transition_presentation`, `relation_bridges`, and
  `p5_phase3_checks` with bytecode writes disabled produced zero output. The
  reviewed files contain no executable `assert`; `git diff --check` passed.
- Per the review assignment, the full manifest was not rerun. The signed Phase
  3 gates and the targeted adversarial corpus above are the authorization basis
  for this engineering re-review.

## Frozen candidate authorization

The exact reviewed candidate hashes are:

- `dc2a4db639da7ed0c3b3e96d3dac49853a6a19205c9d762fe95cc4f7f4ca3f9f`
  (`transition_presentation.py`);
- `a9d1998b889c5bb4517f2eb9674c042397143c3ff13ed4416f2b17b1a26ddb8c`
  (`transition_presentation.md`);
- `c04946ff5964d3523024af271c7b9731feb350cc26bb5aaa20ffaa0f667e342c`
  (`relation_bridges.py`);
- `97963ae33bccab8585309c0abe4185a625004fe36d130cdc5c0170b0a86a997e`
  (`p5_phase3_checks.py`);
- `5e42c8ed346ef68b43773af4c17be03fcdba022497240972c25af8521f857b25`
  (`evidence/p5-phase-3-transition-presentation.json`);
- `e088fe223d7851018500cbbb358a48ceecbc0b02ee0057a0de0f2ef285315748`
  (`evidence/p5-phase-3-relation-bridges.json`);
- `50f080696c254a85da11d24261b4f088e40111d73250443f0a019054a07763df`
  (`plan-5.md`);
- `783a3fd65379060eb1d053ae3cc46ca19ab63e2cf846bd978695a1257f4f452e`
  (`claims_registry.json`);
- `839b9b3b0e2d33a73d7868f3b3a3ab4c792a724c4f8ec8dbddd3f7d4664b1e9e`
  (`registry_taxonomy.json`);
- `471a168a38490d739596c76d8157848c37a549bdd9cc565e20dc51496fc486d9`
  (`research-registry.md`); and
- `e5bc32ac561cadf1e6ccb950006cd5c32207029a2cd1a9f8dac631a90877c0ec`
  (`historical_threads.json`).

This review authorizes the final Phase-3 engineering signature for exactly
that frozen candidate. It does not itself edit the central review, finding,
evidence, or implementation-status ledgers, and Phase 4 remains unauthorized
until every independent Phase-3 review and lifecycle gate is registered.

## Proposed central review record

```json
{
  "id": "P5A-P3-ENG-2",
  "phase": 3,
  "role": "engineering",
  "reviewer": "/root/phase3_eng_review",
  "outcome": "clear",
  "counts": {"blockers": 0, "majors": 0, "minors": 0},
  "reviewed_deliverables": ["P5A-TRANSITION-PRESENTATION"],
  "findings": [],
  "closes": ["P5A3-ENG-001", "P5A3-ENG-002", "P5A3-ENG-003"]
}
```

Proposed finding-domain event, sequence 50 after the independently assigned
sequence-49 mathematics event:

```json
{
  "sequence": 50,
  "event": "closed",
  "phase": 3,
  "role": "engineering",
  "reviewed_deliverables": ["P5A-TRANSITION-PRESENTATION"],
  "review_id": "P5A-P3-ENG-2",
  "finding_ids": ["P5A3-ENG-001", "P5A3-ENG-002", "P5A3-ENG-003"],
  "disposition": "closed"
}
```
