# Plan-5 Phase 7 mathematics/scope review - round 4

- Review ID: `P5A-P7-MATH-4`
- Role: `mathematics_scope`
- Reviewer: `/root/phase7_math_review_round4`
- Deliverable: `P5A-INTEGRATION`
- Date: 2026-08-08
- Outcome: **CLEAR**
- Counts: 0 blockers, 0 majors, 0 minors
- Findings: none

## Decision

The frozen round-four checkpoint is mathematics/scope-clear.  The exact
formulation artifact contains 16 registration records and 26 closed branches,
with 22 exact analysis contexts and 22 live content-addressed formulation
sources.  Every record is aligned with its taxonomy row and integration
registration.  Registration remains a formulation status: it does not claim
that any quantum value, module lift, analytical exclusion, Lasserre bound,
Z4 hull, conductance value, topological obstruction, or Vassiliev invariant
has been executed.

The final defect from round three is repaired.  The module-lift formulation is
now exactly the five-module `G16` chain requested by the Phase-1 source:
`tensor:64`, `gadget:1000`, `syzygy:936`, `atom:34500`, and
`relator:33564`.  It has exactly 5 times 16 ordered action operands and exactly
three typed maps: `evaluation:gadget->tensor`,
`atom-boundary:atom->syzygy`, and `relator-inclusion:relator->atom`.
Both the rational and integral branches declare the exact Phase-1 GF(2)
actions and maps in their closed required-field lists.  Their reduction
isomorphisms separately check all 80 action squares and all three map squares.
There is no free source operand.

This memo makes no registry mutation.  Its prospective close set is exactly
the 23 IDs assigned to `P5A-P7-MATH-4` in the frozen collective partition,
and its prospective source-ledger set is exactly `P5-R1` and `P5-R3`.
Applying those closes remains the later final-transition step after the
independent engineering review.

## Deep audit of `P5A7-MATH-007`

### Exact source chain

- The source module order and dimensions are exactly
  `tensor:64,gadget:1000,syzygy:936,atom:34500,relator:33564` in both
  branches.  Tensor coordinates use the standard `FORMAT_222` order; gadget
  and atom coordinates use the content-addressed gadget and short-syzygy
  orders; syzygy and relator bases use the ordered Phase-1 pivot-boundary and
  one-nonpivot-plus-pivots certificates.
- The Phase-1 multiplication table has 16 labels `g00` through `g15` with
  `g00` the identity.  An independent replay checked closure, two-sided
  inverses, and all 4,096 associativity triples.
- `source_actions_mod2` requires one entrywise GF(2) matrix for each of the
  80 ordered `(module,group-element)` pairs.  Paths, source SHA-256 values,
  bases, element order, dimensions, and canonical payload hashes are part of
  the operand; a dimension, fingerprint, object label, or caller-selected
  digest cannot substitute for the matrix.
- `source_chain_maps_mod2` contains exactly the three named typed matrices,
  with exact source and target bases and content addresses.  Both branch
  schemas have `additional_properties=false`, and in both branches
  `required` equals the ordered field list including
  `source_actions_mod2` and `source_chain_maps_mod2`.

### Rational and integral comparison squares

- The rational branch is over stable `Z_(2)` lattices.  Every rational action
  and chain-map entry is a reduced pair with positive odd denominator;
  even-denominator values are rejected before reduction.  `MODQ-004` checks
  all 80 action reductions and `MODQ-005` checks all three map reductions.
- The integral branch uses primitive saturated Z lattices, unimodular actions,
  typed integral chain maps, and exact Smith certificates.  `MODZ-003` checks
  all 80 action reductions against the exact Phase-1 actions, while
  `MODZ-005` separately compares all three reduced integral maps with the
  exact Phase-1 maps through source and target isomorphisms.  Internal
  equivariance or invertibility alone cannot satisfy completion.
- Tangent data are not an operative module, action, or map.  There is no
  `S-TANGENT` source and no tangent inclusion.  The 23-dimensional
  Brent-Jacobian tangent kernel and later order-36 presentation-stabilizer
  action occur only in the explicit nonclaim that keeps them outside this
  five-module `G16` row.

### Independent hostile probes

Eighteen semantic mutations were tested after recomputing the mutated
canonical payload and temporarily repinning that payload inside a disposable
process.  This ensured rejection came from the semantic checks rather than
only from the frozen top-level digest.  The rejected mutations covered:

- removing either source-action or source-map field from either branch;
- forged or unrelated action and map sources in either branch;
- mismatched rational and integral action-reduction operands;
- mismatched rational and integral map-reduction operands;
- invertible but nonintertwining reduction isomorphisms in either branch;
- even denominators in rational actions or rational chain maps; and
- tangent context or tangent-action residue.

The canonical checker also carries the corresponding self-hash-recomputed
hostile fixtures.  The ordinary and optimized Phase-7 runs rejected all of
them.

## Prior mathematics remediation findings

- `P5A7-MATH-001` is repaired: all 16 terminal registrations are exact typed
  schemas or the one named concrete protocol, not promises to fill fields
  later.  Every branch has a closed required list, strict types, invariants,
  and branch-specific completion tests.
- `P5A7-MATH-002` is repaired: the 22 contexts separate C, Q, Z, GF(2),
  mixed Q/Z-to-GF(2), real-PSD, and Z/4Z semantics.  All record dependencies
  resolve to live content-addressed mathematical or computational sources.
- `P5A7-MATH-003` is repaired: the quantum row fixes the CVZ order-three
  singleton convention, normalized `GL(2,C)^3` orbit, complete projective
  orbit-closure marginal polytope, base-two entropy, the equality
  `E^theta=E_theta=max sum theta_i H_2`, and `F=2^E`.  Exact symbolic values
  and rigorous whole-polytope upper bounds are distinct result kinds, and the
  finite-degree Kronecker/projector object remains explicitly approximate.
- `P5A7-MATH-004` is repaired: the rational branch has five exact stable
  `Z_(2)` lattices, odd-denominator actions and maps, exact source bindings,
  and separate action/map reduction squares.
- `P5A7-MATH-005` is repaired: `W0` through `W6` have distinct
  characteristic-zero cardinality equations, 1,000 integer Boolean
  variables, all 64 syndrome equations, six bounded carry bits per row, and
  an exact GF(2) parity/carry bridge.  An independent check covered every row
  sum 0 through 64 and both target bits, all 130 cases.
- `P5A7-MATH-006` is repaired: the Vassiliev target is the framed cyclic chord
  diagram quotient by complete 4T only.  It excludes 1T and implicit
  deframing, and the raw defining-representation `gl_n` one-chord contraction
  is `n^2`; direct matrix-unit checks were replayed for `n=1` through `6`.
- `P5A7-MATH-007` is repaired by the exact five-module action/map formulation
  and separate reduction squares audited above.

## All 16 registration records and all 26 branches

| Registration | Branches | Mathematics/scope disposition |
|---|---|---|
| `RR-FOUNDATION-TK/AUT-EPSILON-FINITE-ATTEMPT` | `FINITE-DICTIONARY-AUTOMORPHISMS` | Exact fixed 64-by-1000 GF(2) epsilon automorphism schema, with `Q*E=E*P`, exhaustive pair-list evidence, and Conjecture TK left OPEN. |
| `RR-P5-DVC-KL-STRATA` | `FORMULATION` | Exact complex projective DVC domain: six nonzero strata, seven cover edges, every comparable interval, normalization, and typed recurrence or IC-resolution certificates. |
| `RR-P5-FRAMED-VIRTUAL-SIGNATURE-ESCAPE` | `FRAMED-VIRTUAL-N2`, `HIGHER-N` | Two disjoint characteristic-zero schemas with exact evaluation, branch-specific moves/actions, invariance, and a non-tautology witness; no invariant theorem is claimed. |
| `RR-P5-FULL-WEIGHT-ENUMERATOR/TYPED-FORMULATION` | `ROW-CODE-FORMULATION`, `SYZYGY-CODE-FORMULATION` | Complete linear-code domains for `S^perp/M(epsilon)` and `S/M*(epsilon)` remain separate; the affine goal coset is excluded. |
| `RR-P5-MODULE-LIFTS/FORMULATION` | `RATIONAL-LIFT-FORMULATION`, `INTEGRAL-LIFT-FORMULATION` | Exact five-module `G16` inputs, 80 actions, three maps, stable Q/Z lattices, and separate action/map reduction squares; no tangent lift or lift execution is claimed. |
| `RR-P5-QUANTUM-FUNCTIONALS` | `FORMULATION` | Exact singleton CVZ variational functional and symbolic certificate grammar, with finite-degree projector approximation kept separate. |
| `RR-P5-SHITOV-GEOMETRIC-MECHANISM` | `FORMULATION` | Exact-Q tensors, block embeddings, both component rank certificates, strict direct-sum decomposition, and incidence certificate; incidence alone is insufficient. |
| `RR-P5-SIGNED-COSET-MACWILLIAMS` | `FORMULATION` | All `2^64` signed characters and all 1,001 exact Krawtchouk coefficient identities, with total coset size `2^936`; it is not Greene data. |
| `RR-P5-SIGNED-GRAM-DETERMINANT-GROWTH` | `FORMULATION` | Every declared finite tensor-power level has exact Gram, determinant, rank, Smith, singular-branch, and normalization data; no limiting law follows. |
| `RR-P5-SPARSE-BASIS-BEAM-PERFORMANCE` | `FORMULATION` | Concrete deterministic GF(2) protocol comparing 34,500 raw moves with the greedy 936-vector basis at width 128 and depth 12. |
| `RR-P5-STRUCTURED-BASIN-CONDUCTANCE` | `FORMULATION` | Exact Cayley kernel on all `2^936` states, basins `B_r={x:wt(x)<=r}` for 7, 15, and 23, exact boundary flow, and a complete TV horizon/tail certificate. |
| `RR-P5-TOPOLOGICAL-RANK7-PROOF` | `FORMULATION` | Universal rank-at-most-six case cover, exact chain data, compatible maps, cocycle vanishing on every case, and nonzero target pairing; existing lower bounds cannot substitute. |
| `RR-P5-VASSILIEV-WEIGHT-SYSTEMS` | `FORMULATION` | Framed complete-4T quotient, raw defining-representation `gl_n` evaluations, exact layer/move binding, and nonzero one-chord `n^2` witness. |
| `RR-P7-ANALYTICAL-WEIGHT6-EXCLUSION/U2-GF2-EXACT-ATTEMPT` | `W0`, `W1`, `W2`, `W3`, `W4`, `W5`, `W6` | Seven distinct Q/Z Boolean-cardinality systems with bounded carries, exact GF(2) bridges, closed proof rules, and non-enumerative contradiction targets. |
| `RR-P7-EXACT-LASSERRE-BOUND/FORMULATION` | `FORMULATION`, `CERTIFICATE-GATE` | Exact-Q Boolean/carry ideal, objective/level grammar, real PSD via rational Gram factors, bounded multipliers, and coefficientwise identity. |
| `RR-P7-Z4-HULL/FORMULATION` | `FORMULATION` | Complete Z/4Z code, dual, hull, residue/torsion codes, Lee and symmetrized enumerators, and exact transform certificates; no construction or parent theorem follows. |

The table covers exactly 16 records and 26 branches.  All 26 branch schemas
have `additional_properties=false`, and every required list equals its exact
ordered field list.

## Exact ordered 34-ID audit

The order below is exactly
`future_final_review_contract.each_review_audits_all_finding_ids`.  A
"supported" disposition is an audit result only; no close event is written by
this memo.

| # | Finding ID | Round-four mathematics/scope audit |
|---:|---|---|
| 1 | `R1-B1` | Supported: Plan 5 is explicitly finite and field-scoped, and every general/rational endpoint in the 46-row OPEN partition remains visible. |
| 2 | `R1-B2` | Supported: Phase 6 binds the cap-free GF(2) exhaustion, theta, realization, scalar/Brent, `r<=6`, exact-value, and assembly chain. |
| 3 | `R1-B3` | Supported: affine goal coset, row code with `M(epsilon)`, and syzygy code with `M*(epsilon)` remain three distinct domains. |
| 4 | `R1-B4` | Supported: the exact F7 certificate terminates only the declared graphic `M(epsilon)` branch; cographic and knot consequences remain excluded. |
| 5 | `R1-M1` | Supported: the pair-groupoid quotient, injective relation-cell tier, trivial categorical isotropy, and source-dependent cost coboundary are stated coherently. |
| 6 | `R1-M2` | Supported: constructor V1 remains inconclusive, correspondence is not activated, and the wider knot framework is not retired. |
| 7 | `R1-M3` | Supported: attempt terminals are THM, scoped THM-NEG, or EXP_INCONCLUSIVE with ledgers; REGISTERED remains a nonexecution status. |
| 8 | `R1-M4` | Supported: every F-13 front has a typed child, exact attempt, registration, or signed deferral, including analytical, Lasserre, module, and Z4 fronts. |
| 9 | `R1-M5` | Supported: the chart weight-5/6 frontier remains inconclusive and is not conflated with the separate cap-free GF(2) exact-value chain. |
| 10 | `R1-REC` | Supported: the objective, phased composition, non-goals, and two-final-review closeout implement the recommendation. |
| 11 | `R2-1` | Supported: full rational classification is an explicit non-goal and no maximal endpoint is promoted. |
| 12 | `R2-2A` | Supported: the GF(2) lower/value, realization, scalar, exhaustive-infeasibility, and assembly children have independent exact evidence. |
| 13 | `R2-2B` | Supported: relation bridges close only the fixed U2/GF(2) child; the general parent remains OPEN. |
| 14 | `R2-2C` | Supported: the F-13 cluster is fully assigned to typed attempts, registrations, terminals, or signed deferrals. |
| 15 | `R2-3` | Supported: all 114 taxonomy rows and every OPEN-row resolution are covered by the exact global audit. |
| 16 | `R3-M1` | Supported: `A/K ~= S`, trivial Picard-groupoid `pi1`, shifted classifying-space groups, and the 33,564 relation-generator module are kept distinct. |
| 17 | `R3-M2` | Supported: GF(2) Jacobian rank 61/nullity 23 is independently recomputed and never inherited from characteristic zero. |
| 18 | `R3-M3` | Supported: 2,592 descriptors, 1,296 faithful target maps, and the order-36 presentation stabilizer are distinguished and correctly scoped. |
| 19 | `R3-M4` | Supported: signed integer atom lifts and integer-zero evaluation precede the capped saturated-kernel/torsion attempt; no GF(2)-to-Z inference is made. |
| 20 | `R3-M5` | Supported: 120 historical threads and 18 policy exclusions have zero dangling research dispositions, including exact word distance. |
| 21 | `R3-M6` | Supported: all three source-review artifacts, hashes, IDs, normalizations, and dispositions resolve exactly. |
| 22 | `P5A7-MATH-001` | Supported and repaired by the 16 exact records and 26 closed typed branch schemas. |
| 23 | `P5A7-MATH-002` | Supported and repaired by the exact context, source, dependency, basis, and content-address bindings. |
| 24 | `P5A7-ENG-001` | Supported structurally: Phase 6 binds the exact Phase-7 report object/digest and delegates complete state-aware validation. |
| 25 | `P5A7-ENG-002` | Supported: the full manifest contains the exact ordered Plan-5 Phase 0 through Phase 7 gates and markers. |
| 26 | `P5A7-ENG-003` | Supported: central status validation covers unsigned and reconstructed-final states and rejects malformed or duplicated lifecycle rows. |
| 27 | `P5A7-ENG-004` | Supported: final memos require exact outcome, identity, role, reviewer, zero counts, checkpoint bindings, 34 IDs, three ledgers, and distinct bytes. |
| 28 | `P5A7-MATH-003` | Supported and repaired by the exact CVZ singleton entropy/moment-polytope definition and symbolic result certificate. |
| 29 | `P5A7-MATH-004` | Supported and repaired by stable `Z_(2)` bases, odd-denominator actions/maps, and exact source/action/map reductions. |
| 30 | `P5A7-MATH-005` | Supported and repaired by exact Q/Z cardinalities, bounded carries, and the complete GF(2) bridge for `W0` through `W6`. |
| 31 | `P5A7-MATH-006` | Supported and repaired by the framed 4T-only quotient and raw `gl_n` one-chord `n^2` convention. |
| 32 | `P5A7-ENG-005` | Supported structurally: frozen and final lifecycles are separated, and the disposable transition contract validates the authorized final delta. |
| 33 | `P5A7-MATH-007` | Supported and repaired by the exact five-module, 80-action, three-map source and reduction-square contract audited above. |
| 34 | `P5A7-ENG-006` | Supported structurally: the immutable unsigned snapshot stores exact raw bytes plus canonical digests for reviews, findings, and status, and final reconstruction must equal those frozen bytes. |

The prospective mathematics close partition is exactly:

```text
R1-B1 R1-B2 R1-B3 R1-B4 R1-M1 R1-M2 R1-M3 R1-M4 R1-M5 R1-REC
R3-M1 R3-M2 R3-M3 R3-M4 R3-M5 R3-M6
P5A7-MATH-001 P5A7-MATH-002 P5A7-MATH-003 P5A7-MATH-004
P5A7-MATH-005 P5A7-MATH-006 P5A7-MATH-007
```

That is 23 unique IDs.  Together with the engineering partition's 11 IDs it
is disjoint and exhaustive over all 34 IDs.

## Source-review ledger audit

- `P5-R1` binds `reviews/p5-review-1.md` at
  `78f47e14a999fbc9f12791cdafa9b45282131484a766c445639cff374fcbd470`
  and contains exactly `R1-B1`, `R1-B2`, `R1-B3`, `R1-B4`, `R1-M1`,
  `R1-M2`, `R1-M3`, `R1-M4`, `R1-M5`, `R1-REC`, with one ordered
  disposition per ID and the exact `R1-REC` normalization.  It is assigned
  prospectively to this mathematics review.
- `P5-R2` binds `reviews/p5-review-2.md` at
  `4d0b72de28b48f65f44033dd0524a2f1efaae81fc4d412c6796fd5dbc3de0b28`
  and contains exactly `R2-1`, `R2-2A`, `R2-2B`, `R2-2C`, `R2-3`, with
  exact `R2-2A/B/C` to plan `R2-2a/b/c` normalization.  It was audited here
  and is assigned prospectively to engineering.
- `P5-R3` binds `reviews/p5-review-3.md` at
  `e5b5d754748472712cd9cbd19efb2c773e5ccd9991d3f4d15baf90a8451c443c`
  and contains exactly `R3-M1` through `R3-M6`, with one ordered disposition
  per ID.  It is assigned prospectively to this mathematics review.

All three remain `pending_final_review` in the frozen candidate, as required.
Their 10/5/6 finding domains are disjoint and their ordered union is exactly
the first 21 IDs of the required audit.

## Provenance, scope, and lifecycle

- All 22 structured formulation source hashes and all 10 separately reviewed
  source hashes match live bytes.  The structured canonical payload recomputes
  to `702126b468aca6db4bb0eded591e0864ab993a8b4d144552d8010f599b2d4ebd`.
- All 16 taxonomy contexts equal their integration contexts and their exact
  structured contexts.  Every registration's dependency order equals its
  structured source order, and every source-file order resolves from those
  bindings.
- The 114-row taxonomy partition is `OPEN=46`, `THM=22`,
  `ENG_COMPLETE=3`, `EXP_INCONCLUSIVE=21`, `THM-NEG=5`,
  `REGISTERED=16`, and `DEFERRED=1`.  Every OPEN row has its exact child,
  ledger, or signed-deferral resolution; no general/rational theorem is
  inferred from a restricted child.
- The historical inventory has 120 threads, 18 policy exclusions, and zero
  dangling dispositions.
- The review history contains exactly the six prior Phase-7 negative review
  records and the finding history contains the 13 corresponding open
  remediation findings in order.  The frozen candidate contains no round-four
  registry record, close event, aggregate, or completed status.
- `P5A-INTEGRATION` remains exactly `in_progress`, with empty evidence and
  review-ID arrays and a null waiver.  This is the correct unsigned state for
  independent final review.

## Commands and independent probes

The following executable gates passed with identical substantive results:

```text
python p5_phase7_checks.py
python -O p5_phase7_checks.py
python validate_claims.py
python -O validate_claims.py
```

Additional read-only probes independently:

- recomputed the formulation and integration canonical payload hashes;
- recomputed all 22 formulation-source and 10 reviewed-source file hashes;
- checked all 16 row/context/source/branch alignments and all 26 closed field
  lists;
- verified the `G16` table identity, closure, inverses, and all associativity
  triples;
- checked the five module dimensions, 80 action domain, and three exact map
  typings in both branches;
- ran the 18 repinned hostile module mutations described above;
- exhausted the 130 row-sum/target-bit parity-carry cases and checked seven
  distinct branch byte digests for `W0` through `W6`;
- recomputed the raw one-chord `gl_n` contraction for `n=1..6`; and
- verified the exact 34-ID order, 23/11 close partition, three ledger hashes,
  prior finding sequence, and unsigned status row.

No broad final-stage run was needed for this mathematics review.

## Frozen checkpoint

The supplied hashes matched before review, after every executable probe, and
immediately before this memo was written:

```text
9657d6add2c1603989c1742daa08e8b492700f7a3f970052a5f367442ab564a1  plan-5.md
f948d2fa3c405e3409bcb27800a27b10669ae9d210fd3e698442035e927e0428  registry_taxonomy.json
61bc1f769fcdeac9407e58ec230080213e94f394c1f8105e25d8ddde76c06187  evidence/p5-phase-7-integration.json
26bc5e4e1e3fbdc7183c64454bbfb6a29b10af718445f049f8cb387f90e8fa43  evidence/p5-phase-7-formulations.json
03fae9199fe200441d1de87913a43d7e763d5c7f97e915dc587d8a56360d5f98  evidence/p5-phase-7-reviewed-sources.json
16c6266a220f134b34b44688a29038267ab3c72668d66d3fb5dd9c8bdf25c471  evidence/p5-phase-7-unsigned-snapshot.json
4296d19243427807d75342a4ef3d2ea0f64a8db6fc09f40e2ec576236faad5a1  p5_phase7_checks.py
c2e9f8c6cbd43638094db0e86ea0712b4221f8890295b35c3aba7baf4651bd0b  p5_phase6_checks.py
e4b4b1d75bfe96e6df7bbe524a93e93137889c9e4355587a09e7ce42a5e2eec0  p5_phase7_final_stage.py
5a3e2503b4ee6321ba3975344a4a75031c5f5ebc5360782555704ecffde12852  implementation_status.json
bbff2d72b4e9864fc3643534d817e339930348b955eb45a0c9100d967bdc1b9f  reviews/reviews.json
c12259a4002c39a39632719bf4af851ad37df03652797add8e89d7556d9f764f  reviews/finding-domains.json
```

## Final attestation

P5-PHASE-7-FINAL-ATTESTATION-V2: {"audited_finding_ids":["R1-B1","R1-B2","R1-B3","R1-B4","R1-M1","R1-M2","R1-M3","R1-M4","R1-M5","R1-REC","R2-1","R2-2A","R2-2B","R2-2C","R2-3","R3-M1","R3-M2","R3-M3","R3-M4","R3-M5","R3-M6","P5A7-MATH-001","P5A7-MATH-002","P5A7-ENG-001","P5A7-ENG-002","P5A7-ENG-003","P5A7-ENG-004","P5A7-MATH-003","P5A7-MATH-004","P5A7-MATH-005","P5A7-MATH-006","P5A7-ENG-005","P5A7-MATH-007","P5A7-ENG-006"],"audited_source_ledgers":["P5-R1","P5-R2","P5-R3"],"checkpoint_bindings":[{"path":"plan-5.md","sha256":"9657d6add2c1603989c1742daa08e8b492700f7a3f970052a5f367442ab564a1"},{"path":"registry_taxonomy.json","sha256":"f948d2fa3c405e3409bcb27800a27b10669ae9d210fd3e698442035e927e0428"},{"path":"evidence/p5-phase-7-integration.json","sha256":"61bc1f769fcdeac9407e58ec230080213e94f394c1f8105e25d8ddde76c06187"},{"path":"evidence/p5-phase-7-formulations.json","sha256":"26bc5e4e1e3fbdc7183c64454bbfb6a29b10af718445f049f8cb387f90e8fa43"},{"path":"evidence/p5-phase-7-reviewed-sources.json","sha256":"03fae9199fe200441d1de87913a43d7e763d5c7f97e915dc587d8a56360d5f98"},{"path":"evidence/p5-phase-7-unsigned-snapshot.json","sha256":"16c6266a220f134b34b44688a29038267ab3c72668d66d3fb5dd9c8bdf25c471"},{"path":"research-registry.md","sha256":"f22b5d58ff6061ab6796bfe47efc0a4708542cb0a1bde03d040269538ea07f00"},{"path":"implementation_status.json","sha256":"5a3e2503b4ee6321ba3975344a4a75031c5f5ebc5360782555704ecffde12852"},{"path":"p5_phase7_checks.py","sha256":"4296d19243427807d75342a4ef3d2ea0f64a8db6fc09f40e2ec576236faad5a1"},{"path":"p5_phase7_final_stage.py","sha256":"e4b4b1d75bfe96e6df7bbe524a93e93137889c9e4355587a09e7ce42a5e2eec0"},{"path":"p5_phase6_checks.py","sha256":"c2e9f8c6cbd43638094db0e86ea0712b4221f8890295b35c3aba7baf4651bd0b"},{"path":"validate_claims.py","sha256":"12f52d535c87d33e5dea5afe5535a6bc4921c3fab3f8bd3487bdb2ff12d1431f"},{"path":"verify_all.py","sha256":"36dfdceeaebf92b58aaeae508665ac0c36eac020914ac16f37d0481843476d1f"},{"path":"reviews/reviews.json","sha256":"bbff2d72b4e9864fc3643534d817e339930348b955eb45a0c9100d967bdc1b9f"},{"path":"reviews/finding-domains.json","sha256":"c12259a4002c39a39632719bf4af851ad37df03652797add8e89d7556d9f764f"}],"counts":{"blockers":0,"majors":0,"minors":0},"deliverable_id":"P5A-INTEGRATION","outcome":"clear","record_type":"P5-PHASE-7-FINAL-ATTESTATION-V2","review_id":"P5A-P7-MATH-4","reviewer":"/root/phase7_math_review_round4","role":"mathematics_scope","schema_version":2}
