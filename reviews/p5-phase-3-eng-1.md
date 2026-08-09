# Plan 5 Phase 3 engineering review — round 1

Review ID: `P5A-P3-ENG-1`  
Reviewer: `/root/phase3_math_review` (separate engineering pass)  
Deliverable: `P5A-TRANSITION-PRESENTATION`  
Outcome: **NOT CLEAR**  
Counts: 0 blockers, 3 majors, 0 minors

## Findings

- `P5A3-ENG-001` (major): the reversible-syzygy and directed-reduction
  bridge branches do not verify that their alleged atom words are atoms or
  that their XOR is the endpoint difference.  Targeted adversarial records
  obtained from the canonical `bridge_records()` were accepted after changing
  the reversible singleton word to `0` and the directed singleton word to
  `1 << 1001`.  The former is not a move and the latter is outside the pinned
  1,000-coordinate gadget module; neither can be evidence for the displayed
  endpoints.  These branches currently check only tuple/int shape, singleton
  length, slot counts, and the endpoint cost difference.  This leaves the
  claimed typed bridge certificate forgeable even though the canonical
  generated examples happen to be valid.  Before disposition-specific
  acceptance, require every word to be a nonzero canonical gadget vector in
  the fixed coordinate range and a member of the pinned atom table; compute
  both endpoint chart states; and require the XOR of the complete word to be
  exactly their difference.  Apply the same invariant uniformly to every
  branch carrying an `atom_word`.  Add normal and optimized negative fixtures
  for zero, out-of-range, unregistered-in-range, registered-but-wrong-endpoint,
  and multiword wrong-XOR mutations.

- `P5A3-ENG-002` (major): the public transition and signed-lift verifiers use
  equality, hashing, indexing, or arithmetic on nested caller payloads before
  establishing exact nested schemas.  Reproduced type-confusion probes showed
  that Boolean values substituted for integer coordinates/fields can compare
  equal to `0` or `1` and pass, while a nested object with a hostile `__eq__`
  escapes the trust boundary as `RuntimeError` instead of the declared
  `TransitionVerificationError`.  In particular, outer exact-dataclass and
  tuple checks do not make `bundle.atoms == registered_atoms` or
  `certificate.variants == expected_variants` safe when their elements and
  fields remain unvalidated.  Validate the complete bounded nested schema,
  using exact types and explicit ranges, before any equality comparison,
  hashing, shifting, indexing, dataclass equality, or other caller-dispatched
  operation.  Reconstruct trusted primitive payloads after validation and
  compare those to the canonical fixture.  All malformed public inputs must
  fail deterministically with `TransitionVerificationError`.  Add normal and
  optimized Boolean-for-integer and hostile-`__eq__` fixtures at atom-row,
  compact-kernel, path-word, signed-variant, lift-occurrence, and work-metadata
  boundaries.

- `P5A3-ENG-003` (major): `signed_lift_certificate(atoms)` executes
  `tuple(atoms)` before bounding or validating a caller-supplied iterable.
  An unbounded or merely oversized iterable can therefore consume unbounded
  time and memory before the pinned-table equality check, bypassing the
  otherwise declared deterministic admission contract.  Make the public
  override boundary bounded before materialization: either accept only an
  exact, already bounded tuple and validate its exact nested schema, or consume
  at most `MOVE_ATOM_COUNT + 1` elements with an explicit excess rejection and
  validate each item incrementally.  No constructor path may exhaust a
  caller-controlled iterable before enforcing the fixed count.  Add a
  timeout-free oversized-generator fixture and a bounded sentinel/infinite-
  iterator fixture proving rejection after at most the declared number of
  pulls in both normal and optimized modes.

## Reviewed evidence and unaffected portions

- The canonical Phase-3 reports reproduce, and the normal and optimized
  Phase-3 gates pass.  The findings concern adversarial trust-boundary inputs
  absent from those mutation gates; they do not dispute the canonical finite
  rank, kernel, path, bridge, or signed-lift calculations.
- The supplied bridge probes were exact `dataclasses.replace` mutations of
  the canonical reversible and directed records.  Acceptance of `(0,)` and
  `(1 << 1001,)` isolates the missing membership/endpoint checks from the
  mathematical construction of the primary records.
- The supplied nested-payload probes preserve the exact outer public
  dataclass types.  Their Boolean acceptance and escaping hostile comparison
  demonstrate ordering of validation, not a request to support arbitrary
  duck-typed certificates.
- The iterable finding is pre-validation resource behavior and is independent
  of whether the canonical pinned tuple later passes every signing equation.
- No finding here changes the honest OPEN boundaries for other fields, exact
  word distance, minimal/universal resolutions, or the capped signed integral
  kernel attempt.

## Frozen candidate

The reviewed candidate hashes are:

- `5332131a2c463f4792eb4ed6842e3c9a60b1c123448070a775bb7b6dceadb91a`
  (`transition_presentation.py`);
- `d94fa16bb87b58aadb1af8792f6de4826a44639d750cb22361fcccbb552b1cf3`
  (`transition_presentation.md`);
- `aaaaacddc7a90ec6072f82e9bc41b55050be3284a4ad383d9cef3f5b47df4f59`
  (`relation_bridges.py`);
- `2e80b705bb55afc5a4f866aa5e69f7d373e2e50001144109d564c6bbf9f8be41`
  (`p5_phase3_checks.py`);
- `fa22a5808bfdb8123f1c4a67cd1cfd8ec7a810bbf5f356371024716d274ae13c`
  (`evidence/p5-phase-3-transition-presentation.json`); and
- `c6b513db6436b11056f38d6df398981d17e095eb88d1a2ac0227b18941598acc`
  (`evidence/p5-phase-3-relation-bridges.json`).

This pass formalizes already reproduced targeted evidence and intentionally
executes no additional commands.

## Proposed central review record

```json
{
  "id": "P5A-P3-ENG-1",
  "phase": 3,
  "role": "engineering",
  "reviewer": "/root/phase3_math_review",
  "outcome": "not_clear",
  "counts": {"blockers": 0, "majors": 3, "minors": 0},
  "reviewed_deliverables": ["P5A-TRANSITION-PRESENTATION"],
  "findings": ["P5A3-ENG-001", "P5A3-ENG-002", "P5A3-ENG-003"],
  "closes": []
}
```

Proposed finding-domain event:

```json
{
  "sequence": 48,
  "event": "opened",
  "phase": 3,
  "role": "engineering",
  "reviewed_deliverables": ["P5A-TRANSITION-PRESENTATION"],
  "review_id": "P5A-P3-ENG-1",
  "finding_ids": ["P5A3-ENG-001", "P5A3-ENG-002", "P5A3-ENG-003"],
  "disposition": "open"
}
```

No Phase-3 engineering approval is granted.  All three findings require
implementation fixes and independent re-review before Phase 4 starts.
