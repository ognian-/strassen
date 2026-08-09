# Plan 5 Phase 5 mathematics/scope review — round 2

Review ID: `P5A-P5-MATH-2`  
Reviewer: `/root/phase5_math_review`  
Role: independent mathematics/scope subagent  
Deliverable: `P5A-DIAGRAM-MATROID`  
Outcome: **CLEAR**  
Counts: 0 blockers, 0 majors, 0 minors  
Closes: `P5A5-MATH-001`

## Disposition of the round-1 blocker

`P5A5-MATH-001` is fixed on the frozen round-2 candidate.

I independently rederived the V1 object from the accepted rational source,
rather than treating constructor/verifier agreement as a mathematical oracle.
For a Brent slot

```text
t_s = a_s tensor b_s tensor c_s
```

and expanded coordinate `q=(i,j,k)`, its exact coefficient is

```text
lambda_s(q) = a_s[i] b_s[j] c_s[k] in Q.
```

The repaired implementation expands precisely these full tensor coordinates.
For each fixed `q` it partitions the nonzero coefficients by sign and exact
absolute value, sorts the positive and negative slot IDs in each common
magnitude bucket, and zips them one-to-one.  Thus every emitted face has an
exact witness

```text
(q, s, lambda_s(q), t, lambda_t(q)),
lambda_s(q) + lambda_t(q) = 0,
```

and no slot incidence is reused within that coordinate/magnitude bucket.
Unmatched coefficients and cancellations requiring unequal magnitudes are not
silently converted into V1 crossings.  This is a precise pairwise convention,
not a claim to encode every possible multi-incidence cancellation.

There is now exactly one `StrandComponent` and one `FatgraphVertex` for each
ordered Brent slot.  Their identifiers are the same exact slot domain, with no
duplicate or omitted vertex.  A slot may of course meet several distinct
cancelled tensor coordinates; the nonreuse assertion concerns the pairing at
one fixed coordinate and magnitude, while the global vertex assertion is a
bijection with slots.  Every signed face records its full tensor coordinate and
the two rational coefficient witnesses.  Its cover sheets and incidence signs
are the signs of those witnesses, hence are exactly `{+1,-1}`.  The
source-bound verifier checks the shape and then compares with a deterministic
rebuild from exact, bounded, trusted `Q` primitives.

Independent exact-coordinate probes gave:

```text
source / witness                         slots  vertices  strands  V1 faces
naive <2,2,2> over Q                       8       8         8        0
Strassen W7 over Q                         7       7         7       12
one-factor-only overlap                    2       2         2        0
same-coordinate coefficients (+1,+1)       2       2         2        0
collective unequal (+1,+1,-2)              3       3         3        0
equal repeated (+1,+1,-1,-1)               4       4         4        2
```

The last case pairs exactly
`(strand-00,strand-02)` and `(strand-01,strand-03)`, so no endpoint is reused
in the relevant bucket.  The `(+1,+1,-2)` case is a genuine collective sum of
zero, but correctly produces no edge under the explicitly declared
equal-magnitude pairwise V1 semantics.  It is listed in the report and
documentation as outside V1, not misrepresented as a noncancellation theorem.

For all 128 admitted production presentations, an independent expanded-cell
oracle reproduced the constructor's pair set exactly.  It also checked one
vertex and strand per term, exact face coordinates, opposite coefficient
witnesses, coefficient-derived sheets/signs, and the absence of pairing reuse.
The audited prefix contains 410 such faces.  The 129th presentation is a
preflight frontier witness and is not admitted.

The committed normal/optimized gate now includes the named naive and Strassen
regressions; the one-factor-disjoint, same-sign, and repeated-incidence cases;
duplicate/omitted slot vertices; mutated and out-of-range tensor coordinates;
mutated coefficient and orientation-sign witnesses; and malformed crossing/PD
data.  The independent collective-unequal probe additionally confirms the
documented boundary.

These facts satisfy every round-1 acceptance condition: actual Brent-slot
vertices, actual expanded-coordinate intersections, exact pairwise source-ring
cancellation witnesses, and coefficient-derived orientation-cover data.
Therefore the exact closure is `P5A5-MATH-001` and no replacement
mathematics/scope finding is opened.

## Constructor scope and lifecycle

V1 is honestly restricted to the exact rational `<2,2,2>` chart, ordered
nonzero presentations of at most 64 Brent slots, factor numerators and
denominators of at most 256 bits, and derived expanded coefficients bounded by
the resulting 768-bit ceiling.  All larger-scalar, larger-slot, zero-term, and
other exact-Q presentation regions are named in the unexplored frontier.  The
production cap is numerically fixed at 128 admitted presentations with the
129th preflight witness, identically in the taxonomy and every constructor
ledger branch.

Accordingly `RR-P5-DIAGRAM-CONSTRUCTION/V1=EXP_INCONCLUSIVE` is an honest
capped child result.  It is neither a theorem on the full exact-Q family nor a
promotion to the arbitrary-base parent, which remains OPEN.  The five declared
constructor branches are all present and source/hash-bound.

Constructor V1 did not return THM, so
`RR-P5-MOVE-CORRESPONDENCE/V1` is not activated, instantiated, or executed.
It has no attempt terminal and, while Phase 5 remains unsigned/in progress, no
premature prerequisite deferral.  The expected table still names every ten
post-Phase-2 generator kinds, including both hub moves, with zero research
executions.  Reidemeister completeness, class-level knot/link invariance,
alternative constructors, and framework retirement all remain OPEN.

## Independent epsilon-matroid and Greene audit

I independently rebuilt the epsilon representation from the 1,000 labeled
columns.  All columns are distinct and nonzero.  Independent bit elimination
and the `exact_linalg` GF(2) matrix rank both give rank 64.

Pair-XOR enumeration over all `binom(1000,2)=499,500` pairs gives exactly
3,000 three-circuits and 31,500 four-circuits.  The pinned primary fixture has
SHA-256
`13e39fdf323a4a70b491e63378841f6660f521156450a78e73dd1dc0d14e955d`
and its complete sorted support sets agree exactly, not just in cardinality,
with the independently recomputed `W3` and `W4` supports.

For `S=ker(epsilon)`, the exact identity

```text
dim {c in S : supp(c) subset B} = |B| - r_M(B)
```

gives the rank profiles through subset size four.  The resulting
support-subcode sums and their aggregate Möbius inversion are

```text
support-subcode sums = [1, 1000, 499500, 166170000, 41420147250]
W0,...,W4           = [1, 0, 0, 3000, 31500].
```

The three paths—rank-profile/Greene extraction, pair-XOR circuits, and pinned
support data—agree coefficientwise.  Typing remains exact:
`(S,M*(epsilon))` supplies these syzygy shells, while
`(S^perp,M(epsilon))` asserts only `W0=1`, because rank 64 makes
`epsilon*` injective.  The support-at-most-three dual-input scan is named only
as partial provenance, supplies no complete output shell, and contributes no
Greene coefficient.  The affine goal coset is excluded.  Both full enumerator
formulations are registered, but their uncomputed shells and their maximal
parents remain OPEN.

## Independent G16 and Tait audit

The verified G16 action is an exact permutation action on the 64 character
coordinates.  Independent cycle decomposition of its 16 elements gives

```text
16,16,16,16,
32,32,32,32,32,32,32,
36,36,36,36,
64 cycles.
```

Burnside's lemma therefore gives exactly
`1,152,921,523,665,780,736` character orbits.  The capped run admits 268
complete orbits containing 4,089 characters under the numeric 4,096-character
cap; the next whole orbit is not partially admitted.  The exact complement is

```text
characters = 18,446,744,073,709,547,527
orbits     =  1,152,921,523,665,780,468.
```

Thus orbit compression is correctly `EXP_INCONCLUSIVE`; its observed partial
weight histogram is not promoted to complete row-code shells, and the signed
affine refinement is not claimed to have been evaluated.

For the F7 certificate, the named 64 epsilon columns have rank 64; the
contraction set is disjoint and has size/rank 61; the seven representatives
are `[0,11,44,101,404,441,444]`; and the disjoint deletion complement has size
932.  For all 128 subsets of the representatives, the rank after quotienting
by the contraction agrees with the corresponding subset rank of the seven
nonzero vectors of `GF(2)^3`.  This is an exact F7 minor certificate.

Under the explicitly selected **graphic `M(epsilon)`** convention, the F7
minor obstructs graphic, hence planar-graphic, realization, so the scoped
`RR-P5-TAIT=THM-NEG` is valid.  The candidate does not promote this certificate
to a separately declared cographic convention or to a genus-zero embedding,
medial/checkerboard/sign construction, link polynomial, knot class, or
Reidemeister result.

## Commands and results

The following commands passed on the frozen round-2 bytes:

```text
python p5_phase5_checks.py
python -O p5_phase5_checks.py
python validate_claims.py
python -O validate_claims.py
python verify_all.py --suite full --mode both
git diff --check
```

Both targeted Phase-5 modes ended in `P5 PHASE 5 CHECKS PASS`; the full
normal/optimized manifest ended in `verification manifest: PASS (full, both)`.
Read-only binding checks also confirmed the canonical report-to-coverage,
coverage-to-implementation, and report-to-primary-fixture SHA-256 links, as
well as equality of the numeric cap contracts across taxonomy and ledgers.

## Frozen reviewed hashes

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
- `10548fe09a8068b8a1e22739bb154f8d8226b3222e4704a1c95ab94e4b0db023`
  (`gadget_universe.py`);
- `b32c168a17d56abf1c4a7ab476472fce77b9c270b9628c41771d9d5328e777d8`
  (`gadget_isotropy.py`);
- `8f881f6a47187a818c6da6c27f5c3beeb66d3fdbcd498ba721dc70efcbfca308`
  (`exact_linalg.py`);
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
  (`reviews/reviews.json` at review time);
- `83eb1c59a8185dad4c4757782b473e2589af964b70dbc94e8a74b829804736b8`
  (`reviews/finding-domains.json` at review time).

## Proposed central records

The review record to append is exactly:

```json
{
  "id": "P5A-P5-MATH-2",
  "phase": 5,
  "role": "mathematics_scope",
  "reviewer": "/root/phase5_math_review",
  "outcome": "clear",
  "counts": {
    "blockers": 0,
    "majors": 0,
    "minors": 0
  },
  "reviewed_deliverables": [
    "P5A-DIAGRAM-MATROID"
  ],
  "findings": [],
  "closes": [
    "P5A5-MATH-001"
  ]
}
```

At the frozen ledger the next finding-domain sequence is 55, so the exact
mathematics closure event is:

```json
{
  "sequence": 55,
  "event": "closed",
  "phase": 5,
  "role": "mathematics_scope",
  "reviewed_deliverables": [
    "P5A-DIAGRAM-MATROID"
  ],
  "review_id": "P5A-P5-MATH-2",
  "finding_ids": [
    "P5A5-MATH-001"
  ],
  "disposition": "closed"
}
```

If another independent Phase-5 review event is integrated first, only the
monotone sequence number must advance; the review ID, role, deliverable, and
sole closed finding above are exact.  This mathematics/scope review does not
close or otherwise adjudicate `P5A5-ENG-001` through `P5A5-ENG-006`.
