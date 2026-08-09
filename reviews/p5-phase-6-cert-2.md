# Plan 5 Phase 6 adversarial-certificate review — round 2

Review ID: `P5A-P6-CERT-2`  
Reviewer: `/root/phase2_impl`  
Role: `adversarial_certificate`  
Deliverable: `P5A-CLASSIFICATION-ASSEMBLIES`  
Outcome: **CLEAR**  
Counts: 0 blockers, 0 majors, 0 minors  
Closes: `P5A6-CERT-001`

## Closure decision

`P5A6-CERT-001` is fully repaired.  There is now a trust-bearing relationship
between the detailed structured-U3 report and the 90-record coverage
certificate:

- the coverage builder receives each exact detailed U3 branch and derives its
  collision accounting, cap state, evidence, and frontier from that object;
- the checker requires exactly the eight declared U3 branch identities and
  pins each branch's available, checked, unvisited, and cap-reached values;
- it independently enforces `available = checked + unvisited`,
  `checked = min(available, visit_cap)`, and
  `cap_reached = (available > visit_cap)`;
- it requires the derived accounting string exactly once in coverage evidence,
  also requires it in each non-`111` cap, and permits a p1 frontier exactly
  when the detailed unvisited count is positive.

The accepted tuples are `(7804,7804,0,false)`,
`(6012679,262144,5750535,true)`, `(7680,7680,0,false)`,
`(10512,10512,0,false)`, `(1753204156,262144,1752942012,true)`,
`(1750545332,262144,1750283188,true)`, and the latter two tuples repeated for
the `221` and `222` profiles respectively.  Thus all eight branches are
cross-bound, and `121-WLE23`/`122-WLE23` no longer carry the false round-1
p1 frontier.

## Independent adversarial probes

I attacked the relationship with coherent in-memory mutations, so rejection
could not be explained merely by a broken arithmetic identity:

- `121-WLE23` was changed from zero unvisited collisions to the internally
  consistent tuple `(262145,262144,1,true)`, with its new p1 frontier added;
- `112-WLE23` was changed from positive unvisited collisions to the internally
  consistent tuple `(262144,262144,0,false)`, with its old frontier removed;
- `211-WLE23` had both available and unvisited totals increased by one while
  preserving all accounting identities;
- cap state was separately flipped from unreached to reached and from reached
  to unreached; and
- the detailed `121-WLE23` result was coherently changed while the coverage
  ledger was retained unchanged.

Every mutation was rejected specifically because coverage evidence was no
longer cross-bound to the detailed report.  The stock gate also contains and
passes the requested zero-to-positive, positive-to-zero, numeric-total,
unreached-to-reached, and reached-to-unreached coverage mutations in normal
and optimized modes.

## Certificate regression audit

No other certificate regression was found.  The focused gate still verifies
the exact-layout 33,245,482-byte GF(2) exhaustion certificate and rejects its
omission, duplication, reordering, rank corruption, truncation, append,
oversize, link, replacement, and same-inode mutation cases.  It recomputes the
complete line/plane/three-space universe and the 36 surviving presentations;
the certificate SHA-256 remains unchanged.

The action/tangent and K3,3 mutation suites still bind all 1,296 distinct
all-64-basis action fingerprints, the 36-element presentation stabilizer and
its kernel representation, the exact mover obstruction, and all classification
transport witnesses.  The Q/finite suite regenerates the sign cube, signed-
Gram branches, finite-extension preflight, U3 dictionary and trials.  The N3
suite preserves the unavailable-source gate and forbids promotion of unrun
predicates.  Coverage remains exactly 29 rows/90 branches with the same honest
terminal and disposition distributions.

The frozen report's canonical self-digest reconstructs exactly.  Strict JSON,
hostile schema/file, lifecycle, and atomic-writer mutation suites all pass.
The candidate remains unsigned and `in_progress`; Plan-5 deliverable
`P5A-INTEGRATION` remains `pending` and empty.  This memo closes only
`P5A6-CERT-001`; it neither closes nor otherwise adjudicates
`P5A6-ENG-001`, `P5A6-ENG-002`, or `P5A6-ENG-003`.

## Commands and results

```text
python p5_phase6_checks.py                 PASS; P5 PHASE 6 CHECKS PASS
python -O p5_phase6_checks.py              PASS; P5 PHASE 6 CHECKS PASS
python validate_claims.py                  PASS (29 live claims)
python -O validate_claims.py               PASS (29 live claims)
python -m compileall -q .                   PASS
git diff --check                           PASS

baseline detailed-report/coverage binding  ACCEPTED
all eight exact U3 tuples                  PASS
coherent zero-to-positive coverage         REJECTED (cross-bind)
coherent positive-to-zero coverage         REJECTED (cross-bind)
coherent numeric-total coverage            REJECTED (cross-bind)
unreached-to-reached cap state              REJECTED
reached-to-unreached cap state              REJECTED
coherent detailed-report-only mutation      REJECTED (cross-bind)
report canonical self-digest reconstruction PASS
```

## Frozen candidate hashes

```text
9657d6add2c1603989c1742daa08e8b492700f7a3f970052a5f367442ab564a1  plan-5.md
af37b05f4e3caf8b386c5d8fa59d21c3a5d95bb1a56c7a7c414acd208ff58720  gf2_exhaustion_certificate.bin
31f4901fa73da807e55ee5104e514e1f1f0330b4d853a4d1222d89fc495fc2e6  classification_coverage.json
98a22b7b3d769980726a8cb8c98722c2d1f403b39ddb78314dd4f86820d0b637  evidence/p5-phase-6-classification-assemblies.json
bc91ef7f0a58d10e090d51dcf626f89b9fffa4692ea93ee8f1c4e8249facc8d4  p5_phase6_checks.py
04d06dce2ac584a41ba687800efe93b5ed82c6053b7569d22f7beb07d791efd2  registry_taxonomy.json
bb3d154dceeb562ea360061b7c0aa15d0307c6a6cd0d9e00d58d422aa11122c5  claims_registry.json
a0f72d528f2a3e17968b43c1f176de767ca725694c57934684697fc82e6723be  implementation_status.json
136d293e28b1f8eda2ee65141b3850c17f200b5082999e7bf74f2ecaf9533fa2  reviews/p5-phase-6-cert-1.md
```

The report's independently reconstructed canonical payload digest is
`7e20438b71dcce9e42b90e320b7ccd7c62d33b562f3506bb233d0ef0318d57c2`.

## Proposed central review record

```json
{
  "id": "P5A-P6-CERT-2",
  "phase": 6,
  "role": "adversarial_certificate",
  "reviewer": "/root/phase2_impl",
  "outcome": "clear",
  "counts": {"blockers": 0, "majors": 0, "minors": 0},
  "reviewed_deliverables": ["P5A-CLASSIFICATION-ASSEMBLIES"],
  "findings": [],
  "closes": ["P5A6-CERT-001"]
}
```

No new adversarial-certificate finding is opened.  Subject only to the other
independent review roles, this adversarial-certificate round is clear.
