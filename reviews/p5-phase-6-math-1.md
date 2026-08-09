# Plan 5 Phase 6 mathematics/scope review — round 1

Review ID: `P5A-P6-MATH-1`  
Reviewer: `/root/phase2_impl`  
Role: independent mathematics/scope subagent  
Deliverable: `P5A-CLASSIFICATION-ASSEMBLIES`  
Outcome: **NOT CLEAR**  
Counts: 0 blockers, 0 majors, 1 minor

## Finding

- `P5A6-MATH-001` (minor): the structured-U3 coverage ledger states a
  nonexistent unexplored frontier for two of its eight exact branches.

  The frozen detailed report records the following complete p=1-window
  collision counts:

  ```text
  branch       available   checked   unvisited
  121-WLE23        7,680     7,680           0
  122-WLE23       10,512    10,512           0
  ```

  Nevertheless, both corresponding records in
  `classification_coverage.json` contain the unexplored item
  `unvisited p=1 collisions after 2^18`.  The `2^18` visit ceiling was not
  reached on either seed.  Their `EXP_INCONCLUSIVE` terminal remains correct:
  mixed-profile words of weights 3 through 23, p>=2, additional information
  sets, and every future signed-Q lift gate remain genuinely unexplored.  The
  defect is therefore localized and does not change a theorem or terminal,
  but Plan 5 section 3 rule 4 and section 11 require the coverage ledger to
  state the exact stopping frontier branch by branch.

  Fix and re-review criterion: make the U3 ledger factory branch-specific,
  omit the false frontier for `121-WLE23` and `122-WLE23`, and preferably bind
  every nonexact branch to its numeric `birthday_collisions_available`,
  `birthday_collisions_checked`, and `birthday_collisions_unvisited` values.
  Regenerate `classification_coverage.json` and the frozen candidate report,
  update their checker hashes, and add a gate comparing every U3 coverage
  record to the corresponding detailed branch.  Re-run both Phase-6 modes.

## GF(2) exhaustion and classification

The A-flattening proof is complete on the stated essential GF(2) locus.  The
four target slices span a four-space `S` in the 16-dimensional `B tensor C`
space, and no nonzero Segre point lies in `S`.  In a minimal r-term
presentation the `B tensor C` Segre points are independent: any dependence
would absorb one coefficient vector and shorten the presentation.  Therefore
the quotient `W/S` has dimensions one, two, and three for the only remaining
ranks five, six, and seven.

The certificate covers all 4,095 quotient lines, all 2,794,155 quotient
planes, and all 854,628 three-spaces spanned by available nonzero Segre
residues.  The independently recomputed maximum Segre-span ranks are 2 on a
line and 4 on a plane, excluding ranks five and six.  Rank four is excluded
by the empty zero-residue bucket, while flattening rank excludes smaller
ranks.  For rank seven, the preimage of a quotient three-space is the unique
seven-space containing `S`; exactly 36 such spaces contain seven independent
Segre points.  The four slice-coordinate solves give nonzero A factors and
pass the complete 64-coefficient target identity.  Those 36 presentations
equal the independently generated Strassen orbit, so the cap-free GF(2)
lower bound and exact value seven are valid.  No support cap or cross-field
transport enters this argument.

The four-chart projective cover `(8,4,2,1)` is the complete partition of the
15 nonzero GF(2) four-vectors by first nonzero coordinate.  All 756 factor
occurrences in the 36 presentations are covered.  Every presentation passes
the realization equations, the exact residual witness chain, and a rank-7/7
Brent-scalar solve with the unique all-one solution.  Since `GF(2)^*={1}` the
seven-slot gauge torus is trivial.  Together with the one exact action orbit,
this supports the scoped realization, scalar, generalized-theta, invariant-
separation, census, and assembly terminals.  The rational and general-field
parents remain OPEN.

## Faithful action and tangent fibers

The correction from 2,592 to 1,296 is mathematically sound.  The typed square
factor symmetry is the six-element `C3 semidirect C2`, and the 216 sandwich
actions times those six symmetries give 1,296 distinct all-64-basis linear
maps.  Every map fixes the typed matrix-multiplication target.  Their orbit on
the classified presentations has size 36 and the unordered-presentation
stabilizer `H` has order 36.

I separately generated the ambient group from the declared eight generators;
the generator orbit of the identity equals all 1,296 fingerprints.  I also
matched all `36^2=1,296` products of retained ambient descriptors to the
corresponding products of the induced 23-dimensional kernel maps.  Thus the
construction, not merely image-set closure, gives the claimed faithful
representation of `H`.

The GF(2) Brent Jacobian is recomputed at the fixed presentation with
rank/nullity 61/23.  The 36 induced maps preserve its kernel, have the stated
fixed-space histogram, a one-dimensional common invariant, and Burnside sum
8,464,032, giving 235,112 vector orbits.  Conversely, the exact target-fixing
mover sends the source to a different presentation, transports the full
23-dimensional kernel to the moved fiber, and sends basis vector zero to
`0x9d`, which fails original Jacobian rows 32, 35, 44, and 47.  This is a
valid obstruction to the two full-ambient-on-one-fiber formulations.  It does
not imply a moduli or rational tangent theorem, and none is claimed.

## K3,3 and restricted rational results

On each of the 36 classified presentations, complete 128-entry rank functions
in all three factor matroids yield exactly six simultaneous automorphisms and
one common fixed ground element.  The three circuits through that element in
each factor partition the other six elements into a colored matching.  Their
union is a connected cubic bipartite graph with its unique unordered 3+3
bipartition, hence colored `K3,3`.  The implementation exhausts all 7! ground
orders and all six legal factor orders for each representative-to-case
comparison.  There are six isomorphisms per legal factor order, and all
transport checks pass.  The optional Hamiltonian rim is correctly shown
noncanonical and is not claimed.

Over Q, the candidate checks exactly the declared single fixed Strassen
start, all `3^7=2,187` sign-cube assignments, and all seven literal pivot
restrictions.  The 15,309 pivot evaluations split into 729 +1 passes and zero
0/-1 passes at each pivot, while the full 64-coordinate solve has the unique
all-one compatible assignment.  This is only a fixed-support theorem.  The
realization/scalar attempt outside the one admitted start remains ledgered
inconclusive.

The coefficient-overlap Gram counterexample is on one exact action-stable
rational sandwich orbit: source, image, and inverse are Brent-valid; the
generator changes the Gram; the inverse returns it; correlated product-one
term gauges preserve expanded terms; and all six factor symmetries are
checked.  Its `THM-NEG` scope is confined to that recorded orbit child.

## EXP scopes, parent boundaries, and terminal accounting

The finite-extension branches correctly preflight 34,992,000 GF(4) and
263,473,523,712 GF(8) action states against the 250,000-state/3,600-second
caps and claim no normal form.  The structured-U3 dictionary has 91,125
distinct columns, rank 729 because its `111` profile is the coordinate basis,
and kernel dimension 90,396.  Global weights one and two are exhausted and
empty.  The `111`-only branch has the unique coordinate representation of the
target at weight 27, so its scoped <=23 negative result is valid.  Every other
profile remains inconclusive after one p=0 and one bounded p=1 trial, with no
candidate reaching the mandatory exact-Q lift gate.

The four N3 manifest identities and source hashes are pinned, but no
redistributable coefficient payload is present.  Accordingly all 729-equation
parent checks, source-bound predicates, pairwise rational comparisons,
tangents, lifting decisions, and degeneration probes remain at zero executed
instances.  The ledgers retain the exact per-source frontiers: 2,048
simultaneous subset records/6,147 rank queries, 621 projective scalars, 27
coordinate restrictions, 1,656 minor records, 6,619,239 restricted
seven-slot candidates, one GF(2) sieve, one exact-Q tangent, six source pairs,
and 8,586 Laurent branches per source.  `block-26` is excluded and no modular
or hash observation is promoted to rational evidence.

The taxonomy has exactly 29 Phase-6 rows and 90 distinct branch records.  Its
terminal distribution is 14 THM, 4 THM-NEG, 10 EXP_INCONCLUSIVE, and one
ENG_COMPLETE; the branch dispositions are 45 exact-positive, 7 exact-negative,
and 38 capped-inconclusive.  Apart from `P5A6-MATH-001`, branch identity,
terminal legality, and parent typing agree.  All 23 rows referenced as Phase-6
parents remain OPEN, as do all 114 normative taxonomy rows.  The candidate is
still unsigned and in progress; Phase 7 remains pending.

## Commands and results

```text
python p5_phase6_checks.py                 PASS; P5 PHASE 6 CHECKS PASS
python -O p5_phase6_checks.py              PASS; P5 PHASE 6 CHECKS PASS
python validate_claims.py                  PASS (29 live claims)
python -O validate_claims.py               PASS (29 live claims)
python -m compileall -q .                   PASS
git diff --check                           PASS

independent ambient-generator BFS          1,296/1,296 maps; PASS
independent H descriptor/map products       1,296/1,296 pairs; PASS
deep first-plane certificate reorder        REJECTED
deep first-three-space rank corruption      REJECTED
U3 report/coverage cross-bind                exposes P5A6-MATH-001
```

The required commands pass because the current checker validates the generic
U3 cap text but does not compare its frontier to the branch-specific collision
counts.  Their success therefore does not close this actionable minor.

## Frozen candidate hashes

```text
1c5da6b0738f20656fd8ffc744ba76baa64cdb81fc4caa750549aa113ca60248  plan-4.md
9657d6add2c1603989c1742daa08e8b492700f7a3f970052a5f367442ab564a1  plan-5.md
2b56da6ab55238d706975ebb92e735393e5a879714da758823e5e615eeb2dae8  classification_common.py
6b9af6a7650757d19cb0b6eebdb4e6d038cd9c5143c3aaaa4054564a0d7d75b4  gf2_exhaustion.py
af37b05f4e3caf8b386c5d8fa59d21c3a5d95bb1a56c7a7c414acd208ff58720  gf2_exhaustion_certificate.bin
0a2a67753a6ca5fe2cb542c2a1dd7e977e5b7c9b90d53ad1ac2e4f1aec1c59ae  gf2_tangent_stabilizer.py
ae40e5e93184d2e0552448103dcb4a6f53af86165d5b6718455c194f0796d84c  k33_reconstruction.py
dfd059e240d2f7ac75a100376c976bfe354418025f7ff1da1ac6157420146923  q_classification_attempts.py
42b14fff20323da3a485669bdc4986bc71242e95f56c8d3a901a2e73db9d4fbb  n3_cross_corpus.py
618135d814e46c631a945ba39681d2ec2af476638537797c45664b688cc77910  n3_degeneration_probe.py
4ceb5516ed9c74d18df0f190e41eb095251b793ded4f3c6ad07d32b901146a59  classification_assemblies.py
b3161a96c1a49cde62f9b6624c71898daf7c4b6a76129843c8cc77067e3c3cb4  classification_assemblies.md
c48c036f9e4f72682f257e116e3827e90d574e802adc10b2156359285ddb2762  classification_coverage.json
205b47fc4d0d3e297d0992a4e646cfa820a3bf466f97d3e5895b68ccfd7426c5  p5_phase6_checks.py
5f2b60e5e9ba47904a2a159fdcafa83ecd51d171f79ee820075d4fe77ce65bc1  evidence/p5-phase-6-classification-assemblies.json
bb3d154dceeb562ea360061b7c0aa15d0307c6a6cd0d9e00d58d422aa11122c5  claims_registry.json
04d06dce2ac584a41ba687800efe93b5ed82c6053b7569d22f7beb07d791efd2  registry_taxonomy.json
fa4bee61a83f925b9273dfd85d535834f2ab8505e39f89f9bb208b0c94006967  research-registry.md
1f141856ae0846846ed06b771587214b23b0361b795010fb6a0434e97fa0715e  historical_threads.json
15cb8bf2ccbede81b0b57b3886277a1fe0efb0e86b462e4512d05bc112cb6d48  implementation_status.json
6fd4bf0449ee4e5072c137cec0812ce5543c1efc7855763a9c8d841c92d3d2e6  validate_claims.py
56af65d48d8d7ba2cef96a007132ebf263094ecb6d8a5913081d958f31337e5d  verify_all.py
```

The candidate report's internal payload digest is
`d52781f0a139fe18fba0a0e1d206b8002d3a06f8e666d5f0c5bef887f4fc67ef`.

