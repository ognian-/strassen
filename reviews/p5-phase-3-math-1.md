# Plan 5 Phase 3 mathematics/scope review — round 1

Review ID: `P5A-P3-MATH-1`  
Reviewer: `/root/phase3_math_review`  
Deliverable: `P5A-TRANSITION-PRESENTATION`  
Outcome: **NOT CLEAR**  
Counts: 1 blocker, 0 majors, 0 minors

## Finding

- `P5A3-MATH-001` (blocker): the Tier-2 homotopy-group statement is false
  under the standard two-term-complex, Picard-groupoid, and crossed-module
  conventions, and no alternative convention is defined.  The independently
  recomputed boundary

  ```text
  partial : A = F_2^34500 -> S = F_2^936
  ```

  has rank 936, so it is surjective, with a 33,564-dimensional kernel.  The
  Picard groupoid of the displayed complex therefore has

  ```text
  pi0 = coker(partial) = 0,   pi1 = ker(partial) = F_2^33564,
  ```

  with no further homotopy group in the two-term model.  It does **not** have
  `pi0 = S`.  Conversely, if the R3 kernel basis is promoted to actual
  2-cells identifying kernel words with the identity, the relevant path
  complex is the inclusion

  ```text
  ker(partial) -> A,
  ```

  whose 1-cell classes are `A / ker(partial) ~= S` and whose next homology is
  zero because the inclusion is injective.  In that construction the 33,564
  R3 vectors are a basis of **generating 2-cells**, not a surviving
  33,564-dimensional homotopy group.  The sentence “under the convention of
  this fixed strict 2-group” supplies neither a nonstandard definition nor
  source/target and composition laws that could change these calculations.
  It also does not resolve the truncation issue: the standard Picard
  groupoid has kernel-valued isotropy, whereas Tier 1 is a pair groupoid with
  trivial isotropy; treating R3 as 2-cells makes the Tier-1 truncation
  coherent, but then the kernel is killed rather than retained as the stated
  homotopy group.

  This false triple is promoted in `transition_presentation.md`,
  `transition_presentation.py`, both frozen reports/checkers,
  `claims_registry.json`, `registry_taxonomy.json`, and
  `research-registry.md`; the checker only compares the hard-coded numbers
  and is not a categorical certificate.  To close the finding, amend Plan 5
  section 8 and every affected live claim/evidence surface to one rigorously
  defined construction with standard indexing and prove its invariants.  Two
  mathematically available repairs are: (a) retain the Picard groupoid of
  `A -> S` and report `pi0 = 0`, `pi1 = ker(partial)`, explicitly separating
  its isotropy from Tier 1; or (b) model R3 as 2-cells via
  `ker(partial) -> A`, report the quotient `A/ker(partial) ~= S` and zero
  next homology, and describe 33,564 only as the certified number of
  independent generating relation cells.  Any different skeletal or shifted
  convention must be fully defined and proved compatible with the Tier-1
  pair-groupoid truncation; a relabeling of dimensions is insufficient.

## Independently verified portions

- Direct elimination from `u2_syzygies_w4.json` and
  `gadget_universe.build_universe(2, cap=2)` recovered tensor-evaluation rank
  64, zero evaluation for all 34,500 atom boundaries, weight-three rank 936,
  total atom-boundary rank 936, 936 independent pivots, and 33,564 nonpivots.
  Every compact reconstruction mask was checked against its primary atom
  boundary, and the recomputed pivot/nonpivot/mask triples exactly matched
  `secondary_syzygies.higher_relation_certificate()`.
- The unique-nonpivot argument in the theorem document proves independence
  and spanning of the R3 vectors.  It supports Tier 1:
  `A/ker(partial) ~= S`, the free transitive action on `X = naive + S`, the
  pair-groupoid conclusion, the closed-word reduction, and trivial
  1-categorical isotropy.
- Independent endpoint reduction recovered `wt(d*) = 15`, its 25-element
  weight-three-basis reduction, and zero residual.  Inert opcode inspection
  of `u_dstar_witness.pkl` recovered 11 registered atoms, endpoint XOR `d*`,
  and weight profile `8,10,13,13,15,13,11,13,11,11,9,7`.  Thus the upper
  bound 11 and total cost `-1` are exact, while the exact minimum remains
  visibly OPEN.  Neutral-toggle counts split as 0 weight-three and 24
  weight-four atoms at the named naive source only.
- The seven concrete `relations.py` witness classes occupy all six declared
  semantic branches.  Reconstruction verifies the GF(2) identity-gauge word,
  the nontrivial sandwich-isotropy word, the slot-count obstruction to the
  syzygy-to-isotropy converse, the one-arrow directed cost decrease, and the
  nonzero-to-zero degeneration counterexample.  Restriction and border
  decomposition remain separately typed without an extra implication.
- The signed integral attempt uses one 4,096-row signed-variant module and
  one global integer evaluation map.  Fresh verification covered all 34,500
  lifts, checked integer-zero coefficientwise, checked every mod-two
  projection, and recovered 3,291 used rows and 135,000 nonzeros.  The exact
  integer-algebra cap rejects the 34,500 columns before saturated-kernel and
  Smith/cokernel work, and the ledger honestly leaves the fixed-presentation
  row `EXP_INCONCLUSIVE`/OPEN.
- Live wording keeps other fields, the exact word-distance minimum,
  minimal/universal/free-resolution/Reidemeister claims, and the full signed
  integral kernel OPEN or explicitly unclaimed.

## Frozen candidate and commands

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

Commands and probes executed:

```text
sha256sum transition_presentation.py transition_presentation.md relation_bridges.py p5_phase3_checks.py evidence/p5-phase-3-transition-presentation.json evidence/p5-phase-3-relation-bridges.json
python transition_presentation.py
python relation_bridges.py
python p5_phase3_checks.py
python -O p5_phase3_checks.py
python -  # independent primary-fixture rank/kernel/path/neutrality probes
```

Both acceptance commands ended with `P5 PHASE 3 CHECKS PASS`.  Their success
confirms the finite certificates and also demonstrates that the current gate
does not detect `P5A3-MATH-001`.

## Proposed central review record

```json
{
  "id": "P5A-P3-MATH-1",
  "phase": 3,
  "role": "mathematics_scope",
  "reviewer": "/root/phase3_math_review",
  "outcome": "not_clear",
  "counts": {"blockers": 1, "majors": 0, "minors": 0},
  "reviewed_deliverables": ["P5A-TRANSITION-PRESENTATION"],
  "findings": ["P5A3-MATH-001"],
  "closes": []
}
```

Proposed next finding-domain event (root assigns the next available sequence,
47 or later):

```json
{
  "sequence": 47,
  "event": "opened",
  "phase": 3,
  "role": "mathematics_scope",
  "reviewed_deliverables": ["P5A-TRANSITION-PRESENTATION"],
  "review_id": "P5A-P3-MATH-1",
  "finding_ids": ["P5A3-MATH-001"],
  "disposition": "open"
}
```

No Phase-3 mathematics/scope approval is granted.  The finding requires an
implementation correction and independent re-review before Phase 4 starts.
