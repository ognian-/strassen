# Research registry

Status: **OPEN-endpoint registry** for Plan 4.  This document records research
obligations; it is not a backlog of finite engineering promises.  The required
Phase-7 software can complete while every entry below remains **OPEN**.

An endpoint changes from **OPEN** to **THM** only after the stated proof or an
independently checkable exhaustive certificate is committed, its exact verifier
passes non-vacuously under both `python` and `python -O`, mutation fixtures are
rejected, and independent scope/certificate review is clear.  A negative
resolution must meet the same standard with an exact counterexample.  **LIT**
requires a primary citation and an exact match of field, locus, action, and
hypotheses; it does not become a repository reproof.

## Prohibited completion shortcuts

None of the following is completion evidence for any entry unless a row below
explicitly says otherwise:

- a sample, bounded search, timeout, solver failure, or failure to find a
  counterexample;
- floating-point feasibility, a numerical SDP matrix, numerical rank, or
  numerical proximity without an accepted exact rational certificate;
- a Jacobian-nullity or first-order quotient calculation used as a local,
  coarse-moduli, or global rigidity theorem;
- a finite-field normal form, orbit sieve, or `GF(2)` reduction used as a
  rational equivalence, inequivalence, or lifting certificate;
- a result on the four pinned rank-23 schemes promoted to all rank-23 schemes;
- a support cap assumed as a theorem, or `rho`, a support Gram determinant,
  `W_7`, support type, a conservation profile, or a finite chart census
  promoted to a quotient invariant;
- syndrome-free subset counts called valid-algorithm counts, or finite levels
  called tower asymptotics;
- de Groote uniqueness or the classical rank-seven lower bound used inside a
  claimed independent rederivation of those results;
- an implemented list of rewrites called PROP/coherence/Reidemeister complete,
  or a fixed finite higher-relation kernel called a universal/minimal
  resolution.

## Live `claims_registry.json` endpoints

These rows cover every live claim whose current status is `open`.

| Research ID | Live claim and dependencies | Exact completion evidence | Specifically prohibited |
|---|---|---|---|
| `RR-P0-SIGNED-GRAM-DESCENT` | `P0-SIGNED-GRAM-DESCENT`.  Decide descent of the signed support-Gram construction on a locus preserved by the declared rational action. | Either (a) define an action-stable coefficient/lift locus and prove equality for every declared generator, including correlated sign/gauge choices, or (b) give an exact same-locus, same-orbit counterexample.  Ship typed source/action witnesses and a coefficientwise verifier that rejects a one-entry mutation. | The current `+/-1` fixture, whose locus is not preserved by the recorded rational sandwich; G16 consistency; determinant/signature agreement on selected representatives. |
| `RR-P0-CENSUS-VALID` | First half of `P0-CENSUS-SCOPE`: complete valid-algorithm counts require the target syndrome. | For each declared finite domain, weight range, and group, compute every syndrome-valid word and its complete orbit partition; verify syndrome, orbit closure, stabilizer accounting, Burnside totals, and exhaustive coverage. | The 1,000/448-point arbitrary-subset Pólya tables or the four known weight-seven leaders. |
| `RR-P0-CENSUS-MODULI` | Second half of `P0-CENSUS-SCOPE`: full-stabilizer/infinite-field moduli counts or strata.  Depends on a field-specific full action and a quotient/stratification theorem. | A proved exhaustive algebraic stratification over the declared field/locus, with orbit-membership and stratum certificates and a proof that the acting group is the required full group. | G16 subset orbits, a finite `GF(2)` normal form, support statistics, or a finite pinned corpus. |
| `RR-P0-KNOT-BRIDGE` | `P0-KNOT-BRIDGE`; also `RR-P4-REIDEMEISTER`. | Construct an embedded wiring/rotation-system diagram functor, prove that each typed algebraic move has the claimed diagram move, prove evaluation compatibility, and prove the required Reidemeister correspondence/completeness theorem.  Verify finite fixtures only as regressions to the proof. | Renaming a support graph, a Gram/signature calculation, chord-diagram terminology, or agreement on Strassen/Laderman fixtures. |
| `RR-P0-RATIONAL-NORMAL-FORM` | `P0-RATIONAL-NORMAL-FORM`; includes the canonical sparse-chart/global rational quotient problem. | A terminating rational algorithm plus proofs of soundness, orbit invariance, and completeness (`NF(x)=NF(y)` iff the declared rational equivalence holds), with exact inverse/action witnesses.  If only a chart cover is claimed, prove coverage and transition compatibility. | Kauers--Moosbauer's finite-field algorithm, reduction modulo primes, resource-cutoff output, or a realization fingerprint. |
| `RR-P0-DEFORMATION-TO-MODULI` | `P0-DEFORMATION-SCOPE`; depends on stabilizer and local-ring hypotheses. | For a precisely declared point/field/locus, compute or prove the completed local ring (or an equivalent exact presentation), verify stabilizer/regularity hypotheses, and prove the asserted coarse/stack local dimension. | `dim ker(J)`, quotient-tangent dimension, modular rank, or zero first-order quotient alone. |

## Phase-2 boundary: unlabeled reconstruction is still open

| Research ID | Dependency / target | Exact completion evidence | Specifically prohibited |
|---|---|---|---|
| `RR-P2-UNLABELED-K33-RECONSTRUCTION` | Starting only from the isomorphism class of an unlabeled simultaneous factor-matroid triple, reconstruct the distinguished element, each factor's three induced colored matchings, and the colored `K_{3,3}`.  The output must be well-defined and equivariant under every simultaneous ground-set isomorphism and every legal factor permutation; alternatively, give an exact counterexample or automorphism obstruction proving that such canonical determination is impossible. | A typed construction or obstruction with complete rank-oracle and isomorphism inputs, plus a proof or independently checked certificate covering all relevant isomorphisms and automorphisms and a mutation fixture that the verifier rejects. | A named or labeled Strassen fixture, preselected `M1` or labels, already-theta-shaped data, or selected automorphism samples. |

## Optional Phase-5 theorem program

`implementation_status.json` deliberately marks aggregate deliverable
`P5-THEOREMS` as optional and `open`.  `P5-ENCODERS` is complete finite
engineering; it does not discharge any row here.

| Research ID | Dependency / target | Exact completion evidence | Specifically prohibited |
|---|---|---|---|
| `P5-RANK7-CASE-EXHAUSTION` | Field-aware factor-matroid case encoder. | Enumerate every admissible rank-seven factor-matroid triple in the declared field/locus and provide an independently verified acceptance or infeasibility certificate for every case; certify that the case split is exhaustive. | A supplied-case validator, sampling, or omitted cases after timeout. |
| `P5-GENERALIZED-THETA-ONLY` | `P5-RANK7-CASE-EXHAUSTION`. | Eliminate every non-generalized-theta case in that exhaustive ledger with field-appropriate exact certificates. | The one labeled Strassen fixture or reconstruction from already theta-shaped data. |
| `P5-PROJECTIVE-REALIZATION-RIGIDITY` | Realization equations and residual-equivalence checker. | Prove a complete projective chart cover and classify every realization modulo the declared residual action, with exact transition and orbit witnesses. | Zero quotient tangent at Strassen, one nonvanishing chart, or equal matroids. |
| `P5-SCALAR-UNIQUENESS-ALL-REALIZATIONS` | Surviving global realizations. | Solve Brent-scalar compatibility on every surviving realization/residual orbit and prove every claimed seven-term point lies in `(K*)^7`. | The exact scalar solution on one fixed Strassen realization. |
| `P5-RLE6-EXHAUSTIVE-INFEASIBILITY` | Rank-at-most-six constraint encoder. | Cover slots one through six over the declared field and essential-nonzero locus; attach independently checked exact infeasibility certificates to every exhaustive branch. | Solver `UNSAT` without a checked certificate, numerical infeasibility, or failure to find a scheme. |
| `P5-UNIVERSAL-SUBSTITUTION-ELIMINATION` | Typed substitution checker. | Prove the forced substitution/elimination premise for every presentation in scope, including all field and zero/nonzero cases. | A single checked restriction or citation with unmatched hypotheses. |
| `P5-INTRINSIC-RANK7-LOWER-BOUND` | Either complete rank-at-most-six infeasibility or a complete universal substitution proof. | A new repository proof, or exhaustive independently checked certificate, excluding every essential `r <= 6` presentation in the declared field/locus. | The classical lower bound relabeled as new, Delsarte's tautological `r>=1`, or a numerical Lasserre value. |
| `P5-SUPPORT-CAP2-EXACT-VALUE` | `P5-INTRINSIC-RANK7-LOWER-BOUND` in the same field and coordinate-support locus, plus the exact Strassen upper witness. | Matching exact lower and upper certificates for the identical field, target, cap-two locus, and nonzero-term semantics. | Reporting `R_2=7` from the upper witness or transporting a bound across fields/caps. |
| `P5-GLOBAL-STRASSEN-CLASSIFICATION` | All four obligations: exhaustive discrete cases, theta-only survival, global realization rigidity, and scalar compatibility, together with `r<=6` exclusion. | A proof/certificate graph in which every dependency above is closed and independently reviewed, yielding classification modulo the exact declared action. | de Groote uniqueness used circularly, a tangent computation, the four G16 leaders, or any strict subset of the four obligations. |

## Phase-4 boundary: typed operations are not completeness theorems

The finite Phase-4 scope is complete: `P4-RELATIONS`, `P4-HIGHER`, and
`P4-PROP` pass `python phase4_checks.py` and `python -O phase4_checks.py` in
`evidence/phase-4.json`; independent closure IDs are `P4-MATH-FINAL`,
`P4-ENG-FINAL`, and `P4-CERT-FINAL`.  That evidence establishes typed
implemented operations, the complete kernel of one fixed 34,500-atom
presentation, and sound implemented rewrites only.

| Research ID | Exact completion evidence | Specifically prohibited |
|---|---|---|
| `RR-P4-PROP-KERNEL-COMPLETENESS` | Give a mathematical presentation of the intended PROP over the declared fields and prove the implemented generators/relations generate its full evaluation kernel; an exhaustive certificate is acceptable only for an explicitly finite domain. | Soundness of the currently implemented rewrites or the fixed U2 atom kernel. |
| `RR-P4-COHERENCE` | Prove confluence/coherence (or an equivalent complete diagram theorem) for the declared syntax, including all critical pairs and typing conditions. | Passing selected rewrite fixtures. |
| `RR-P4-BOUNDED-LOCAL-GENERATION` | State a uniform bound and prove every relevant kernel transition over each declared general field factors into allowed local moves within it. | The GF(2), support-cap-two finite presentation or a bounded beam run. |
| `RR-P4-MINIMAL-HIGHER-RESOLUTION` | Construct the next and subsequent differentials needed for the claimed resolution, prove exactness, and prove minimality/universality over the stated coefficient category. | Calling the complete kernel basis of the fixed finite atom boundary a minimal second syzygy module. |
| `RR-P4-USEFUL-DEGENERATIONS` | Supply typed source/target orbit-degeneration or border-decomposition certificates and prove the stated new rank/border-rank consequence; for a general decision procedure, prove termination, soundness, and completeness. | A Laurent family with wrong target/poles, a known fixture renamed new, or support-neighbor evidence. |
| `RR-P4-REIDEMEISTER` | Depends on `RR-P0-KNOT-BRIDGE`; prove the actual embedded diagram and verified move correspondence before any Reidemeister completeness theorem. | Support-Gram visualization or knot/linking filenames. |

## Phase-6 boundary: pinned corpus evidence is not a landscape theorem

The finite Phase-6 gate is complete for its declared corpus scope:
`evidence/phase-6.json` records normal and optimized acceptance, and
`reviews/phase-6-final.md` records clear reviews `P6-MATH-FINAL`,
`P6-CERT-FINAL`, and `P6-ENG-FINAL`.  At least Laderman has a fully certified
exact-`Q` tangent report; other pinned entries may remain explicitly modular.
The cache/manifest proof binds those reports to the pinned sources.  It does
not discharge the following endpoints.

`block-26` is a corrected **legacy control only** and is excluded from the
independent pinned rank-23 corpus gate.  Its Strassen-corner-plus-naive-fringe
construction cannot serve as rank-23, Laderman, corpus-independence, local-
landscape, or topology evidence.  Any such claim still requires an exact
source/hash/lift binding to an independently published corpus scheme and the
corresponding typed Phase-6 verifier.

| Research ID | Exact completion evidence | Specifically prohibited |
|---|---|---|
| `RR-P6-RANK23-LANDSCAPE` | Prove an exhaustive parameterization/enumeration of all rank-23 decompositions over the declared field and locus, with verified lift/equivalence status and coverage. | Generalizing from Laderman, CBH, Oh--Kim--Moon, and Smirnov. |
| `RR-P6-RATIONAL-PAIRWISE-RELATIONS` | For each claimed pair, provide an exact rational action witness for equivalence or a proved complete rational invariant/separation certificate for inequivalence; a complete pairwise result must cover every pair in its declared set. | `GF(2)` normal-form mismatch/match, projective fingerprints, modular tangent ranks, or hash inequality. |
| `RR-P6-COMPLETE-DEGENERATION-NEIGHBORHOOD` | Define the full source/target category and neighborhood relation, enumerate every neighbor in the stated bound, and verify each Phase-4 certificate plus exhaustive coverage. | Chart-local support changes, a sampled neighbor search, or an untyped one-parameter family. |
| `RR-P6-REMAINING-EXACT-Q-TANGENTS` | For any corpus-wide rational tangent claim, give both a lower-bound minor/modular witness and an exact upper dependency witness under recorded resource caps for every pinned rational lift. | Treating a field-scoped modular report as a rational rank certificate. |

## Additional Phase-7 and foundational endpoints

| Research ID | Exact completion evidence | Specifically prohibited |
|---|---|---|
| `RR-P7-ANALYTICAL-WEIGHT6-EXCLUSION` | An exact analytic proof or exhaustive certificate excluding every syndrome-valid U2 word of weight at most six in the declared support chart; any intrinsic rank conclusion additionally needs `P5-INTRINSIC-RANK7-LOWER-BOUND`. | Conservation profiles, the dead Delsarte relaxation, ISD failure, or bounded search. |
| `RR-P7-COMPLETE-DUAL-SHELLS` | Enumerate or derive every distinct row-code character with exact positive/negative output-weight multiplicities, verify normalization and coverage of all `2^64` characters, and derive the true dual distance from the completed distribution. | The 43,744 support-at-most-three scan or its observed `d_perp` upper bound. |
| `RR-P7-EXACT-LASSERRE-BOUND` | Bind an exact rational SOS/ideal certificate to the precise origin-rooted Boolean problem and verify PSD/factor identities, localizing equations, objective constant, and all rational coefficients. | Floating-point SDP output, solver status, or the level-one orbit-count/formulation alone. |
| `RR-P7-NEW-SUBSTITUTION-LOWER-BOUND` | Close `P5-UNIVERSAL-SUBSTITUTION-ELIMINATION` and the field/locus hypotheses needed for the claimed new lower bound. | One typed substitution fixture or unmatched literature hypotheses. |
| `RR-P7-SYNDROME-TOWER-CENSUS` | For every declared level/weight, enforce the tensor target syndrome before orbit counting and verify complete orbit/Burnside accounting.  A complete census needs all declared levels and weights. | The syndrome-free `G^k semidirect S_k` subset tables. |
| `RR-P7-TOWER-ASYMPTOTICS` | Derive an infinite-level generating function or Dirichlet series for the syndrome-valid population and prove every hypothesis of the named asymptotic theorem. | Numerical fits or the exact tables for `k<=3`, `w<=14`. |
| `RR-P7-SIGNED-INTEGRAL-KERNELS` | Define the signed integral complex, compute saturated integer kernels with torsion data, and verify exactness/basis certificates over `Z`. | Reduction modulo two or rational nullspaces alone. |
| `RR-P7-Z4-HULL` | Construct the proposed `Z4`-linear signed-code hull, prove the claimed duality/enumerator constraints, and verify them exactly on a nontrivial closed domain. | Observing entries in `{0,+/-1}` or analogy with Gleason identities. |
| `RR-FOUNDATION-BOUNDED-SUPPORT` | Prove the stated support bound uniformly for the declared tensor family, field, and equivalence action. | Treating a coordinate-support cap as anything but a locus declaration. |
| `RR-FOUNDATION-GENERAL-LIFTING` | Give necessary and sufficient field-aware lift conditions and exact returned certificates for the claimed family, including nonzero-term preservation. | A `GF(2)` sieve, one naive U3 lift, or solver absence. |
| `RR-FOUNDATION-INVARIANT-COMPLETENESS` | Prove that the declared intrinsic tuple separates all equivalence classes on its exact field/locus, including realization/scalar data. | Equal factor matroids/quiver ranks/oriented data on selected fixtures. |
| `RR-FOUNDATION-TK` | State Conjecture TK with exact hypotheses and supply a complete proof or independently checkable exhaustive certificate. | `W_7`, Gram, conservation, or finite-census correlations. |
| `RR-FOUNDATION-FULL-STABILIZER` | Over each claimed field/format, prove that the declared generated action equals the required full tensor stabilizer, including central kernels and generator overlaps. | Verifying the named generators, the 16-element chart subgroup, or citing a theorem whose field/model hypotheses differ. |
| `RR-FOUNDATION-RELATION-BRIDGES` | For any claimed bridge between gauge/isotropy equivalence, reversible syzygy connectedness, directed reduction, restriction, and degeneration, state both typed relations and prove the implication/equivalence on the complete declared domain. | Reusing one witness type where another is required, or observing that selected fixtures are connected. |
| `RR-P3-GENERAL-FINITE-NORMAL-FORM` | Extend the exact finite normal form beyond `n=2, GF(2)` with field-appropriate term gauge, prove complete generated-orbit coverage, and verify termination under explicit resource bounds. | Calling a cutoff result canonical or transporting the `GF(2)` proof to general `GF(q)`. |
| `RR-FOUNDATION-QUOTIENT-STACK` | Construct the claimed coarse quotient or quotient stack over the precise base and locus and prove its universal/geometric properties, including stabilizer behavior. | A set-valued normal form, first-order tangent quotient, or finite orbit table alone. |
| `RR-FOUNDATION-VALUATED-MATROIDS` | Define the valuation/base-field hypotheses and prove whatever completeness or separation claim is made for valuated matroid data together with realization/scalar strata. | Ordinary factor-matroid equality or one tropicalized fixture. |

## Plan-4 section 15 seed coverage

Every explicit seed is represented above:

| Section-15 seed | Registry IDs |
|---|---|
| canonical sparse-chart theorem / global rational quotient normal form | `RR-P0-RATIONAL-NORMAL-FORM` |
| global Strassen matroid/realization/scalar classification | the nine `P5-*` theorem nodes, culminating in `P5-GLOBAL-STRASSEN-CLASSIFICATION` |
| intrinsic impossibility certificate for six or fewer terms | `P5-RLE6-EXHAUSTIVE-INFEASIBILITY`, `P5-INTRINSIC-RANK7-LOWER-BOUND` |
| bounded-support theorem and general rational/algebraic lifting | `RR-FOUNDATION-BOUNDED-SUPPORT`, `RR-FOUNDATION-GENERAL-LIFTING` |
| PROP/Reidemeister completeness and embedded link construction | `RR-P4-PROP-KERNEL-COMPLETENESS`, `RR-P4-COHERENCE`, `RR-P0-KNOT-BRIDGE`, `RR-P4-REIDEMEISTER` |
| minimal higher-syzygy resolution beyond the fixed presentation | `RR-P4-MINIMAL-HIGHER-RESOLUTION` |
| useful new degenerations / general orbit-closure decision | `RR-P4-USEFUL-DEGENERATIONS`, `RR-P6-COMPLETE-DEGENERATION-NEIGHBORHOOD` |
| complete valid-algorithm/moduli and syndrome-aware tower censuses | `RR-P0-CENSUS-VALID`, `RR-P0-CENSUS-MODULI`, `RR-P7-SYNDROME-TOWER-CENSUS`, `RR-P7-TOWER-ASYMPTOTICS` |
| full dual shells, numerical Lasserre bounds, new lower-bound certificates | `RR-P7-COMPLETE-DUAL-SHELLS`, `RR-P7-EXACT-LASSERRE-BOUND`, `RR-P7-ANALYTICAL-WEIGHT6-EXCLUSION`, `RR-P7-NEW-SUBSTITUTION-LOWER-BOUND` |
| completeness of stratified invariants and Conjecture TK | `RR-FOUNDATION-INVARIANT-COMPLETENESS`, `RR-FOUNDATION-TK` |

The exact finite interfaces in `legacy_interfaces.py` may advance these rows by
producing bounded dual-shell, exact conservation, rational-certificate,
support-filtration, syndrome-valid finite-coset, and syndrome-aware finite-tower
records.  Their explicit coverage and `nonclaims` fields are boundaries, not
evidence that an **OPEN** endpoint has closed.

For avoidance of search/wording ambiguity, the Plan-4 boundary phrases retained verbatim are: **PROP kernel completeness**, **coherence**, **bounded local generation** over general fields, **useful new matrix-multiplication degenerations**, a **Reidemeister theorem**, **rational pairwise inequivalence**, a **complete degeneration neighborhood**, **full dual shells**, **signed integral kernels**, a `Z4` hull, and tower asymptotics.  Each maps to the research ID named above and remains **OPEN**.
