# Plan 4 — Intrinsic Foundations and the Effective Quotient

This plan is the implementation response to `audit-1.md`.  It was formed from
three independent reviews: an architecture review, an adversarial
finding-by-finding coverage review, and a code/verification feasibility review.
It supersedes the execution priorities of `plan-1.md`–`plan-3.md`; those files
remain historical records of the finite sparse-chart program.

The central rule is simple:

> A finite implementation task may be completed.  An open mathematical theorem
> may only be marked complete by an exhaustive proof or an independently
> checkable certificate.  Building machinery for an open theorem does not prove
> it.

## 1. Status and claim contract

Every deliverable and result uses one of these statuses.

| tag | meaning | completion evidence |
|---|---|---|
| **ENG** | deterministic engineering claim | exact tests covering the stated domain |
| **EXP** | bounded experiment | reproducible result with explicit coverage and non-claims |
| **THM** | mathematical theorem | proof or independently checkable exhaustive certificate |
| **LIT** | external theorem | primary citation, exact hypotheses, no claim of reproof |
| **OPEN** | unresolved research endpoint | registered dependency and falsifiable completion criterion |

Every machine result carries the context

```text
{base_ring, characteristic, rank_kind, matrix_format, coefficient_locus,
 support_locus, term_locus, equivalence_group, relation_kind}
```

`[Comp]` is reserved for exact checks that run non-vacuously under both
`python` and `python -O`.  Sampled evaluations, timeouts, failed searches, and
numerical proximity never establish a `[Comp]` theorem.

## 2. Audit errata discovered by plan review

Phase 0 must correct these before any new result relies on `audit-1.md`.

1. `audit1_factor_matroids.py` checks a sandwich transform on only four chosen
   input pairs, not coefficientwise on all 64 tensor coordinates.  The claimed
   identity needs a full Brent-residual check.
2. `gadget_isotropy.py` verifies a 16-element cube-induced monomial subgroup;
   it does not prove that subgroup is the complete monomial stabilizer.
3. The normal form of [Kauers–Moosbauer
   2022](https://arxiv.org/abs/2206.00550) explicitly assumes a finite field.
   It is not a rational normal form or construction of the moduli stack.
4. “Factor matroids (and only they) survive equivalence” is false: the same
   script verifies quiver ranks, and other intrinsic invariants exist.  The
   demonstrated statement is only that factor matroids survive while the named
   support shadows do not.
5. The `n=2` “strict local minimum” is false under the stated 34,500-toggle
   neighborhood.  Exactly 24 persisted weight-4 syzygies contain two naive
   gadgets and are weight-neutral.  The valid conclusion is “no immediately
   decreasing short toggle.”  A width-128/depth-12 beam is empirical and cannot
   prove global unreachability; the short moves span the kernel.
6. The `n=3` statement “any three fringe deletions” was tested for only three
   of the 969 triples.  A one-coordinate fixed point also does not prove that a
   multi-step path is unreachable.
7. The `>13,000` schemes in [Heule–Kauers–Seidl
   2019](https://arxiv.org/abs/1905.10192) were deduplicated over `GF(2)`.
   Finite-field inequivalence is not automatically rational inequivalence, and
   lift status must be recorded per scheme.
8. `ker(J)/(h.x)` is first-order quotient data.  It is not automatically the
   dimension of a coarse local moduli space at a singular point; stabilizers,
   the tangent complex, and regularity hypotheses matter.
9. Border degeneration does not live solely inside the fixed-target quotient
   `M_r(M)`.  It needs an ambient tensor category in which source and target
   tensors, restrictions, one-parameter families, and orbit closures are typed.
10. The audit's proposed priority put the `n=2` classification theorem before
    the field/equivalence foundations it depends on.  The phases below correct
    that dependency inversion.
11. The colored `K_3,3` reconstruction was checked for one labeled Strassen
    fixture.  Its reconstruction from the unlabeled simultaneous matroid triple
    has not yet been proved.

These are errata to the audit record, not reasons to discard its central
diagnosis.

## 3. Review protocol

Each phase receives two independent reviews by reviewers who did not implement
that phase:

- a mathematics/scope review of fields, loci, actions, descent, and claims;
- a code/test review of exactness, failure paths, import safety, performance,
  reproducibility, and `python -O` behavior.

Phases containing a theorem or higher-syzygy certificate also receive an
adversarial certificate review.  Findings are tracked by ID with severity,
disposition, changed artifact, and verification command.

A phase is clear only when:

1. no blocker or major finding remains;
2. every actionable minor is fixed or explicitly waived with a reason;
3. every earlier finding is explicitly closed on re-review;
4. all affected phase and regression checks pass normally and under
   `python -O` after the final fix;
5. every theorem claim has a proof/certificate or remains visibly `OPEN`.

Severity is fixed as follows.  A **blocker** makes a core result invalid,
unsafe, or impossible to verify; a **major** makes a required claim or gate
unsound or incomplete; a **minor** is localized and does not change the claimed
result.  Blockers and majors cannot be waived.  A minor waiver requires both
independent reviewers' written approval and a rationale in the status ledger.

## 4. Phase 0 — Claim quarantine and verification hygiene **[ENG]**

### Deliverables

- `audit-1-errata.md`: the corrections in section 2, with exact evidence.
- `claims_registry.schema.json`, `claims_registry.json`, and
  `validate_claims.py`: a versioned schema plus field/locus/equivalence/descent
  metadata for every live claim carried forward from `theory.md` and the three
  historical plans.
- `implementation_status.json`: one row per deliverable ID, with required or
  optional scope, acceptance commands, evidence paths, review IDs, current
  state, and any approved minor waiver.
- `verification.py`: optimization-safe `require(...)` and exact test helpers.
- `verify_all.py`: deterministic fast/full manifests with per-script timeouts
  and normal/optimized modes.
- Supersession and chart-scope corrections in `theory.md`, `plan-1.md`,
  `plan-2.md`, and `plan-3.md`.
- Corrections to the affected executable reports (`audit1_factor_matroids.py`,
  `syzygy_basis.py`, `laderman_link.py`, `geometry_score.py`,
  `knot_invariants.py`, `linking_signed.py`, `orbit_census.py`,
  `tower_meinardus.py`, and downstream wording).

### Gates

- Sandwich preservation is checked on all 64 coefficients, and a corrupted
  transform is rejected.
- The short-syzygy overlap distribution is scanned exhaustively; it certifies
  24 neutral weight-4 moves and no decreasing short move.
- The `n=3` report says exactly which deletion triples were tested, or all 969
  are checked before “any” is restored.
- Support types, `L`, `W_7`, signed `L`, conservation profiles, `rho`, Pólya
  counts, and tower counts are labeled sparse-chart statistics.
- The 16-element action is called the verified cube-induced subgroup unless a
  separate completeness proof is supplied.
- No support Gram matrix is called an algorithmic knot/link invariant.
- Every live `[Comp]` path uses optimization-safe checks and a mutation/negative
  fixture that demonstrably fails.  A legacy result not retrofitted is
  downgraded to a historical report even if the script happens to exit zero
  under `python -O`.

## 5. Phase 1 — Field-aware decomposition and action core **[ENG]**

### Deliverables

- `exact_linalg.py`: standard-library exact arithmetic over `Z`, `Q`, and
  prime `GF(p)`; matrix products and determinants; rational rank/nullspace for
  integer inputs; integral kernels as a separate operation; and integer
  inverses only for unimodular matrices.
- `tensor_scheme.py`: arbitrary typed `TensorSpace`/`Tensor` objects plus
  `MatrixFormat`, `BaseRing`, `RankOneTerm`, `Decomposition`, and
  analysis-context types.  Matrix-multiplication tensors are distinguished
  targets in the general ambient tensor category.
- `brent.py`: the integral Brent equation schema, exact residual evaluation,
  target tensors, base change, nonzero-term locus checks, and hooks for separate
  lower-bound/minimality certificates.
- `equivalence.py`: term gauge, summand permutation, sandwiching, and the legal
  square-format cyclic/transpose symmetries, with composable witnesses; and
  `effective_group.md`, specifying the declared generated action, central
  kernels, and overlaps with term gauge.
- `scheme_io.py`: versioned JSON and published-expression import with field,
  locus, source, hash, and lift metadata.  The publication grammar is bounded:
  one `(integer linear form)*(integer linear form)*(integer linear form)` per
  line, variables `aij/bjk/cik`, parentheses, signs, and integer coefficients.

The implementation distinguishes an `r`-slot Brent scheme from a nonzero
`r`-term presentation.  Nonzero factors are necessary but do not prove global
irredundancy or tensor rank exactly `r`; those require a lower-bound certificate.

### Gates

- Naive and Strassen satisfy all 64 equations over `Z`, `Q`, and `GF(2)`;
  a one-coefficient mutation reports the failing coordinate.
- The `3x3` schema has exactly 729 coefficient equations.
- Base change commutes with tensor expansion.
- Gauge and sandwich matrices use units of the declared ring (`Z` has only
  `+/-1` scalar units); transformations that introduce fractions explicitly
  base-change to `Q`.  Reduction of a rational coefficient modulo `p` rejects
  a denominator divisible by `p`.
- Identity, inverse, and composition laws hold for every action generator.
- The chosen pullback/sandwich convention is stated once and proved equivalent
  to the operand action.  Valid decompositions remain coefficientwise valid;
  residuals of invalid presentations transform equivariantly rather than being
  falsely required to stay coordinatewise identical.
- Gauge scalars are nonzero; factor symmetries are rejected for incompatible
  rectangular formats.
- The support `1 -> 2` and `det(L) 18900 -> 0` examples are recorded as
  same-orbit non-descent witnesses.

### Research boundary

Explicit rational action witnesses for the declared standard generators are
implemented.  Equality of that generated group with the full tensor stabilizer
is **LIT/THM** only under separately registered field hypotheses; otherwise
reports say “declared generated action.”  Deciding arbitrary rational
equivalence, constructing a rational canonical form, a coarse quotient, or the
quotient stack remains **OPEN**.

## 6. Phase 2 — The intrinsic Layer-3 library **[ENG + foundational THM]**

### Deliverables

- `intrinsic.py`: factor rank functions, bases, circuits, simultaneous colored
  triple serialization, and small-ground-set automorphisms.
- Oriented circuit data over ordered fields, explicitly modulo correlated term
  reorientations, ambient-orientation reversal, and legal factor permutations;
  independently normalized oriented matroids are not presented as joint
  invariants.
- Quiver matrix ranks, path-composition ranks, cyclic-product characteristic
  data, and stabilizer equations.
- `chart_statistics.py`: a separate API for support types, Gram matrices,
  `W_7`, signed variants, and `rho`, returning `chart_only=true`.
- `intrinsic_report.py`: the mandatory intrinsic-first report used by every
  algorithm-analysis entry point.

### Gates

- Reproduce the generalized-theta rank functions on all 128 subsets per
  factor and the canonical colored `K_3,3` instance.
- Descent under each declared generator is a separately tagged foundational
  **THM** with a written linear-algebra proof; deterministic orbit tests are
  regressions, not the proof.
- Check the four `GF(2)` tight-cover leaders over `GF(2)`.  A rational claim is
  made only for leaders carrying a verified nonzero signed lift.
- Reconstruct any distinguished element/matchings only if the construction is
  invariant under unlabeled simultaneous triple isomorphism; otherwise retain
  the result as a labeled-fixture fact.
- An abstract projective-configuration fixture shows that equal matroids need
  not imply equal realization.  It is not called a Brent-scheme counterexample
  unless it also passes the Brent equations.  Brent-compatible joint scalar
  data remains a separate layer.

### Research boundary

Completeness of the intrinsic tuple, realization-stratum classification,
valuated-matroid completeness, and Conjecture TK remain **OPEN**.

## 7. Phase 3 — Finite quotient and infinitesimal quotient **[ENG/EXP]**

### Deliverables

- `finite_normal_form.py`: an exact normal form for `n=2, GF(2)`, where term
  gauge is trivial, row permutation is canonical sorting, and `GL(2,2)^3` plus
  the legal factor symmetries can be enumerated exactly.  General `GF(q)`
  term-gauge canonicalization and the published scalable algorithm are a later
  **EXP/OPEN** extension; a resource-cutoff result is never labeled canonical.
- `deformation.py`: exact Brent Jacobian, term-gauge/sandwich orbit tangents,
  stabilizer Lie algebra, and tangent-complex report.
- `realization.py`: scoped projective/Plücker fingerprints with declared charts;
  fingerprints are filters, not complete normal forms.

### Gates

- Normal form is idempotent and constant on every orbit of the declared
  generated `n=2, GF(2)` action; tiny fixtures agree with brute-force orbit
  enumeration.
- The exact intersection of that declared-action Strassen orbit with the
  cap-2 chart is reported.  “Four leaders = one algorithm orbit” survives only
  if this declared action establishes it, with no claim of full-stabilizer
  completeness beyond the registered hypotheses.
- Every infinitesimal action generator lies in `ker(J)`.
- Over `Q`, two independent derivative constructions (direct symbolic
  derivative and directional coefficient check) establish the Strassen fixture:
  64 equations, 84 variables, `rank(J)=61`, `nullity(J)=23`, orbit-tangent
  rank 23, and first-order quotient dimension zero.  No characteristic-`p`
  report inherits these ranks without recomputation.
- Reports say “first-order quotient dimension”; local/coarse dimension is not
  inferred without smoothness and stabilizer hypotheses.
- A finite-field normal form is never used as a rational equivalence witness.

### Research boundary

Rational normal forms, canonical sparse charts, global realization strata, and
global orbit decisions remain **OPEN**.

## 8. Phase 4 — Typed transitions and the missing operations **[ENG + foundational THM]**

### Deliverables

- `relations.py`: incompatible witness types for presentation gauge,
  isotropy equivalence, reversible syzygy transition, directed reduction,
  restriction, orbit degeneration, and border decomposition.
- `operations.py`: Kronecker product, direct sum, typed factor restrictions,
  and exact one-parameter Laurent certificates.
- `laurent.py`: exact Laurent-polynomial arithmetic over supported fields,
  valuation, leading coefficient, multiplication, matrix determinant, generic
  invertibility, and specialization/limit checks.
- `secondary_syzygies.py`: the fixed finite presentation whose 34,500 move
  atoms map by a boundary into the 1,000-coordinate `GF(2)` gadget module, its
  complete kernel basis, and a compact deterministic certificate.  Pivot atoms
  plus every nonpivot reconstruction certify spanning; the unique nonpivot
  coordinate in each kernel vector certifies independence.
- `gadget_prop.py` and `gadget_prop.md`: typed syntax, evaluation functor,
  implemented generating rewrites, soundness, and cost effects.
- `operad_dp.py` adapted to record field, locus, source, target, and operation
  provenance.

The finite vector-space kernel among the selected move atoms is called the
higher relation module of that declared presentation.  It is not silently
promoted to a minimal free resolution or a universal “second syzygy module.”

Two degeneration certificates are distinct:

1. an orbit degeneration generated from a declared fixed source tensor by
   invertible Laurent action maps and limiting to a declared target;
2. a border decomposition: a rank-at-most-`r` Laurent family whose scaled
   coefficientwise leading term is the declared target.

### Gates

- A transition witness is rejected wherever an equivalence witness is required.
- Restrictions transform both the presented decomposition and its target and
  are checked coefficientwise across formats.
- Degeneration checks reject wrong targets, uncancelled poles, incorrect leading
  orders, singular generic action maps, and perturbed certificates.
- Existing Kronecker/direct-sum identities remain exact.
- Every move atom has generally nonzero gadget boundary but zero tensor
  evaluation (`epsilon o boundary = 0`).  Every vector in the complete higher
  relation basis has zero atom-to-gadget boundary; basis independence,
  spanning, rank, and nullity reconcile under an independent verifier.
- Every implemented PROP rewrite is well typed.  Evaluation soundness is a
  separately tagged foundational **THM** with a direct algebraic proof and
  regression fixtures.

### Research boundary

PROP kernel completeness, coherence, bounded local generation over general
fields, useful new matrix-multiplication degenerations, and a Reidemeister
theorem remain **OPEN**.  Knot terminology stays quarantined until an embedded
wiring/rotation-system diagram and verified move correspondence exist.

## 9. Phase 5 — The intrinsic `n=2` theorem program **[ENG/EXP/THM]**

### Deliverables

- `u2_classification.py`: encoders and independent certificate verifiers for:
  factor-matroid case enumeration, realization equations, residual equivalence,
  and Brent-scalar compatibility.
- `u2_lower_bound.py`: an intrinsic `r <= 6` constraint encoder plus verifier.
- `substitution_method.md` and a small exact checker translating the classical
  restriction/substitution proof into the typed operation vocabulary.
- `strassen_classification.md`: theorem dependency graph with each lemma tagged
  `LIT`, `ENG`, `EXP`, `THM`, or `OPEN`.
- `support_filtration.py`: field/locus-relative values and bounds.  It must not
  report `R_2=7` from a found leader without a complete lower-bound certificate.

The target theorem is split into four independent obligations:

1. exhaust all rank-7 factor-matroid triples compatible with the declared field
   and flattening constraints;
2. show only the generalized-theta colored triple remains;
3. prove projective realization rigidity modulo the residual action;
4. prove Brent-scalar compatibility and exclude every `r <= 6` case.

### Theorem gate

A theorem item clears only when its case split is proved exhaustive and every
infeasible case ships a field-appropriate, independently checked certificate.
Sampling, timeout, numerical infeasibility, failure to find a counterexample,
or use of de Groote uniqueness inside a claimed independent rederivation does
not clear the item.

### Finite engineering completion

The phase may complete its **ENG/EXP** scope with encoders, validators, the
exact Strassen first-order rigidity computation, and an honest dependency
report even when the global classification and new lower-bound proof remain
**OPEN**.  The known rank-7 lower bound and de Groote uniqueness remain **LIT**
unless independently rederived.

## 10. Phase 6 — Independent `n=3` corpus gate **[ENG/EXP]**

### Deliverables

- `data/n3/manifest.json` with source URL, retrieval date, license/status,
  field, checksum, format convention, and lift status.
- At least four named, independently published exact-integer rank-23 schemes:
  Laderman, Courtois–Bard–Hulme, Oh–Kim–Moon, and Smirnov, pinned from the JKU
  primary scheme catalogue with their original-paper citations.  Provenance
  records redistribution/license status; if raw redistribution is disallowed,
  a checksum-pinned fetch plus a license-compliant local cache/normalized
  fixture is used.  Final verification is offline: it consumes the pinned
  cache or reports a missing optional external fixture; it never silently
  downloads mutable data.  Block-26 is excluded from the gate.
- `n3_experiment.py`: exact import, verification, finite-field normalization
  where applicable, intrinsic-first reports, deformation reports, and a scoped
  cross-corpus summary.

### Gates

- Every accepted scheme satisfies all 729 Brent equations over its declared
  ring/field before any invariant is computed.
- `GF(2)` data is never treated as a rational algorithm without a verified lift.
- Duplicate/inequivalence claims name the field; finite-field normal form is a
  sieve, not a rational certificate.
- Each report starts with factor matroids and quiver data, then ordered-field
  reorientation data where defined, tangent/stabilizer data, realization
  fingerprints, and finally explicitly normalized chart shadows.
- Any rational chart used for those shadows is explicitly noncanonical.
- Complete circuit enumeration is attempted only with a declared bound; rank
  queries remain available without an infeasible `2^23` scan.
- “Shares the Strassen type” is preregistered precisely as a restriction,
  minor, direct summand, or seven-term subconfiguration predicate.
- Any degeneration neighbor requires a Phase-4 fixed source/target certificate.
- Block-26 and the sampled local-minimum experiment appear only as corrected
  legacy controls.

### Research boundary

Results describe the pinned corpus, not all rank-23 schemes.  Landscape-wide
classification, rational pairwise inequivalence, and a complete degeneration
neighborhood remain **OPEN**.

For the 729-by-621 deformation systems, exact sparse/fraction-free or certified
modular rank methods are benchmarked first.  A rational rank claim needs both a
lower-bound minor/modular witness and an exact upper-bound dependency witness.
Every run has a recorded resource cap; timeout is `EXP inconclusive`, never an
accepted **ENG** result.  At least Laderman must receive a fully certified `Q`
tangent report; other corpus entries may carry explicitly field-scoped modular
reports until rational certificates finish.

## 11. Phase 7 — Legacy instruments and census reconciliation **[ENG/EXP]**

### Deliverables

- A required chart context for every support-based script.
- A nonzero-term `U3` lift exporter and exact returned-certificate verifier;
  solver absence is explicit.
- Bounded dual-shell, conservation, Lasserre-certificate, support-filtration,
  valid-coset, and syndrome-aware tower interfaces with coverage metadata.
- Knot/linking scripts renamed as support-Gram visualization unless Phase 4's
  topology bridge is genuinely discharged.
- `research-registry.md`: all unresolved endpoints and their exact completion
  evidence.

### Gates

- Delsarte stays a verified negative result.
- Partial dual scans report witnesses/coverage, never an exact dual distance.
- Numerical SDP output, if later supplied, proves nothing until an exact
  rational certificate verifier accepts it.
- Census output distinguishes finite chart subsets, syndrome-valid algorithms,
  finite-field orbits, and infinite-field moduli strata.
- Tower counts are not called valid-algorithm counts without the syndrome.
- `rho`, Gram determinants, `W_7`, and conservation profiles never reappear as
  quotient invariants.

### Research boundary

Analytical weight-6 exclusion, complete dual shells, a new substitution lower
bound, complete valid-algorithm/moduli censuses, tower asymptotics, invariant
completeness, signed integral kernels, a `Z4` hull, and TK remain **OPEN**.

## 12. Phase 8 — Integration and final closeout **[ENG]**

### Gates

1. All Python files compile; reusable new modules import without output.
2. The fast suite and applicable full suite pass under `python` and `python -O`.
3. Tests are deterministic, exact, timeout-bounded, and do not mutate tracked
   fixtures.
4. External fixture hashes and provenance verify.
5. `claims_registry.json`, documentation, executable reports, and the research
   registry agree.
6. A fresh mathematical traceability review and engineering review report no
   unresolved blocker or major finding.
7. Every prior review ID is explicitly closed.

Final completion means that every required finite **ENG** ID in
`implementation_status.json` passes, every **EXP** ID has honest coverage, and
every unresolved **THM** is visibly registered as `OPEN`.  Phase 5 explicitly
closes its required encoder/verifier **ENG** IDs while theorem IDs may remain
`OPEN`.  It does not mean that software has solved the open classification
problems.

## 13. Finding traceability

| audit finding | phases | completion disposition |
|---|---|---|
| **A — missing quotient/descent** | 0, 1, 2, 3 | declared standard action and explicit finite quotient; full-stabilizer and rational/canonical-sparse problems registered with exact hypotheses |
| **B — sameness/bridge conflation** | 0, 4 | typed relations and sound implemented syntax; completeness/link theorem open |
| **C — field foundations/lift** | 0, 1, 2, 6, 7 | integral Brent core, base change, per-fixture lift status; general algebraic lift open |
| **D — restriction/degeneration** | 4 | typed cross-target restrictions and two exact degeneration certificate kinds |
| **E — intrinsic skeleton** | 2, 3, 6 | reusable matroid/oriented/quiver reports and descent tests; completeness open |
| **F — circular `n=3` test** | 0, 6 | independent pinned corpus; block-26 excluded and legacy overclaim corrected |
| **G — theorem/certificate gap** | 5, 7 | theorem dependency graph and certificate interfaces; no new theorem without proof |
| **H — census/completeness limits** | 0, 3, 6, 7 | chart/algorithm/moduli counts separated; complete censuses and TK open |

## 14. Future-plan obligation traceability

| obligation | enforcement |
|---|---|
| **1. Quotient discipline** | mandatory analysis context and claim registry in Phases 0–1 |
| **2. Same-ness hygiene** | incompatible relation/witness types in Phases 1 and 4 |
| **3. Bridge first** | Phase 4 quarantine: no knot theorem without diagram and verified moves |
| **4. Field honesty** | base ring, rank kind, locus, cap scope, and lift status on every report |
| **5. Intrinsic first** | `intrinsic_report.py` precedes every chart-statistic report |
| **6. `n=3` gate** | Phase 6 provenance manifest and block-26 exclusion |
| **7. Verification standard** | exact `require` checks under normal and optimized Python |
| **8. Degeneration placement** | Phase 4 ambient source/target arrows and operation provenance |

## 15. Explicit research registry seed

The following are not hidden implementation promises:

- canonical sparse-chart theorem or global rational quotient normal form;
- global Strassen matroid/realization/scalar classification proof;
- intrinsic impossibility certificate for six or fewer terms;
- bounded-support theorem and general rational/algebraic lifting;
- PROP/Reidemeister completeness and an actual embedded link construction;
- a minimal higher-syzygy resolution beyond the fixed finite presentation;
- useful new degenerations or general orbit-closure decision;
- complete valid-algorithm/moduli and syndrome-aware tower censuses;
- full dual shells, numerical Lasserre bounds, and new lower-bound certificates;
- completeness of stratified invariants and Conjecture TK.

They may be advanced by the implemented instruments.  They remain `OPEN` until
their stated theorem gates are met.
