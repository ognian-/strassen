# Plan 5 Phase 6 mathematics/scope review — round 2

Review ID: `P5A-P6-MATH-2`  
Reviewer: `/root/phase2_impl`  
Role: `mathematics_scope`  
Deliverable: `P5A-CLASSIFICATION-ASSEMBLIES`  
Outcome: **CLEAR**  
Counts: 0 blockers, 0 majors, 0 minors  
Closes: `P5A6-MATH-001`

## Closure decision

`P5A6-MATH-001` is fully repaired.  The detailed structured-U3 report and
the coverage ledger now agree on the complete p=1 collision accounting for
all eight branches:

```text
branch       available       checked       unvisited  cap reached
111-WLE23          7,804         7,804               0  false
112-WLE23      6,012,679       262,144       5,750,535  true
121-WLE23          7,680         7,680               0  false
122-WLE23         10,512        10,512               0  false
211-WLE23  1,753,204,156       262,144   1,752,942,012  true
212-WLE23  1,750,545,332       262,144   1,750,283,188  true
221-WLE23  1,753,204,156       262,144   1,752,942,012  true
222-WLE23  1,750,545,332       262,144   1,750,283,188  true
```

For every row, `available = checked + unvisited`, `checked` is exactly
`min(available, 262144)`, and `cap_reached` is equivalent to
`available > 262144`.  Each exact tuple is reproduced in the corresponding
coverage evidence and, for every non-`111` branch, in its cap description.
A `p1_unvisited_collisions=N` unexplored item occurs exactly when `N` is
positive.

In particular, `121-WLE23` and `122-WLE23` now have no p1-collision frontier
in either the detailed report or `classification_coverage.json`.  Their
remaining frontiers—mixed-profile source words of weights 3 through 23,
Dumer p>=2/additional information sets, and the mandatory exact-Q lift for a
future hit—remain genuine, so `EXP_INCONCLUSIVE` is still the honest terminal.
The `111-WLE23` branch remains an exact negative at the declared weight-at-
most-23 scope: the coordinate-basis solve has unique target weight 27, its
coverage row has no cap or frontier, and its p1 trial was fully visited.

The branch-specific ledger is constructed from the detailed U3 result rather
than from generic text.  The checker pins all eight numeric tuples, requires
the exact eight-branch domain, checks the arithmetic and cap state, and
cross-binds the detailed values to coverage evidence, cap text, and frontier.
This satisfies the round-1 fix and re-review criterion.

## Mathematics and scope regression audit

No regression was found outside the repaired U3 ledger.  The focused checker
recomputed the frozen candidate in normal and optimized modes and retained
the previously reviewed mathematics: complete GF(2) quotient exhaustion
(4,095 lines, 2,794,155 planes, and 854,628 three-spaces), no rank-at-most-6
presentation, exactly 36 rank-7 presentations in one faithful orbit, 1,296
distinct target-fixing maps, presentation stabilizer order 36, Jacobian
rank/nullity 61/23, the exact tangent-fiber obstruction, all K3,3 transport
checks, the GF(2) realization/scalar atlas, the rational sign-cube and
recorded-orbit signed-Gram results, finite-field preflight caps, and the honest
N3 source gates.  The pinned GF(2) certificate is unchanged.

The coverage domain remains exactly 29 taxonomy rows and 90 distinct branch
records.  Terminal counts remain 14 `THM`, 4 `THM-NEG`, 10
`EXP_INCONCLUSIVE`, and 1 `ENG_COMPLETE`; branch dispositions remain 45
exact-positive, 7 exact-negative, and 38 capped-inconclusive.  All 29 Phase-6
taxonomy rows, all 23 parents referenced by them, and all 114 normative rows
remain `OPEN`.  The 29 live claims pass validation, including the restricted
signed-Gram child and the distinction between 729 per-pivot sign passes and
the unique globally compatible all-one assignment.

The candidate remains unsigned and `in_progress`, with no aggregate evidence,
review IDs, or waiver.  Plan-5 deliverable `P5A-INTEGRATION` remains `pending`
with empty artifacts, evidence, and reviews.  This memo makes no finding or
closure decision in the independent engineering domain.

## Commands and results

```text
python p5_phase6_checks.py                 PASS; P5 PHASE 6 CHECKS PASS
python -O p5_phase6_checks.py              PASS; P5 PHASE 6 CHECKS PASS
python validate_claims.py                  PASS (29 live claims)
python -O validate_claims.py               PASS (29 live claims)
python -m compileall -q .                   PASS
git diff --check                           PASS

independent all-eight U3 table              PASS; exact report/coverage match
121/122 false-p1-frontier search            PASS; no false item present
coherent 121 zero-to-positive mutation      REJECTED
coherent 112 positive-to-zero mutation      REJECTED
coherent 211 numeric-total mutation         REJECTED
unreached-to-reached cap-state mutation     REJECTED
reached-to-unreached cap-state mutation     REJECTED
detailed-report-only coherent mutation      REJECTED
report canonical self-digest reconstruction PASS
```

## Frozen candidate hashes

```text
9657d6add2c1603989c1742daa08e8b492700f7a3f970052a5f367442ab564a1  plan-5.md
af37b05f4e3caf8b386c5d8fa59d21c3a5d95bb1a56c7a7c414acd208ff58720  gf2_exhaustion_certificate.bin
3451c155ec6623ed2ea3e067b4119e17374efe1773f1f7d38b6c67f59eb189ae  q_classification_attempts.py
ff7613738199ca653c3b13a5899d9a655c89e0220e0cb319c94d063c2ea1a276  classification_assemblies.py
31f4901fa73da807e55ee5104e514e1f1f0330b4d853a4d1222d89fc495fc2e6  classification_coverage.json
bc91ef7f0a58d10e090d51dcf626f89b9fffa4692ea93ee8f1c4e8249facc8d4  p5_phase6_checks.py
98a22b7b3d769980726a8cb8c98722c2d1f403b39ddb78314dd4f86820d0b637  evidence/p5-phase-6-classification-assemblies.json
bb3d154dceeb562ea360061b7c0aa15d0307c6a6cd0d9e00d58d422aa11122c5  claims_registry.json
04d06dce2ac584a41ba687800efe93b5ed82c6053b7569d22f7beb07d791efd2  registry_taxonomy.json
a0f72d528f2a3e17968b43c1f176de767ca725694c57934684697fc82e6723be  implementation_status.json
d67a5d8b47e9d0d11dee197c675fe539a324f9a7d6552ac45bd5565d5d0052e2  reviews/p5-phase-6-math-1.md
```

The report's independently reconstructed canonical payload digest is
`7e20438b71dcce9e42b90e320b7ccd7c62d33b562f3506bb233d0ef0318d57c2`.

## Proposed central review record

```json
{
  "id": "P5A-P6-MATH-2",
  "phase": 6,
  "role": "mathematics_scope",
  "reviewer": "/root/phase2_impl",
  "outcome": "clear",
  "counts": {"blockers": 0, "majors": 0, "minors": 0},
  "reviewed_deliverables": ["P5A-CLASSIFICATION-ASSEMBLIES"],
  "findings": [],
  "closes": ["P5A6-MATH-001"]
}
```

No new mathematics/scope finding is opened.  Subject only to the other
independent review roles, this mathematics/scope round is clear.
