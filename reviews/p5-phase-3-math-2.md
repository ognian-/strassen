# Plan 5 Phase 3 mathematics/scope review — round 2

Review ID: `P5A-P3-MATH-2`  
Reviewer: `/root/phase3_math_review`  
Deliverable: `P5A-TRANSITION-PRESENTATION`  
Outcome: **CLEAR**  
Counts: 0 blockers, 0 majors, 0 minors

## Finding disposition

This review closes exactly `P5A3-MATH-001`.  It opens no finding and does not
close or otherwise dispose of any Phase-3 engineering finding.

## Exact relation-cell calculation

The repaired Tier-2 object is the relation-cell inclusion

```text
i : K = ker(partial) -> A = F_2^34500,
```

not the former complex `partial : A -> S`.  Independent calculation from the
primary atom table and `higher_relation_certificate()` verified:

- `partial` has rank 936 and its 34,500 columns have kernel dimension 33,564;
- the certificate partitions the atom coordinates into 936 distinct pivots
  and 33,564 distinct nonpivots;
- every R3 vector is its named nonpivot unit vector plus a combination of
  pivot coordinates, and its boundary is zero;
- projection of the ordered R3 basis to the ordered nonpivot coordinates is
  therefore the 33,564-dimensional identity matrix.

The last point proves `rank(i)=33,564` and `ker(i)=0`; it is an injectivity
certificate, not a dimension inferred from a fixture count.  Consequently

```text
H1 = coker(i) = A/K,  dim(H1) = 34,500 - 33,564 = 936,
H2 = ker(i) = 0.
```

The independently recomputed boundary rank is also 936, and the complete R3
basis proves `K=ker(partial)`.  The first isomorphism theorem then gives
`A/K ~= im(partial) = S`, with no unproved identification.

## Categorical indexing and Tier-1 coherence

The theorem now defines the strict Picard groupoid explicitly: its objects are
atom words `A`, and a relation cell `k` is the morphism
`k : a -> a+i(k)`, with addition giving vertical and monoidal composition.
Under standard unshifted Picard-groupoid indexing,

```text
pi0 = coker(i) = A/K ~= S,   pi1 = ker(i) = 0.
```

Its monoidal classifying 2-type shifts these groups once, so
`pi1 ~= S` and `pi2=0`.  The document clearly distinguishes those two
indexing conventions.  The 33,564-dimensional `K` is reported only as the
module and independent count of generating relation 2-cells; it is expressly
not a surviving homotopy group.

Passing to components replaces atom words by their unique labels in
`A/K ~= S`.  This is precisely the arrow-label group in Tier 1.  Since
`ker(i)=0`, the Picard groupoid has no relation-cell isotropy, in agreement
with the pair-groupoid truncation and its unique arrow between each two
states.  The repaired Tier 2 is therefore compatible with, rather than in
tension with, the Tier-1 faithfulness proof.

## Scope and stale-claim audit

A targeted sweep of `plan-5.md`, the theorem and verifier, both Phase-3
reports, `claims_registry.json`, `registry_taxonomy.json`,
`research-registry.md`, and `historical_threads.json` found no live instance
of the former `pi0=S, pi1=ker(partial), pi2=0` claim or its numeric
`936,33564,0` equivalent.  The stale phrases retained in
`p5_phase3_checks.py` occur only as forbidden-pattern rejection guards.

The repaired claim registry states `H1=A/K ~= S`, `H2=0`, and 33,564
independent generating cells.  The taxonomy replaces the former homotopy
branches with `ONE-CELL-QUOTIENT`, `TWO-CELL-ISOTROPY`, and
`RELATION-CELL-BASIS`; the evidence report records
`relation_cell_module_survives_as_homotopy: false`.  Every terminal record has
`parent_promotion: false`.

The following normative rows were independently checked to remain `OPEN`:
the fixed transition rows, PROP-kernel-completeness and minimal-higher-
resolution parents, the general bounded-local-generation parent, exact word
distance and exact-minimum rows, and both signed-integral-kernel rows.  Other
fields, presentations, minimal/universal/free-resolution claims, the exact
word-distance minimum, and the uncomputed saturated integer kernel are not
promoted.

## Targeted verification

An independent primary-data probe returned:

```text
A dimension                         34500
boundary rank                         936
K/R3 basis dimension                33564
identity nonpivot projection         true
all R3 boundaries zero               true
inclusion rank                      33564
inclusion kernel dimension              0
quotient dimension                    936
```

Both targeted acceptance modes passed, including relation-cell rank/quotient
arithmetic, stale-wording rejection, theorem/OPEN-boundary checks, and the
existing mutation gates:

```text
python p5_phase3_checks.py
python -O p5_phase3_checks.py
```

Each ended with `P5 PHASE 3 CHECKS PASS`.  No full-suite run was needed for
this mathematics/scope re-review.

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

Commands used were the two acceptance commands above, `sha256sum` on the
frozen artifacts, targeted `rg`/`sed` inspection of the repaired claim
surfaces, and inline read-only Python probes for the relation-cell projection,
boundary rank, stale wording, and normative-row status.

## Proposed central review record

```json
{
  "id": "P5A-P3-MATH-2",
  "phase": 3,
  "role": "mathematics_scope",
  "reviewer": "/root/phase3_math_review",
  "outcome": "clear",
  "counts": {"blockers": 0, "majors": 0, "minors": 0},
  "reviewed_deliverables": ["P5A-TRANSITION-PRESENTATION"],
  "findings": [],
  "closes": ["P5A3-MATH-001"]
}
```

Proposed finding-domain event:

```json
{
  "sequence": 49,
  "event": "closed",
  "phase": 3,
  "role": "mathematics_scope",
  "reviewed_deliverables": ["P5A-TRANSITION-PRESENTATION"],
  "review_id": "P5A-P3-MATH-2",
  "finding_ids": ["P5A3-MATH-001"],
  "disposition": "closed"
}
```

`P5A-P3-MATH-2` authorizes the Phase-3 mathematics/scope signature for exactly
this frozen candidate.  It does not close engineering findings, complete the
phase by itself, or authorize Phase 4 before the independent engineering
signature and all Phase-3 gates are clear.
