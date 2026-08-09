# Plan 5 Phase 5 engineering review — round 2

Review ID: `P5A-P5-ENG-2`  
Reviewer: `/root/phase5_eng_review`  
Deliverable: `P5A-DIAGRAM-MATROID`  
Outcome: **CLEAR**  
Counts: 0 blockers, 0 majors, 0 minors

## Final disposition

The repaired frozen Phase-5 candidate is engineering-clear.  This review
opens no new finding and closes exactly the six engineering findings from
round 1:

- `P5A5-ENG-001`
- `P5A5-ENG-002`
- `P5A5-ENG-003`
- `P5A5-ENG-004`
- `P5A5-ENG-005`
- `P5A5-ENG-006`

No mathematics/scope finding is dispositioned by this engineering review.

## Finding closure

- `P5A5-ENG-001` is closed.  The standalone shape verifier now requires
  exact typed storage throughout the diagram, a lowercase hexadecimal SHA-256,
  the complete strand/slot-vertex bijection, bounded chart coordinates,
  exact cancelling coefficient witnesses, coefficient-derived cover/sign
  pairs, canonical rotations and arc labels, four exact ports per crossing,
  and an aligned twice-used PD domain.  `to_data()` passes through that
  verifier.  Independent normal and optimized probes rejected a nonhex digest,
  duplicated/omitted vertex, out-of-range tensor coordinate, one-entry cover
  tuple, one-entry component pair, and Boolean PD port.  Every malformed probe,
  including export, raised only `WiringDiagramError`.
- `P5A5-ENG-002` is closed.  Source admission exact-gates
  `Decomposition`, `TensorSpace`, `BaseRing`, factor spaces, terms, tuples, and
  rational primitives before rebuilding a trusted exact-Q source.  Numerator
  and denominator admission is capped at 256 bits; the derived expanded
  coefficient ceiling is 768 bits; presentations are capped at 64 slots; all
  excluded inputs are named in the unexplored constructor frontier.  A hostile
  `BaseRing` subclass was rejected with none of its equality, zero-test, or
  serialization hooks called.  The exact 256-bit boundary was accepted, while
  the first over-bit integer, rational numerator, and rational denominator were
  rejected as `WiringDiagramError` in both modes.
- `P5A5-ENG-003` is closed.  The syzygy fixture has a fixed SHA-256 and a
  1,000,000-byte ceiling.  Its loader performs pre-open `lstat`, rejects
  nonregular files and symlinks, opens no-follow, reconciles post-open
  type/inode/size, reads through a cap-plus-one descriptor loop, verifies the
  digest before parsing, and applies strict ASCII JSON duplicate, float,
  nonfinite, integer-digit, depth, node, cardinality, ordering, and element
  bounds.  The canonical report persists the fixture hash and every parser
  cap.  Independent probes confirmed that an oversized file is rejected
  before `open` and that a symlink is rejected; the acceptance corpus also
  rejects hash, integer, depth, node, and safe-open race mutations in normal
  and optimized modes.
- `P5A5-ENG-004` is closed.  The central prerequisite loader now gives
  terminal records a 65,536-byte cap and certificates a 262,144-byte cap,
  with 24-digit integer, depth-48, and 25,000-node JSON ceilings.  It uses the
  same regular-file/no-symlink/no-follow/inode-and-size-reconciled bounded read
  pattern and rejects duplicate keys, floats, nonfinite values, oversized
  integers, excess depth/nodes, and non-ASCII or malformed JSON.  Hash,
  schema, path, fixture quarantine, reviewer, terminal, phase, deliverable,
  and certificate bindings remain enforced.  Independent probes confirmed
  pre-open rejection of an oversized terminal document and rejection of a
  symlink, duplicate key, float, `NaN`, and over-digit integer in both modes;
  committed tests also exercise depth, node, override, and path-swap races.
- `P5A5-ENG-005` is closed.  The constructor contract now literally binds
  at most 128 admitted presentations and the unadmitted preflight witness 129;
  the orbit contract literally binds at most 4,096 characters and prohibits
  partial admission of the first crossing orbit.  Those same strings occur in
  the taxonomy and every matching coverage entry, while report fields bind
  the operational values 128/129 and 4,096.  Mutations to 127/129 and
  4,095/4,097 are rejected even when the surrounding prose remains unchanged.
- `P5A5-ENG-006` is closed.  The central taxonomy validator couples a null
  prerequisite deferral only to pending/in-progress Phase 5 and requires a
  typed prerequisite deferral once the deliverable is complete.  The signed
  branch binds constructor `EXP_INCONCLUSIVE`, the exact terminal-record and
  certificate hashes, identical deferral/terminal review IDs, two independent
  clear Phase-5 reviewers in mathematics/scope and engineering roles, and no
  correspondence attempt terminal.  Independent normal and optimized probes
  rejected the otherwise unchanged complete-with-null state.  The committed
  corpus additionally accepts the fully bound synthetic completion and rejects
  premature-deferral, wrong-terminal, and wrong-review-pair mutations.

## Remaining Phase-5 engineering audit

- The repaired constructor builds one strand and fatgraph vertex per Brent
  slot and emits a virtual crossing only for a shared expanded tensor cell
  with an exact, deterministic, nonreused opposite-coefficient pair.  Naive Q
  reconstructs with zero crossings and Strassen Q with twelve.  Disjoint
  one-factor overlap, reinforcing overlap, coordinate, coefficient, sign,
  vertex, crossing, and PD mutations are all rejected.  The 128-member
  production prefix is source-bound and semantically reverified before its
  honest `EXP_INCONCLUSIVE` ledger is emitted.
- All ten post-Phase-2 rewrite kinds remain present in exact order, including
  both hub operations.  The move-correspondence target remains uninstantiated,
  unexecuted, OPEN, and without an attempt terminal.  No knot class,
  Reidemeister result, alternative-constructor result, or framework retirement
  is claimed.
- The represented epsilon matroid remains an exact 1,000-element rank-64
  GF(2) object with reconciled rank oracles.  Greene inputs remain separated as
  `(S^perp,M(epsilon))` and `(S,M*(epsilon))`; no affine-coset count enters the
  computation.  The syzygy slice is exactly
  `(W0,...,W4)=(1,0,0,3000,31500)`, the row-code branch asserts only `W0=1`,
  and all remaining shells stay ledgered and unresolved.
- The complete-orbit run admits 268 whole G16 orbits containing 4,089
  characters, records the first unadmitted orbit, and reconciles the exact
  complement against Burnside without promoting its observed histogram.  The
  exact F7 certificate still rejects the declared graphic `M(epsilon)`
  convention only; cographic, link-polynomial, knot, and later-chain claims
  remain outside that `THM-NEG` result.
- The canonical report and both coverage ledgers reproduce byte-for-byte from
  fresh computation and pass strict bounded reads, fixed SHA-256 pins, ordered
  recursive schema matching, and hostile mutation tests.  The repaired tests
  did not change any reviewed byte during execution.
- The status remains exactly Phase 5 `in_progress` and unsigned, with empty
  aggregate evidence/review IDs and a null correspondence deferral.  Phase 4
  remains the exact signed prerequisite; Phases 6 and 7 remain pending and
  empty.  Claims, taxonomy, research prose, and historical backlinks preserve
  the exact-Q constructor scope, GF(2) matroid scope, legal terminal states,
  OPEN parents, and no-promotion boundaries.

## Commands and results

- `python p5_phase5_checks.py` — PASS, ending with
  `P5 PHASE 5 CHECKS PASS`.
- `python -O p5_phase5_checks.py` — PASS, ending with
  `P5 PHASE 5 CHECKS PASS`.
- `python validate_claims.py` — PASS, reporting 23 live claims.
- `python -O validate_claims.py` — PASS, reporting 23 live claims.
- Independent `P5A5-ENG-001` through `006` adversarial probes — PASS in both
  normal and optimized modes.  These additionally verified zero hostile-ring
  dispatch and zero file opens before both oversized-file rejections.
- `python verify_all.py --suite full --mode both` — PASS for every normal and
  optimized manifest entry, ending with
  `verification manifest: PASS (full, both)`.
- `python -m py_compile wiring_diagram.py matroid_polynomial.py
  p5_phase5_checks.py validate_claims.py` — PASS.
- `git diff --check` — PASS.
- Pre/post SHA-256 comparison of every reviewed Phase-5 candidate artifact and
  pinned fixture — identical.

## Frozen candidate authorization

The principal exact reviewed SHA-256 values are:

- `50f080696c254a85da11d24261b4f088e40111d73250443f0a019054a07763df`
  (`plan-5.md`);
- `7175363ea67e624b3c315b304dc915b965e712928abdb94b6b52591a3a000fef`
  (`wiring_diagram.py`);
- `fc646a6c1ab42369a9d90de0735346089512dee7786c20acae0f87cc04dd2bb9`
  (`wiring_diagram.md`);
- `b1eb079097ad80f3f966b91979960c580e0abb35e35e336a6ad88ef3855fa542`
  (`diagram_coverage.json`);
- `f9eb6b56d2e5913780483f1fee23f940522a6c5f9e7d03adf86c9b468fb934fe`
  (`matroid_polynomial.py`);
- `7ad8462e4803d622f1ef1f4159a3e4c2e0c769367fbe895472630e0130fc29cb`
  (`matroid_polynomial.md`);
- `bf593125b1fdd6456d2cf815616ba2d61a368fe7e91c843f652bd28910897089`
  (`matroid_coverage.json`);
- `246e889c2b38019b800a0a78884c4ac96af08567033bf090ec9639b341d40e92`
  (`p5_phase5_checks.py`);
- `874496d9a67539f553276162f0305b83d02d00d96ede13c01568cbba6e0be4b0`
  (`p5_phase4_checks.py`);
- `2772a3859578e766095b093d340f1d9c33e4f4dda64a0b3134ed59aeff7093a4`
  (`evidence/p5-phase-5-diagram-matroid.json`);
- `13e39fdf323a4a70b491e63378841f6660f521156450a78e73dd1dc0d14e955d`
  (`u2_syzygies_w4.json`);
- `3cc45ab4235a6e90958d7ad0b86dfede257fa976cd264083a6f64dfdf75dcbc4`
  (`claims_registry.json`);
- `bb47b902f4f61844c56580505a5762b546b4c34903392f08200f4de9d31961e9`
  (`registry_taxonomy.json`);
- `2e7b2ac0f2383131fd8b857d8d588d4b02fa6d36e7fe3874113946238b31352e`
  (`research-registry.md`);
- `f78c4770d5668b115c9d78df2e279052322016f740f23dbdbf821e0581754513`
  (`historical_threads.json`);
- `25a259be1c027b517c384e29b4b02d03ad253be4f510b0634e7333f4fdf0fdb0`
  (`implementation_status.json`);
- `9719bca713e618113c7d0bda22151289398037a1b3b3da52ec6a1ee31ec2a3b5`
  (`validate_claims.py`);
- `7e6310ed508bfd8bae4c32a4d118aee3f8a4a832d88e28e76c52726cee3072cb`
  (`verify_all.py`);
- `f7c5fbc7a79139d1f581ce2617a8b0096d08149809371f7f31cf8cb603949556`
  (`reviews/p5-phase-5-math-1.md`);
- `368184ba9e5ac3b7fdb914a7c154fba5bc482751aeeb94b0b96bf9049cdad85c`
  (`reviews/p5-phase-5-eng-1.md`);
- `f627ed311f4c8d46393008480426d10e67085d02cdbbb5435d2abadcb37918b9`
  (`reviews/reviews.json`); and
- `83eb1c59a8185dad4c4757782b473e2589af964b70dbc94e8a74b829804736b8`
  (`reviews/finding-domains.json`).

This review authorizes the Phase-5 engineering signature for exactly that
frozen candidate.  It does not edit the central review, finding, evidence,
taxonomy, or implementation-status ledgers and does not authorize Phase 6
before the independent mathematics/scope review and sequential closeout gate.

## Proposed central review record

```json
{
  "id": "P5A-P5-ENG-2",
  "phase": 5,
  "role": "engineering",
  "reviewer": "/root/phase5_eng_review",
  "outcome": "clear",
  "counts": {"blockers": 0, "majors": 0, "minors": 0},
  "reviewed_deliverables": ["P5A-DIAGRAM-MATROID"],
  "findings": [],
  "closes": [
    "P5A5-ENG-001", "P5A5-ENG-002", "P5A5-ENG-003",
    "P5A5-ENG-004", "P5A5-ENG-005", "P5A5-ENG-006"
  ]
}
```

Proposed finding-domain event, sequence 56 after the independently assigned
sequence-55 mathematics closure:

```json
{
  "sequence": 56,
  "event": "closed",
  "phase": 5,
  "role": "engineering",
  "reviewed_deliverables": ["P5A-DIAGRAM-MATROID"],
  "review_id": "P5A-P5-ENG-2",
  "finding_ids": [
    "P5A5-ENG-001", "P5A5-ENG-002", "P5A5-ENG-003",
    "P5A5-ENG-004", "P5A5-ENG-005", "P5A5-ENG-006"
  ],
  "disposition": "closed"
}
```
