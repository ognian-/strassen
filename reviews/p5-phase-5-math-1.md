# Plan 5 Phase 5 mathematics/scope review — round 1

Review ID: `P5A-P5-MATH-1`  
Reviewer: `/root/phase5_math_review`  
Role: independent mathematics/scope subagent  
Deliverable: `P5A-DIAGRAM-MATROID`  
Outcome: **NOT CLEAR**  
Counts: 1 blocker, 0 majors, 0 minors

## Finding

- `P5A5-MATH-001` (blocker): constructor V1 does not construct the
  shared-face/virtual-crossing/rotation/sign object declared by Plan 5, and
  the frozen `EXP_INCONCLUSIVE` evidence incorrectly treats the resulting
  self-consistent surrogate as verified production diagrams.

  Plan 5 lines 532--539 require the Plan-2 default semantics

  ```text
  apex-projected cancelled face = virtual crossing
  vertices = gadget slots
  signed edges = shared-face incidences
  sign data from the orientation double cover.
  ```

  Plan 2 lines 71 and 101--103 define a shared face as a product-support cell
  in `m_i intersection m_j`, and call it virtual when it cancels in the
  tensor.  This is also the repository's pre-existing exact convention:
  `syzygy_graph.py:11-17` defines `omega(g,g')=|m_g intersection m_g'|` and
  says that over `Z` a shared support cell is a legal cancellation only with
  opposite relative signs; `linking_signed.py:18-22,146-160` computes those
  signs from the actual term coefficients at the shared tensor cell.

  The candidate instead loops independently over the A, B, and C factor
  coordinates (`wiring_diagram.py:245-253`).  Whenever two terms are nonzero
  in one such coordinate, it creates an edge (`:254-269`), whether or not the
  two expanded rank-one tensors share any product cell.  It then turns every
  such edge into a virtual crossing labelled with the cancelled-face
  semantics (`:290-302`).  Its cover sheet and incidence signs are the index
  parity `(-1)^(term+side+basis)` (`:226-228,259-264`); they never inspect the
  source coefficients or verify cancellation.  Finally, the rotation-system
  vertices are the three `(term, factor-side)` component IDs per term
  (`:233-241,304-320`).  They are not the gadget/Brent slots required by Plan
  5: `tensor_scheme.py:273-292` defines one decomposition term as one Brent
  slot.

  Independent exact probes on accepted sources expose the mismatch:

  ```text
  source                              emitted crossings   true shared cells
  naive <2,2,2> over Q                12                  0
  Strassen <2,2,2> over Q             42 on 18 pairs      12 on 12 pairs

  source                              emitted vertices    Brent slots
  naive <2,2,2> over Q                24                  8
  Strassen <2,2,2> over Q             21                  7
  ```

  All 12 genuine shared cells of the rational Strassen presentation cancel
  pairwise with coefficient products `-1`, as expected.  The candidate emits
  36 factor-coordinate incidences over those 12 genuine term pairs, and 15
  of those incidences have reinforcing sign product `+1` under its parity
  convention.  Thus even its named deterministic fixtures do not implement
  the claimed face or sign semantics.

  Two smaller accepted-input witnesses make the failure independent of the
  named algorithms.  For standard basis vectors in the declared rational
  chart, the terms

  ```text
  e0 tensor e0 tensor e0,  e0 tensor e1 tensor e1
  ```

  have disjoint expanded tensor support, but constructor V1 emits an A-side
  virtual crossing.  Two identical positive terms

  ```text
  e0 tensor e0 tensor e0,  e0 tensor e0 tensor e0
  ```

  share one product cell whose total coefficient is `2`, so it does not
  cancel, but V1 emits three virtual crossings and assigns index-parity signs.
  The production prefix is affected too: among its reported 1,941 emitted
  crossings, 309 are attached to term pairs with disjoint expanded supports,
  and at least 402 more are attached to overlaps with no pairwise
  cancellation.  Consequently the assertions at
  `evidence/p5-phase-5-diagram-matroid.json:13-18,28-33` and
  `research-registry.md:302` are false as statements about the declared
  object.  `diagram_coverage.json` binds the implementation hash, but that
  implementation is not positive evidence for the five semantic branches.
  The acceptance gate at `p5_phase5_checks.py:270-335` checks only canonical
  reproduction, counts, and the self-declared schema; it has no oracle for
  actual shared tensor cells, cancellation, coefficient signs, or the
  one-vertex-per-slot rule.  This explains why both modes pass the false
  construction.

  A semantic redefinition is not an admissible repair for V1 while retaining
  its present claims.  Plan 5 permits either declared classical over/under
  data or the explicitly mandated Plan-2 virtual default.  This candidate
  declares `crossing_kind="virtual"`, `over_under="none"`, and exactly the
  cancelled-face definition in its code, document, report, taxonomy, and
  research outcome.  Calling a one-factor-coordinate coincidence a
  "shared face" or assigning an arbitrary parity cover would contradict that
  chosen route.  Such an unrelated object would need a separately scoped
  alternative constructor/version and could not discharge this V1 branch.

  Acceptance criterion: repair the V1 constructor and verifier so that (1)
  fatgraph vertices correspond bijectively to actual decomposition/Brent
  slots; (2) every signed shared-face incidence is bound to an exact expanded
  tensor coordinate in the intersection of the incident terms; (3) every
  crossing declared virtual under the selected default carries an exact
  cancellation witness in the source ring under a stated pairwise or
  multi-incidence convention; and (4) orientation-cover sheets/signs are
  derived from and verified against that stated coefficient/incidence
  convention.  Add normal and optimized negative fixtures for a one-factor
  overlap with disjoint expanded supports, a same-sign noncancelling overlap,
  a mutated shared-cell coordinate, a mutated coefficient/sign witness, and
  a split/duplicated slot vertex.  Add positive primary regressions recovering
  zero shared faces for naive and the 12 cancelling `W7` shared faces for
  Strassen (or justify and verify a different exact multiplicity inherent in
  the repaired construction).  Recompute every diagram report, coverage
  binding, document, registry outcome, and checker hash.  If the repaired
  constructor remains capped, its visited prefix must first pass these
  semantic checks before `EXP_INCONCLUSIVE` is recorded.  If the present V1
  definition is retained, the accepted witnesses are exact in-domain
  well-formedness obstructions and the terminal/lifecycle must instead follow
  the scoped `THM-NEG` path.  In either case correspondence V1 remains
  uninstantiated, unexecuted, OPEN, and without an attempt terminal unless a
  constructor THM later activates it.

## Independently verified mathematics and scope

The finding does not extend to the matroid portion.  I independently rebuilt
the 1,000 epsilon columns from `build_universe(2, cap=2)`.  They are distinct
and nonzero.  A separate bit elimination and an `exact_linalg` GF(2) matrix
elimination both returned rank 64.

Independent pair-XOR buckets over all `binom(1000,2)=499,500` pairs recovered
exactly 3,000 three-circuits and 31,500 four-circuits.  For
`S=ker(epsilon)`, the support identity

```text
dim {c in S : supp(c) subset B} = |B| - r_M(B)
```

gives the subset-rank profiles through size four.  Aggregate Mobius inversion
then independently returned

```text
support-subcode sums = 1, 1000, 499500, 166170000, 41420147250
W0,...,W4           = 1, 0, 0, 3000, 31500.
```

The pinned support lists agree exactly.  The typing is correct:
`(S,M*(epsilon))` is used for these syzygy shells,
`(S^perp,M(epsilon))` independently supplies only `W0=1`, and the 43,744
support-at-most-three dual-input scan is named partial provenance rather than
an output shell.  No affine-coset count is imported or promoted.

The G16 character action is the verified 64-coordinate permutation action.
Its independently recovered cycle counts are

```text
16,16,16,16, 32,32,32,32,32,32,32, 36,36,36,36, 64,
```

and Burnside gives exactly `1,152,921,523,665,780,736` character orbits.  The
reported 268 complete expanded orbits contain 4,089 characters, below the
4,096-character cap; the first whole orbit that would cross the cap is not
partially admitted.  The complement counts

```text
characters = 18,446,744,073,709,547,527
orbits     =  1,152,921,523,665,780,468
```

reconcile exactly.  The attempt remains `EXP_INCONCLUSIVE`; its observed
weights are not promoted to complete shells, and the affine goal refinement
is not evaluated.

For the Tait certificate, I independently checked that the listed 64 columns
form a rank-64 basis, the contraction set is disjoint and has size/rank 61,
the seven representatives are disjoint from it, and the deletion set of size
932 completes the 1,000-element partition.  For all 128 subsets of
`[0,11,44,101,404,441,444]`, the quotient rank after contraction equals the
rank of the corresponding subset of the seven nonzero vectors
`1,...,7` in `GF(2)^3`.  This is an exact F7 minor.  Since every graphic
matroid is regular and F7 is a forbidden graphic minor, it exactly obstructs
graphic, hence planar-graphic, realization of `M(epsilon)`.  The recorded
`RR-P5-TAIT` `THM-NEG` is therefore valid precisely under the explicitly
selected graphic `M(epsilon)` convention.  It proves no cographic
obstruction and does not reach or claim a genus-zero embedding,
medial/checkerboard/sign chain, link polynomial, knot class, or Reidemeister
result.

The full row-code and syzygy-code enumerator grammars and their full-domain
completion criteria are registered without claiming execution.  The Greene,
full-enumerator, complete-dual-shell, knot, Reidemeister, class-level, and
alternative-constructor parents remain OPEN.  Constructor non-THM correctly
leaves correspondence V1 uninstantiated with no attempt terminal and a null
deferral while the Phase-5 candidate is unsigned.  The future prerequisite
deferral is correctly gated on two independent CLEAR reviews, so this
NOT-CLEAR review cannot authorize it.

Apart from the false diagram semantics identified above, the frozen report
and coverage files are canonical, byte-bounded, source/hash-bound, and
consistent with the taxonomy's exact Greene, orbit, and Tait caps and branch
sets.  The F7 negative certificate is scoped rather than promoted, and no
restricted exact result is promoted to a maximal parent.

## Commands and results

Both required acceptance commands passed:

```text
python p5_phase5_checks.py
python -O p5_phase5_checks.py
```

Each ended with `P5 PHASE 5 CHECKS PASS`.  Their success verifies the frozen
schema and finite matroid calculations, but also confirms that the current
gate does not detect `P5A5-MATH-001`.

Read-only independent probes additionally performed:

```text
epsilon: N=1000, distinct=1000, nonzero=true,
         independent bit rank=64, exact_linalg rank=64
short circuits: W3=3000, W4=31500
Mobius shells: [1,0,0,3000,31500]
G16 Burnside orbit total: 1152921523665780736
F7 partition: basis rank 64, contraction size/rank 61,
              deletion size 932, all 128 quotient ranks PASS
naive diagram oracle: slots 8, true faces 0, emitted vertices/crossings 24/12
Strassen diagram oracle: slots 7, true cancelling faces 12,
                          emitted vertices/crossings 21/42
production prefix: emitted 1941, disjoint-pair incidences 309,
                   no-pair-cancellation incidences at least 402
```

I also inspected the plan, code, documents, strict reports, coverage ledgers,
taxonomy, live claims, research outcome table, lifecycle status, validator,
and source bindings with targeted `rg`, `sed`, `nl`, `stat`, and `sha256sum`.

## Frozen candidate hashes

- `50f080696c254a85da11d24261b4f088e40111d73250443f0a019054a07763df`
  (`plan-5.md`);
- `bd3b0a9ab9a0231ec2a2df57f5a9346319ab645da508ad4c4b47d643d0489b8a`
  (`wiring_diagram.py`);
- `381f03e760f52dc65af660b2d0fe371e24019af3cf0f7317a786fb176480981f`
  (`wiring_diagram.md`);
- `039791bdc9d2f4fcb6f8b10982195db9629b2c71b2369d8797bc2583cbf6007d`
  (`diagram_coverage.json`);
- `661906d1c8660136e5a8d8cbb3945199be8aa395a308816403c9bd2d81a1a036`
  (`matroid_polynomial.py`);
- `331211df17e0568b3a773213f521938437826755dde359f6f83771b526d1422f`
  (`matroid_polynomial.md`);
- `de1bbc9b6d03f3626285c7a645cf5d2026342422b917ac082feb33e0c4398d8e`
  (`matroid_coverage.json`);
- `23b18ff33c4a5beb3dfc5e92b78dc65ef4e3cf2f2a0af431b259bf264d08a818`
  (`evidence/p5-phase-5-diagram-matroid.json`);
- `f520dcf3deca7f28423e38a781d8a1bfa824d83edad7e77f00a5e798bcccaf42`
  (`p5_phase5_checks.py`);
- `874496d9a67539f553276162f0305b83d02d00d96ede13c01568cbba6e0be4b0`
  (`p5_phase4_checks.py`);
- `3cc45ab4235a6e90958d7ad0b86dfede257fa976cd264083a6f64dfdf75dcbc4`
  (`claims_registry.json`);
- `37bf8c9be18f0a3dbb507b9c94ffff0e3a53dc0364d09c6dce44884694a56e6e`
  (`registry_taxonomy.json`);
- `d17a738a37dd049414eb6152a7d1cfb1d7a05a0d10d722b341d8e310c682569e`
  (`research-registry.md`);
- `f78c4770d5668b115c9d78df2e279052322016f740f23dbdbf821e0581754513`
  (`historical_threads.json`);
- `5b65ee6767d7363495766274a5fd56795b9ef19a781af8b141f336095613a31f`
  (`implementation_status.json`);
- `92b3b1b50ddf222c21c7f53e828977532816de583037a75f880643cec9114db0`
  (`validate_claims.py`);
- `7e6310ed508bfd8bae4c32a4d118aee3f8a4a832d88e28e76c52726cee3072cb`
  (`verify_all.py`);
- `10548fe09a8068b8a1e22739bb154f8d8226b3222e4704a1c95ab94e4b0db023`
  (`gadget_universe.py`);
- `b32c168a17d56abf1c4a7ab476472fce77b9c270b9628c41771d9d5328e777d8`
  (`gadget_isotropy.py`);
- `8f881f6a47187a818c6da6c27f5c3beeb66d3fdbcd498ba721dc70efcbfca308`
  (`exact_linalg.py`); and
- `13e39fdf323a4a70b491e63378841f6660f521156450a78e73dd1dc0d14e955d`
  (`u2_syzygies_w4.json`).

## Proposed central review record

```json
{
  "id": "P5A-P5-MATH-1",
  "phase": 5,
  "role": "mathematics_scope",
  "reviewer": "/root/phase5_math_review",
  "outcome": "not_clear",
  "counts": {"blockers": 1, "majors": 0, "minors": 0},
  "reviewed_deliverables": ["P5A-DIAGRAM-MATROID"],
  "findings": ["P5A5-MATH-001"],
  "closes": []
}
```

Proposed finding-domain event (root assigns the next available sequence):

```json
{
  "event": "opened",
  "phase": 5,
  "role": "mathematics_scope",
  "reviewed_deliverables": ["P5A-DIAGRAM-MATROID"],
  "review_id": "P5A-P5-MATH-1",
  "finding_ids": ["P5A5-MATH-001"],
  "disposition": "open"
}
```

No Phase-5 mathematics/scope approval is granted.  The finding requires an
implementation correction and independent mathematics/scope re-review before
the signed prerequisite deferral or Phase 6 may proceed.
