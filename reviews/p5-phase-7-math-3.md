# Plan-5 Phase 7 mathematics/scope review — round 3

- Review ID: `P5A-P7-MATH-3`
- Role: `mathematics_scope`
- Reviewer: `/root/phase7_math_review_round3`
- Deliverable: `P5A-INTEGRATION`
- Date: 2026-08-08
- Outcome: **NOT CLEAR**
- Counts: **0 blockers, 1 major, 0 minors**
- Findings: `P5A7-MATH-007`
- Closes: none

## Decision

The round-three checkpoint repairs the four mathematical defects reported in
round two.  In particular, it now records the CVZ order-three singleton
functional with base-two entropy and its complete moment-polytope variational
domain; equips the rational module-lift branch with stable
`Z_(2)` lattices and odd-denominator reduction; separates the seven exact
cardinality systems `W0` through `W6` from their GF(2) parity images; and uses
the coherent framed raw defining-representation `gl_n` target modulo complete
4T only, with the one-chord value `n^2` explicitly forbidding 1T.

The checkpoint is nevertheless not mathematics/scope-clear.  The separate
integral module-lift branch is a closed input schema whose mod-two comparison
uses an undeclared source action and never compares the reduced integral chain
maps with the exact Phase-1 chain maps.  Content-addressing the source files
does not bind those missing mathematical operands.  Consequently the branch
does not define what it means for the supplied integral representation and
intertwiners to lift the exact Phase-1 module chain, even though the taxonomy,
research rendering, and terminal `REGISTERED` row say that it does.

No source finding, remediation finding, source ledger, aggregate, or lifecycle
row is closed by this review.  This negative memo contains no final-clear
attestation.

## Finding

### `P5A7-MATH-007` — major — the integral module-lift branch has a free mod-two target and no source-chain reduction equality

Locations:

- `evidence/p5-phase-7-formulations.json:83-88`, especially the
  `INTEGRAL-LIFT-FORMULATION` object on line 86;
- `p5_phase7_checks.py:559-592`, where the special mathematical module check
  selects only `branches[0]`, the rational branch;
- `research-registry.md:362`, which says both branches are bound to the exact
  Phase-1 modules.

The record-level source table is content-addressed correctly, but each source
entry has only `{source_id, path, sha256, object_ids}`.  Labels such as
`MODULE_CHAIN` are provenance labels; they are not typed projections that
define matrices or maps inside a branch input.  The integral branch's own
closed `required`/`fields` list is exactly:

```text
group_table
source_modules
integral_actions
primitive_lattice_bases
integral_chain_maps
smith_certificates
reduction_isomorphisms
```

That list has two exact defects.

1. `MODZ-003` requires
   `rho_Z mod 2 isomorphic to source_actions_mod2`, but
   `source_actions_mod2` is not a declared field or a formally resolved
   branch constant.  The sibling rational branch explicitly requires
   `source_actions_mod2`, confirming that the file-level provenance list is
   not being used as a substitute for that input.  The integral
   `source_modules` field fixes only six names/dimensions, and its
   `reduction_isomorphisms` field says only "one per source module"; neither
   supplies the 16 action matrices or an intertwining equation.
2. `integral_chain_maps` need only have the same names as the rational branch
   and commute with `rho_Z`.  No field binds the exact Phase-1 GF(2) source
   chain maps, and no invariant requires
   `red_2(integral_chain_maps)` to equal those maps through the reduction
   isomorphisms.  This is precisely the comparison that the rational branch
   states in `MODQ-005`.  `MODZ-COMPLETE` mentions "chain squares" and "six
   mod-2 identifications", but a completion-test sentence cannot quantify an
   object absent from the closed input grammar or supply the missing chain-map
   equality.

Thus two candidate interpretations can have identical values for every
declared integral input while choosing different intended Phase-1 action/map
targets.  The branch grammar cannot distinguish them.  Group laws,
unimodularity, lattice saturation, and equivariance of the integral maps prove
only that an integral module chain was supplied, not that it reduces to the
specific Phase-1 GF(2) module chain.  This is a formulation defect, not a
demand that the OPEN module-lift research program be executed.

The current checker pins the malformed bytes but does not cure the free
operand.  Its round-three semantic module check explicitly selects only the
rational branch, and there is no `INTEGRAL-LIFT-FORMULATION` or `MODZ-*`
semantic guard in `p5_phase7_checks.py`.

Required acceptance:

1. Add exact declared inputs for the six Phase-1 GF(2) action families and all
   named Phase-1 GF(2) chain maps, or add a typed content-addressed
   `source_module_chain_binding` whose schema resolves those exact matrices,
   bases, group-element order, source/target module names, and maps.  Opaque
   `object_ids` are insufficient.
2. Strengthen `reduction_isomorphisms` to give one exact isomorphism for every
   module and require it to intertwine every reduced integral action with the
   corresponding exact Phase-1 action.
3. Add a separate exact invariant requiring every reduced integral chain map
   to equal the corresponding Phase-1 chain map through the source and target
   reduction isomorphisms.  Preserve exact evaluation, atom-boundary, relator
   inclusion, and tangent-inclusion typing.
4. Make `MODZ-COMPLETE` replay those action and chain-map comparison squares,
   not merely group laws, saturation, or internal equivariance.
5. Extend the checker with independent hostile mutations for an absent/forged
   source-chain binding, one mismatched reduced action, one mismatched reduced
   chain-map entry, and a reduction isomorphism that is invertible but fails
   to intertwine.  Each must fail after canonical self-hash recomputation.
6. Rebind the exact repaired formulation in the taxonomy, integration report,
   reviewed-source manifest, and research rendering, register this finding
   monotonically, and require a fresh independent mathematics/scope review.

## Round-two mathematical remediation audit

### `P5A7-MATH-003` — repaired

The quantum record now fixes the lower CVZ singleton functional
`F_theta=2^(E_theta)` and, for singleton support, its equality with the upper
functional.  It fixes a rational probability vector on the three singleton
factors, normalized `GL(2,C)^3` orbit points, trace-one sorted one-body
marginals, base-two entropy with `0 log 0=0`, and the complete projective
orbit-closure moment polytope.  The orbit supremum is identified with the
polytope maximum.  Exact outputs are symbolic entropy expressions with a
global concavity/face/KKT certificate, or are explicitly labeled rigorous
upper bounds over the whole polytope; generic algebraicity is disclaimed.

The fixed-degree Kronecker/projector object is separately typed: it covers
every length-at-most-two partition triple at its declared degree, recomputes
ordinary symmetric-group character inner products and projectors, and is
labeled `finite_degree_only`.  It expressly forbids identifying the finite
projector maximum with the asymptotic functional.  This matches the primary
CVZ singleton convention and repairs the prior missing defining equation.

### `P5A7-MATH-004` — repaired at its reported rational branch

The rational branch now supplies exact ordered `Z_(2)` lattice bases on all
six modules, odd-denominator action and chain-map matrices, inverse/stability
certificates, the coefficientwise map
`a/b -> (a mod 2)(b mod 2)^(-1)`, and exact reduction isomorphisms for actions
and named chain maps.  Reduced even denominators are rejected before any
comparison.  `P5A7-MATH-007` concerns the distinct integral branch and does
not negate this rational-branch repair.

### `P5A7-MATH-005` — repaired

Every `Ww`, `0 <= w <= 6`, has 1,000 integer Boolean `x` variables, six
Boolean carry bits for each of all 64 row supports, exact characteristic-zero
equations
`sum_(i in J_c) x_i - Phi_c - 2 kappa_c = 0`, a proved coefficientwise GF(2)
reduction/unique-carry bridge, and the exact characteristic-zero cardinality
equation `sum_i x_i=w`.  The certificate-kind-specific rule lists are closed,
and every branch must derive a typed exact contradiction.  The seven formal
axiom byte sets differ by their integer cardinality constants, so the even
branches no longer collapse to `W0` and the odd branches no longer collapse
to `W1`.  Missing-bridge, parity-only, and specifically `W6 -> W0` mutations
are represented in the completion grammar and checker.

### `P5A7-MATH-006` — repaired

The Vassiliev record now uses framed cyclic chord diagrams modulo the complete
4T rows only.  It forbids 1T, isolated-chord deletion, and implicit deframing;
binds layer projection and move differences to that same framed quotient; and
requires raw defining-representation `gl_n` contractions to annihilate the 4T
span.  The degree-one witness explicitly recomputes
`sum_(i,j) tr(E_ij E_ji)=n^2`, records the nonzero class of the one-chord
diagram, and rejects every raw-`gl_n`-plus-1T mutation.

## Audit of all 16 registration records and all 26 branches

| Registration and branch domain | Round-three mathematics/scope result |
|---|---|
| `RR-FOUNDATION-TK/AUT-EPSILON-FINITE-ATTEMPT` — `FINITE-DICTIONARY-AUTOMORPHISMS` | Scope-clear parameter schema for the fixed 64-by-1000 GF(2) epsilon map, exact labels, `Q*E=E*P`, group laws, and exhaustive finite-list evidence; Conjecture TK remains OPEN. |
| `RR-P5-DVC-KL-STRATA` — `FORMULATION` | Scope-clear over `C/PGL(2,C)^3`: exactly six nonzero strata, the seven fixed cover edges, all comparable intervals, normalization, and exact recurrence/resolution certificates. |
| `RR-P5-FRAMED-VIRTUAL-SIGNATURE-ESCAPE` — `FRAMED-VIRTUAL-N2`; `HIGHER-N` | Scope-clear as two disjoint characteristic-zero schemas with exact evaluation, branch-specific moves/actions, invariance, and non-tautology witnesses; no invariant theorem is executed. |
| `RR-P5-FULL-WEIGHT-ENUMERATOR/TYPED-FORMULATION` — `ROW-CODE-FORMULATION`; `SYZYGY-CODE-FORMULATION` | Scope-clear: `S^perp/M(epsilon)` and `S/M*(epsilon)` have separate complete domains and normalizations; the affine goal coset is excluded. |
| `RR-P5-MODULE-LIFTS/FORMULATION` — `RATIONAL-LIFT-FORMULATION`; `INTEGRAL-LIFT-FORMULATION` | Rational branch is repaired and scope-clear.  Integral branch is not registration-complete under `P5A7-MATH-007`: its exact source action is a free operand and its reduced chain maps are never identified with the Phase-1 source chain. |
| `RR-P5-QUANTUM-FUNCTIONALS` — `FORMULATION` | Scope-clear under the exact CVZ singleton convention, exhaustive moment polytope, symbolic output certificate, and distinct finite-degree projector approximation. |
| `RR-P5-SHITOV-GEOMETRIC-MECHANISM` — `FORMULATION` | Scope-clear exact-Q witness schema: both component ranks need upper and lower certificates, the shorter direct-sum decomposition is checked exactly, and incidence/degeneration data alone are insufficient. |
| `RR-P5-SIGNED-COSET-MACWILLIAMS` — `FORMULATION` | Scope-clear: all `2^64` signed dual characters, all 1,001 Krawtchouk coefficient identities, integrality/nonnegativity, and size `2^936`; it remains outside Greene. |
| `RR-P5-SIGNED-GRAM-DETERMINANT-GROWTH` — `FORMULATION` | Scope-clear finite-level tower proxy with exact Gram, determinant, Smith, singular-branch, and normalization data; no rank, descent, or asymptotic claim. |
| `RR-P5-SPARSE-BASIS-BEAM-PERFORMANCE` — `FORMULATION` | Scope-clear concrete protocol: fixed source/move bytes, naive start, raw 34,500 versus greedy 936 moves, width 128, depth 12, deterministic ordering, and exact replay metrics. |
| `RR-P5-STRUCTURED-BASIN-CONDUCTANCE` — `FORMULATION` | Scope-clear exact finite-chain schema: all `2^936` states, the uniform 34,500-move kernel, radii 7/15/23, exact boundary flow, detailed balance/irreducibility, and exact TV horizon/tail evidence. |
| `RR-P5-TOPOLOGICAL-RANK7-PROOF` — `FORMULATION` | Scope-clear research schema requiring a universal rank-at-most-six case cover, compatible chain maps, a vanishing obstruction on every case, and nonzero target pairing; existing lower bounds cannot substitute. |
| `RR-P5-VASSILIEV-WEIGHT-SYSTEMS` — `FORMULATION` | Scope-clear framed raw `gl_n` schema modulo complete 4T only, with exact projection/move binding and the one-chord `n^2` witness forbidding 1T. |
| `RR-P7-ANALYTICAL-WEIGHT6-EXCLUSION/U2-GF2-EXACT-ATTEMPT` — `W0`; `W1`; `W2`; `W3`; `W4`; `W5`; `W6` | All seven branches are now soundly separated by exact characteristic-zero cardinality, bounded carries, the complete GF(2) bridge, closed proof rules, and non-enumerative contradiction targets. |
| `RR-P7-EXACT-LASSERRE-BOUND/FORMULATION` — `FORMULATION`; `CERTIFICATE-GATE` | Scope-clear: exact-Q Boolean/carry ideal and objective/level grammar, real PSD through rational Gram factors, bounded multipliers, and coefficientwise identity; solver output remains non-evidence. |
| `RR-P7-Z4-HULL/FORMULATION` — `FORMULATION` | Scope-clear over `Z/4Z`: complete code/dual/hull, residue/torsion, Lee and symmetrized enumerators, exact transforms, and no construction or maximal-parent claim. |

This table covers exactly 16 records and 26 branches.  The single failed
branch is enough to invalidate the terminal registration deliverable; the
other 25 branches received no new mathematical objection.

## Exact ordered 32-finding audit

The order below is exactly
`future_final_review_contract.each_review_audits_all_finding_ids`.  The word
"supported" is an audit disposition only, never a close event.

| # | Finding ID | Round-three mathematics/scope audit |
|---:|---|---|
| 1 | `R1-B1` | Supported: the objective and section 15 honestly limit completion to finite/bounded and GF(2)-scoped assemblies; every maximal rational/general parent remains OPEN. |
| 2 | `R1-B2` | Supported: the Phase-6 report and coverage bind the cap-free GF(2) exhaustion, theta, realization, scalar/Brent, `r<=6`, exact-value, and final assembly chains. |
| 3 | `R1-B3` | Supported: the affine goal coset, row code with `M(epsilon)`, and syzygy code with `M*(epsilon)` remain disjoint in Phase 5 and in the two Phase-7 enumerator schemas. |
| 4 | `R1-B4` | Supported: the exact F7 minor terminates only the declared graphic `M(epsilon)` Tait branch; cographic, medial/link, checkerboard, and Reidemeister claims remain excluded. |
| 5 | `R1-M1` | Supported: Phase 3 states the pair-groupoid quotient and injective relation-cell tier coherently, with trivial categorical isotropy and the source-dependent weight coboundary. |
| 6 | `R1-M2` | Supported: constructor V1 remains `EXP_INCONCLUSIVE`, correspondence is not activated, and no constructor result retires the wider knot framework. |
| 7 | `R1-M3` | Supported: attempt rows terminate only THM, scoped THM-NEG, or `EXP_INCONCLUSIVE` with exact cap/frontier ledgers; registration remains a distinct nonexecution status. |
| 8 | `R1-M4` | Supported for its F-13 assignments: analytical, Lasserre, Z4, exact-Q tangent, substitution, U3, and integral-kernel fronts have typed children, exact attempts, registrations, or signed deferrals. |
| 9 | `R1-M5` | Supported: the chart exact-value row remains inconclusive where W5-W6 census coverage is incomplete, while the separate cap-free GF(2) exact value is not transported across chart or field. |
| 10 | `R1-REC` | Retain pending: the objective/non-goals implement the recommendation, but overall approval cannot issue while `P5A7-MATH-007` leaves one terminalized registration incomplete. |
| 11 | `R2-1` | Supported: full rational classification and every listed maximal endpoint remain explicit non-goals. |
| 12 | `R2-2A` | Supported: all missing GF(2) lower/value, realization, scalar, exhaustive-infeasibility, and assembly children have independent exact Phase-6 evidence. |
| 13 | `R2-2B` | Supported: relation bridges close only the fixed U2/GF(2) child; the general parent remains OPEN. |
| 14 | `R2-2C` | Supported for the review's F-13 cluster: the instrumented rows are assigned without promoting maximal parents. |
| 15 | `R2-3` | Supported: 114 unique taxonomy rows include 46 phase-null OPEN maximal parents, each with an exact terminal/ledger/deferral resolution under the global audit. |
| 16 | `R3-M1` | Supported: `A/K ~= S`, trivial Picard-groupoid `pi1`, shifted classifying-space groups, and the 33,564 relation-generator interpretation are kept distinct. |
| 17 | `R3-M2` | Supported: the characteristic-two Jacobian rank 61/nullity 23 are recomputed, and agreement with the rational values is comparison-only. |
| 18 | `R3-M3` | Supported: Phase 6 distinguishes 2,592 descriptors from 1,296 faithful target maps and restricts the fixed-presentation tangent action to the certified order-36 stabilizer. |
| 19 | `R3-M4` | Supported: signed/oriented integer atom lifts and integer-zero evaluation precede the capped saturated-kernel/torsion attempt; no GF(2)-to-Z inference is made. |
| 20 | `R3-M5` | Supported: 120 anchored historical threads and 18 policy exclusions have zero dangling research dispositions, including the exact-word-distance row. |
| 21 | `R3-M6` | Supported: all three source-review artifacts resolve to exact central records, hashes, IDs, normalizations, and dispositions. |
| 22 | `P5A7-MATH-001` | Retain pending: 16 structured records and 26 typed branches replace prose templates, but the integral module branch is not a closed exact formulation under `P5A7-MATH-007`. |
| 23 | `P5A7-MATH-002` | Retain pending: ring/field contexts and file-level dependencies are corrected, but opaque source provenance does not resolve the integral branch's undeclared source action or source chain maps under `P5A7-MATH-007`. |
| 24 | `P5A7-ENG-001` | Supported in this mathematics audit: the Phase-6 successor bridge requires the exact Phase-7 digest/object and delegates full final-aware content validation, including stripped-domain attacks. |
| 25 | `P5A7-ENG-002` | Supported: the full manifest now contains the exact ordered Plan-5 Phase 0 through Phase 7 gate domain and its marker/deliverable checks. |
| 26 | `P5A7-ENG-003` | Supported: central status validation covers unsigned and reconstructed-final prerequisites and rejects malformed phase types, erased evidence/reviews, and duplicate rows. |
| 27 | `P5A7-ENG-004` | Supported: final memos require exact positive outcome, ID/role/reviewer/zero-count/checkpoint/audit-domain bindings and byte distinction; negative or duplicate substitutes are rejected. |
| 28 | `P5A7-MATH-003` | Supported: exact CVZ singleton entropy/moment-polytope equations and symbolic result certificates now define the functional; finite-degree Kronecker/projector data are explicitly only an approximation. |
| 29 | `P5A7-MATH-004` | Supported at the reported rational branch: stable `Z_(2)` bases, odd-denominator action/map entries, stability, coefficientwise reduction, and exact GF(2) comparisons are all present. |
| 30 | `P5A7-MATH-005` | Supported: `W0` through `W6` use integer Boolean/carry semantics, exact Q cardinality, and a proved GF(2) bridge; parity-only, missing-bridge, and `W6 -> W0` substitutions are inadmissible. |
| 31 | `P5A7-MATH-006` | Supported: the target is coherently framed raw defining-representation `gl_n` modulo complete 4T only, with projection/move binding and `D1 -> n^2` forbidding 1T. |
| 32 | `P5A7-ENG-005` | Supported by inspection of the final-aware validator and disposable-stage contract: immutable pre-transition pins are separated from mutable final reviews/findings/status, Phase 6 delegates the same final-aware path, and missing/reordered/forged/stale transitions are modeled.  Engineering acceptance remains the independent engineering review's responsibility. |

The current 32-ID domain is unique and ordered exactly as declared.  The
prospective mathematics close partition is exactly its declared 22 IDs:
the ten `P5-R1` IDs, the six `P5-R3` IDs, and
`P5A7-MATH-001` through `P5A7-MATH-006`.  Because this review opens
`P5A7-MATH-007`, it closes none of those IDs.  A subsequent checkpoint must
extend its review domain monotonically to include the new finding.

## P5-R1 / P5-R2 / P5-R3 ledger audit

- `P5-R1` binds `reviews/p5-review-1.md` at
  `78f47e14a999fbc9f12791cdafa9b45282131484a766c445639cff374fcbd470`,
  contains exactly `R1-B1`, `R1-B2`, `R1-B3`, `R1-B4`, `R1-M1`, `R1-M2`,
  `R1-M3`, `R1-M4`, `R1-M5`, `R1-REC` in that order, and has one exact
  disposition per ID.  Its `R1-REC` normalization is exact.  It remains
  `pending_final_review`; this mathematics review has prospective authority
  for the whole ledger but closes none of it.
- `P5-R2` binds `reviews/p5-review-2.md` at
  `4d0b72de28b48f65f44033dd0524a2f1efaae81fc4d412c6796fd5dbc3de0b28`,
  contains exactly `R2-1`, `R2-2A`, `R2-2B`, `R2-2C`, `R2-3`, and records
  the exact `R2-2A/B/C` to plan `R2-2a/b/c` normalization.  It remains
  `pending_final_review` and belongs prospectively to engineering; it was
  nevertheless audited here in full.
- `P5-R3` binds `reviews/p5-review-3.md` at
  `e5b5d754748472712cd9cbd19efb2c773e5ccd9991d3f4d15baf90a8451c443c`,
  contains exactly `R3-M1` through `R3-M6`, and has all six exact
  dispositions.  It remains `pending_final_review`; this mathematics review
  has prospective authority for the whole ledger but closes none of it.

The three source domains are disjoint and their ordered union is exactly the
first 21 IDs of the required 32-ID audit.  All three states and the collective
source-ledger partition are internally exact.  This review does not alter
either registry.

## Provenance, lifecycle, and nonclaim audit

- All 23 structured formulation sources match their live SHA-256 bytes.  The
  separate ten-entry reviewed-source manifest also has zero live mismatches.
- The formulation artifact contains exactly 22 contexts, 16 records, and 26
  branches.  Its canonical payload hash recomputes to
  `536d69556ade902aceb4e8b4cf05d5aa0f2b7a5be9740da8cd9c14f243de4e16`.
- The canonical taxonomy has 114 unique rows with status partition
  `OPEN=46`, `THM=22`, `ENG_COMPLETE=3`, `EXP_INCONCLUSIVE=21`,
  `THM-NEG=5`, `REGISTERED=16`, and `DEFERRED=1`.  All 46 maximal parents
  are OPEN and phase-null; all attempt rows have legal terminals.
- Historical coverage has 120 threads, 18 policy exclusions, and zero
  dangling dispositions.  The integration report retains five exact coverage
  ledgers and ten terminal-source bindings.
- The review registry ends with the two round-two NOT CLEAR records; finding
  events 87 through 90 monotonically open all prior Phase-7 findings.  No
  round-three record or close is present at the frozen checkpoint.
- `P5A-INTEGRATION` remains exactly `in_progress`, with empty evidence and
  review-ID arrays and a null waiver.  The integration report remains
  `unsigned_in_progress` and does not fabricate final reviews, closes,
  aggregate evidence, or theorem execution.
- Registration does not become execution.  Quantum values, module lifts,
  analytical exclusions, Lasserre bounds, Z4 hulls, conductance values,
  topological obstructions, and Vassiliev invariants remain unexecuted; no
  maximal rational/general endpoint is promoted.

## Frozen checkpoint and commands

The supplied checkpoint matched before review and immediately before this
memo was created:

```text
f2ee8bd6de90f102a73f667dbe9e50c236a82a6e160556fb351f4a83cafd6d21  registry_taxonomy.json
c514b984f26fc78b21f195417d17da9ef8e84b7f4c222260e4003a48373fbe44  evidence/p5-phase-7-integration.json
85aba55f0d4aba5defb1007de4b501c1a27a43a1a7fa597adfff43d20992bc36  evidence/p5-phase-7-formulations.json
332b7f3ee15f17b32503dc82dcf07d7521b462f428e7a1f5eb2476ac984a5015  evidence/p5-phase-7-reviewed-sources.json
4fdd29af3270984887e4f1e1c3ee00f15040b37fb310a26bba5029aea01261f2  p5_phase7_checks.py
56d32c2d0baec9e0f9e4744a605b1ae16548fd79219f9e6ae3a37665dab58d74  p5_phase6_checks.py
552afadaa844144385c0a371068f955b72eac058b05c519a774427300c2f6578  p5_phase7_final_stage.py
39a5bb8c23358e5cc433bb728997f7fc700467ace31ee0a4616b5fb6bbfc295e  implementation_status.json
3586304f3868f9ef0116674d4bb66a031c5aec20e22cf757dbc2717c36add030  reviews/reviews.json
4991dd0b83c08157b6578571c6d6d0a4bd703ad28ff0403569cc8c7188889574  reviews/finding-domains.json
```

The following read-only executable checks passed:

```text
python p5_phase7_checks.py
python -O p5_phase7_checks.py
python validate_claims.py
python -O validate_claims.py
```

Normal and optimized outputs agreed.  Additional focused probes:

- recomputed every structured source hash and every reviewed-source hash;
- enumerated all 22 contexts, 16 records, and 26 branches and compared their
  exact row/context/branch bindings with the taxonomy and integration report;
- reproduced the CVZ singleton convention against Christandl--Vrana--Zuiddam,
  *Universal points in the asymptotic spectrum of tensors*, equations (2)--(3)
  and Theorem 2.3;
- exhaustively checked the carry equation for all row sums `0..64` and target
  bits `0,1`, confirming existence and uniqueness exactly on the GF(2) parity
  locus;
- recomputed the formal `W0..W6` distinction, odd-denominator domain, and
  one-chord `n^2` convention;
- compared the rational and integral module branches field by field and
  asserted that the integral branch lacks both `source_actions_mod2` and an
  exact `source_chain_maps_mod2` binding, while `MODZ-003` nevertheless names
  the first and no `MODZ` invariant compares reduced chain maps;
- verified the exact 32-ID ordered future domain, the 22/10 disjoint close
  partition, and all three source-ledger records.

A disposable completed-stage command was started after the direct checks and
then intentionally stopped, without modifying the live repository, once the
parent requested that broad reruns cease after the new mathematical finding
became actionable.  No claim in this memo depends on that incomplete run.

## Final result

`P5A-INTEGRATION` requires one more remediation and a fresh independent
mathematics/scope review.  The result of this round is **NOT CLEAR**, with one
major finding: `P5A7-MATH-007`.
