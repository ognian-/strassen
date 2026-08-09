# Research registry

Status: **OPEN-endpoint registry** carried from Plan 4 into Plan 5.  This
document records maximal research obligations and their strongest assigned
restricted instances; a child result never promotes to its parent.  Plan 5's
machine-readable assignment and exact section-13 rendering are in
`registry_taxonomy.json` and `plan-5.md`.

This full normative file is SHA256-pinned by `validate_claims.py`.  Any
deliberate future prose or row change requires independent review and an
explicit update of that pin; unreviewed insertions and rewordings fail closed.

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
| `RR-P0-SIGNED-GRAM-DESCENT` | `P0-SIGNED-GRAM-DESCENT`.  Decide descent of the signed support-Gram construction on a locus preserved by the declared rational action. | Either (a) **THM** on a named action-stable locus, proving equality for every declared generator including correlated sign/gauge choices, or (b) precisely scoped **THM-NEG** from an exact same-locus, same-orbit counterexample.  Ship typed source/action witnesses and a coefficientwise verifier that rejects a one-entry mutation. | The current `+/-1` fixture, whose locus is not preserved by the recorded rational sandwich; G16 consistency; determinant/signature agreement on selected representatives. |
| `RR-P0-CENSUS-VALID` | First half of `P0-CENSUS-SCOPE`: complete valid-algorithm counts require the target syndrome. | For each declared finite domain, weight range, and group, compute every syndrome-valid word and its complete orbit partition; verify syndrome, orbit closure, stabilizer accounting, Burnside totals, and exhaustive coverage. | The 1,000/448-point arbitrary-subset Pólya tables or the four known weight-seven leaders. |
| `RR-P0-CENSUS-MODULI` | Second half of `P0-CENSUS-SCOPE`: full-stabilizer/infinite-field moduli counts or strata.  The maximal algebraic-moduli scope remains deferred, but child `RR-P0-CENSUS-MODULI/U2-GF2-FULL-STABILIZER-ORBITS` is assigned to Phase 6 on the complete finite GF(2), essential, rank-at-most-seven Brent solution set under the exhaustively enumerated ambient point stabilizer, slot permutations, and GF(2) gauge. | A proved exhaustive algebraic stratification over the declared field/locus, with orbit-membership and stratum certificates and a proof that the acting group is the required full group; the finite child requires complete orbit/stabilizer accounting for ranks one through seven. | G16 subset orbits, a finite `GF(2)` child promoted to infinite-field moduli, support statistics, or a finite pinned corpus. |
| `RR-P0-KNOT-BRIDGE` | `P0-KNOT-BRIDGE`; restructured dependency chain `RR-P5-DIAGRAM-CONSTRUCTION` → `RR-P5-MOVE-CORRESPONDENCE` → `RR-P4-REIDEMEISTER`, with separate `/V1` children in Phase 5. | Constructor V1 ends independently: THM for a well-formed typed diagram, THM-NEG only for an exact construction/well-formedness obstruction, or ledgered EXP inconclusive.  Correspondence V1 is only a conditional target until constructor THM activates its attempt; the activated attempt has the same three rule-4 terminals and its counterexample never negates the constructor.  A failed constructor instead requires a signed prerequisite deferral and gives correspondence no attempt terminal.  Neither result retires alternative constructors or the framework. | Renaming a support graph, a correspondence counterexample used as a constructor obstruction, a Gram/signature calculation, fixture agreement, or promoting one V1 obstruction to framework retirement. |
| `RR-P0-RATIONAL-NORMAL-FORM` | `P0-RATIONAL-NORMAL-FORM`; includes the canonical sparse-chart/global rational quotient problem. | A terminating rational algorithm plus proofs of soundness, orbit invariance, and completeness (`NF(x)=NF(y)` iff the declared rational equivalence holds), with exact inverse/action witnesses.  If only a chart cover is claimed, prove coverage and transition compatibility. | Kauers--Moosbauer's finite-field algorithm, reduction modulo primes, resource-cutoff output, or a realization fingerprint. |
| `RR-P0-DEFORMATION-TO-MODULI` | `P0-DEFORMATION-SCOPE`; depends on stabilizer and local-ring hypotheses. | For a precisely declared point/field/locus, compute or prove the completed local ring (or an equivalent exact presentation), verify stabilizer/regularity hypotheses, and prove the asserted coarse/stack local dimension. | `dim ker(J)`, quotient-tangent dimension, modular rank, or zero first-order quotient alone. |

## Phase-2 boundary: unlabeled reconstruction is still open

| Research ID | Dependency / target | Exact completion evidence | Specifically prohibited |
|---|---|---|---|
| `RR-P2-UNLABELED-K33-RECONSTRUCTION` | Starting only from the isomorphism class of an unlabeled simultaneous factor-matroid triple, reconstruct the distinguished element, each factor's three induced colored matchings, and the colored `K_{3,3}`.  The output must be well-defined and equivariant under every simultaneous ground-set isomorphism and every legal factor permutation; alternatively, give an exact counterexample or automorphism obstruction proving that such canonical determination is impossible (a precisely scoped **THM-NEG**). | A typed construction or obstruction with complete rank-oracle and isomorphism inputs, plus a proof or independently checked certificate covering all relevant isomorphisms and automorphisms and a mutation fixture that the verifier rejects. | A named or labeled Strassen fixture, preselected `M1` or labels, already-theta-shaped data, or selected automorphism samples. |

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

## Plan-5 restricted rows and registered attempts

Every mathematical attempt below has exactly three legal terminal states:
**THM**, exactly scoped **THM-NEG**, or **EXP inconclusive** with a complete
branch-and-cap ledger.  Timeouts, samples, solver failure, fixtures, and
bounded zero-hit runs are never promoted beyond their declared scope.  A
constructor terminal and a correspondence terminal are independent: only a
well-formedness/construction obstruction can make the V1 constructor
THM-NEG; a move-correspondence counterexample makes only the V1 correspondence
THM-NEG and leaves the constructed diagram object intact.  Deferrals in
`registry_taxonomy.json` are typed by purpose.  The 16 maximal-scope
deferrals are intentionally unsigned during Phase-0 implementation; both
independent Phase-0 reviewer IDs must be inserted before `P5A-REGISTRY` may
become complete.  A future conditional-target prerequisite deferral is instead
bound to the actual activation phase and deliverable named by that target's
`activation_contract`.

A prerequisite deferral's `terminal_record` is evidence-bearing, not a loose
path citation.  The strict terminal record repeats the prerequisite row,
terminal, actual phase/deliverable, and identical reviewer IDs, then binds by
path and SHA256 either a typed constructor-obstruction certificate (THM-NEG)
or the complete declared-cap constructor coverage ledger
(EXP_INCONCLUSIVE).  Fixture-only terminal records and certificates are never
production evidence.

| Research ID | Registered scope and dependency | Exact boundary |
|---|---|---|
| `RR-P5-EXACT-WORD-DISTANCE-DSTAR` | Fixed U2-GF(2), support-cap-two, 34,500-atom presentation from naive to the pinned `d*`; child `/UPPER-11` cites `u_dstar_witness.pkl`, while `/EXACT-MINIMUM` is a capped Phase-3 attempt. | The certificate proves only distance ≤ 11.  Exact minimum remains OPEN; bounded restart failures are non-evidence. |
| `RR-P5-TANGENT-STABILIZER-DECOMPOSITION` | Phase-6 child of `RR-P0-DEFORMATION-TO-MODULI`, using only Phase-1's freshly recomputed GF(2) Jacobian kernel after the ambient point-stabilizer enumeration. | Modular orbit/fixed-point data only; rational rank 61/nullity 23 is not inherited and no moduli theorem follows. |
| `RR-P5-DIAGRAM-CONSTRUCTION` | Parent for `RR-P5-DIAGRAM-CONSTRUCTION/V1`: typed strands, four-valent virtual/over-under crossings, rotation system, sign data, and PD export. | Constructor THM-NEG requires an exact well-formedness/construction obstruction.  A correspondence failure cannot close this row, and a V1 obstruction cannot retire other constructors.  Constructor THM-NEG or EXP inconclusive instantiates no correspondence attempt; the conditional target remains OPEN and requires the typed signed prerequisite deferral. |
| `RR-P5-MOVE-CORRESPONDENCE` | Maximal parent for conditional registered target `RR-P5-MOVE-CORRESPONDENCE/V1`.  Constructor V1 THM is the sole activation event; before it, no correspondence attempt exists. | Once activated, the attempt has exactly THM, scoped THM-NEG, or cap-ledgered EXP inconclusive.  Constructor THM-NEG or EXP inconclusive instantiates no correspondence attempt and supplies no correspondence terminal; the conditional target remains OPEN and requires the typed signed prerequisite deferral citing that exact constructor terminal record and both independent clear Phase-5 reviews.  A generator counterexample leaves the valid constructor THM and proves no Reidemeister/class claim. |
| `RR-P5-TRANSITION-PRESENTATION` | Phase-3 fixed-presentation pair-groupoid and injective relation-cell Picard-groupoid assembly. | U2-GF(2), support-cap-two, fixed atom set only; the 33,564 R3 cells are generators, not a surviving homotopy group, and no broader claim follows. |
| `RR-P5-FINITE-PRESENTATION-COHERENCE` | Capped coherence attempt against the Phase-3 finite presentation. | A cap overrun is EXP inconclusive with the full unresolved critical-pair ledger. |
| `RR-P5-GREENE-SLICES` | Slice-scoped checks for `(S^perp,M(ε))` and `(S,M*(ε))`, each from its own exact enumeration.  The exact combined cap is: row-code complete G16 orbits cover at most 4,096 characters; syzygy represented-matroid support-rank extraction covers weights at most 4. | The affine goal coset is excluded from Greene inputs.  The complete 43,744 support-at-most-3 *input*-character scan in `coset_macwilliams.py` is named partial provenance only and contributes no Greene coefficient. |
| `RR-P5-TAIT` | Planar-graphic/cographic discharge attempt requiring the full excluded-minor, genus-zero rotation-system, medial, checkerboard, sign, and `M`/`M*` convention chain. | A found exact obstruction is THM-NEG only for the declared convention; a capped no-minor search is inconclusive. |
| `RR-P5-FULL-WEIGHT-ENUMERATOR` | Maximal parent tying complete row/syzygy enumerators to `RR-P7-COMPLETE-DUAL-SHELLS`; child `/TYPED-FORMULATION` registers the exact two-code grammar and completion criterion in Phase 5 while execution remains deferred. | No finite slice, formulation, or dual-input scan is a full enumerator. |
| `RR-P5-QUANTUM-FUNCTIONALS` | Registration-grade Kronecker-coefficient quantum-functional formulation from Plan 2. | No execution or lower-bound claim in Plan 5. |
| `RR-P5-DVC-KL-STRATA` | Registration-grade 2×2×2 orbit-closure/small-strata polynomial formulation. | No execution or general orbit-closure theorem in Plan 5. |
| `RR-P5-MODULE-LIFTS` | Maximal rational/integral lift parent for the Phase-1 modular orbit and fixed-point modules; child `/FORMULATION` registers exact obstruction and compatibility formats in Phase 7 while existence remains deferred. | Modular data or a registered formulation does not imply a lift. |
| `RR-P6-STRUCTURED-U3-ISD-LIFT` | The exact U3 cap-two dictionary has 91,125 lexicographically indexed columns (factor support sizes 1 or 2), tensor syndrome rank 729, and kernel dimension 90,396.  The eight ordered support-profile classes `(1|2)^3` are separate branches; each gets at most `2^28` Dumer trials and 4 GiB resident memory, followed mandatorily by the signed rational lift gate for every hit. | A hit without a verified lift, or a zero-hit/cap-overrun branch, proves nothing outside its complete eight-branch coverage ledger. |
| `RR-P5-SPARSE-BASIS-BEAM-PERFORMANCE` | Registration of Plan-1's empirical question whether the exact sparse GF(2) move basis accelerates the declared beam procedure. | Performance data are empirical and never exact word-distance or local-generation evidence. |
| `RR-P5-SIGNED-GRAM-DETERMINANT-GROWTH` | Registration of Plan-2's proposed normalized signed support-Gram determinant/SNF growth law under tensor powers and other declared compositions. | This chart-level rank proxy is neither syndrome-tower asymptotics nor signed-Gram descent under an equivalence action. |
| `RR-P5-FRAMED-VIRTUAL-SIGNATURE-ESCAPE` | Registration of the framed/virtual-diagram or `n>=3` program seeking a non-tautological signed support-Gram signature after the positive-definite `n=2` result. | This is a diagram/signature-construction question, not descent of the existing signed Gram statistic and not a knot invariant before the diagram/move bridge. |
| `RR-P5-TOPOLOGICAL-RANK7-PROOF` | Registration of the proposed topological or chain-level new proof of the rank-seven lower bound. | Diagram fixtures and literature lower bounds do not supply a new proof. |
| `RR-P5-VASSILIEV-WEIGHT-SYSTEMS` | Registration of the chord-diagram/`gl_n` weight-system program for layered complexes. | Finite evaluated diagrams do not prove diagram invariance or completeness. |
| `RR-P5-SIGNED-COSET-MACWILLIAMS` | Signed MacWilliams/Krawtchouk analysis of the affine goal coset `x_0 + ker ε`. | This row is outside Greene: it is neither `(S^perp,M(ε))` nor `(S,M*(ε))`, and none of its counts may enter `RR-P5-GREENE-SLICES`. |
| `RR-P5-SHITOV-GEOMETRIC-MECHANISM` | Registration of a gadget-geometric mechanism for Shitov-type direct-sum subadditivity. | Typed restriction/degeneration witnesses alone are not such a mechanism. |
| `RR-P5-STRUCTURED-BASIN-CONDUCTANCE` | Registration of the full TV/conductance question for the low-weight basin of the short-syzygy walk. | Stationary rarity, Kac recurrence, sampled characters, and one starting state do not bound first hitting or conductance. |

### Committed finite coverage universes

- Signed-Gram Phase-6 child
  `RR-P0-SIGNED-GRAM-DESCENT/Q-RECORDED-SANDWICH-ORBIT` uses the orbit of the
  pinned rational Strassen presentation under the exact recorded sandwich
  generator and inverse from `audit1_factor_matroids.py`; its closed branches
  are generator, inverse, and every correlated term-sign gauge class accepted
  by the orientation-double-cover signing rule.
- Substitution is split into
  `P5-UNIVERSAL-SUBSTITUTION-ELIMINATION/U2-Q-THETA-SIGN-CUBE` (the fixed
  generalized-theta support, all `{-1,0,1}^7` scalar assignments, seven pivot
  slots, with every zero/nonzero case) and
  `P5-UNIVERSAL-SUBSTITUTION-ELIMINATION/U2-GF2-RLE6-ESSENTIAL` (all ordered
  essential GF(2) presentations in ranks one through six, every slot and
  nonzero covector restriction).
- `RR-P3-GENERAL-FINITE-NORMAL-FORM/GF2K-N2` has exactly two field branches,
  `k=2` and `k=3`; each stops at 250,000 canonicalization-frontier states or
  3,600 CPU seconds and must ledger every unvisited orbit frontier on cap
  overrun.  No cutoff output is canonical.
- The structured-U3 universe and cap are fixed in its row above.  These exact
  universes are duplicated machine-readably in `registry_taxonomy.json`; the
  Phase-0 validator rejects any textual/machine mismatch.

The remaining per-slice and per-locus child IDs, their phases, scopes, and
deferral rationales are normative in `registry_taxonomy.json`; its 45 parent
rows are checked byte-for-byte against Plan 5 section 13.  In particular the
F-13 cluster has no silent row: signed Gram, fixed-presentation local
generation, GF(2^k)/n=2 finite-normal-form attempts, substitution subdomains,
exact-Q corpus tangents, certified weight-six exclusion, the signed integral
lift chain, and the Z4 formulation/deferral are all assigned.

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
| `RR-P6-RANK23-LANDSCAPE` | Prove an exhaustive parameterization/enumeration of all rank-23 decompositions over the declared field and locus, with verified lift/equivalence status and coverage.  Maximal scope remains deferred; Phase-6 child `RR-P6-RANK23-LANDSCAPE/N3-PINNED-FOUR` is exactly the named Laderman, Courtois–Bard–Hulme, Oh–Kim–Moon, and Smirnov corpus, with `block-26` excluded. | Generalizing from that four-scheme child to the rank-23 landscape. |
| `RR-P6-RATIONAL-PAIRWISE-RELATIONS` | For each claimed pair, provide an exact rational action witness for equivalence or a proved complete rational invariant/separation certificate for inequivalence; a complete pairwise result must cover every pair in its declared set. | `GF(2)` normal-form mismatch/match, projective fingerprints, modular tangent ranks, or hash inequality. |
| `RR-P6-COMPLETE-DEGENERATION-NEIGHBORHOOD` | Define the full source/target category and neighborhood relation, enumerate every neighbor in the stated bound, and verify each Phase-4 certificate plus exhaustive coverage. | Chart-local support changes, a sampled neighbor search, or an untyped one-parameter family. |
| `RR-P6-REMAINING-EXACT-Q-TANGENTS` | For any corpus-wide rational tangent claim, give both a lower-bound minor/modular witness and an exact upper dependency witness under recorded resource caps for every pinned rational lift. | Treating a field-scoped modular report as a rational rank certificate. |

## Additional Phase-7 and foundational endpoints

| Research ID | Exact completion evidence | Specifically prohibited |
|---|---|---|
| `RR-P7-ANALYTICAL-WEIGHT6-EXCLUSION` | An exact analytic proof excluding every syndrome-valid U2 word of weight at most six in the declared support chart; Phase-7 child `RR-P7-ANALYTICAL-WEIGHT6-EXCLUSION/U2-GF2-EXACT-ATTEMPT` covers the complete U2 GF(2), support-cap-two, weights-zero-through-six branch universe.  Any intrinsic rank conclusion additionally needs `P5-INTRINSIC-RANK7-LOWER-BOUND`. | Conservation profiles, the dead Delsarte relaxation, ISD failure, bounded search, or the Phase-4 exhaustive computation promoted to an analytic proof. |
| `RR-P7-COMPLETE-DUAL-SHELLS` | Enumerator typing is mandatory: the affine goal coset `x_0 + ker ε`, row code `S^perp = im ε*` paired with `M(ε)`, and syzygy code `S = ker ε` paired with `M*(ε)` are incompatible objects.  Enumerate or derive every distinct row-code character with exact positive/negative output-weight multiplicities, verify normalization and coverage of all `2^64` characters, and derive the true dual distance from the completed distribution. | Reusing affine-coset counts as code shells; treating the 43,744 support-at-most-three dual-input scan as a complete output-weight shell; or its observed `d_perp` upper bound. |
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

## Plan-5 Phase-3 fixed-presentation outcomes

Phase 3 records four live computational claims, each confined to the pinned
GF(2), support-cap-two, `n=2` presentation.  The corresponding normative
taxonomy rows remain `OPEN`; these finite children do not promote a parent or
alter the pinned normative-row inventory.

| Outcome | Live claim and exact finite disposition | Boundary retained |
|---|---|---|
| THM | `P5A-TRANSITION-PRESENTATION-U2-GF2`: `RR-P5-TRANSITION-PRESENTATION` and `/U2-GF2` terminate THM for the fixed R1--R3 pair groupoid; the related Picard-groupoid row records the injective complex `i:K->A`, `H1=A/K` of dimension 936, `H2=0`, and 33,564 independent R3 generating cells. | `K` is not reported as a surviving homotopy group; `RR-P4-PROP-KERNEL-COMPLETENESS`, `RR-P4-MINIMAL-HIGHER-RESOLUTION`, other fields, and general presentations remain OPEN. |
| THM | `P5A-RELATION-BRIDGES-U2-GF2`: all seven concrete witness classes receive exact typed dispositions in the six fixed branches, closing `RR-FOUNDATION-RELATION-BRIDGES/U2-GF2`. | The general relation-bridges parent remains OPEN. |
| THM | `P5A-BOUNDED-LOCAL-GENERATION-U2-GF2`: the 3,000 weight-three boundaries span the fixed 936-dimensional kernel, closing `RR-P4-BOUNDED-LOCAL-GENERATION/U2-GF2`. | The general-field bounded-local-generation parent remains OPEN. |
| THM | `P5A-WORD-DISTANCE-UPPER-11`: the safely decoded pinned word gives `RR-P5-EXACT-WORD-DISTANCE-DSTAR/UPPER-11`. | The parent and `/EXACT-MINIMUM` remain OPEN; no matching lower bound is asserted. |

The signed integral attempt constructs and verifies lifts for all 34,500 atoms
in one 4,096-row integer complex and checks integer-zero evaluation for every
column.  Its 34,500 columns exceed the declared 8,192-column exact-algebra
admission cap, so saturated-kernel and cokernel/Smith-torsion branches are
`EXP_INCONCLUSIVE`.  Accordingly
`RR-P7-SIGNED-INTEGRAL-KERNELS/FIXED-PRESENTATION` and its parent remain OPEN;
the exact all-atom lift result is not promoted to an integer-kernel theorem.

## Plan-5 Phase-4 syndrome-valid coset outcomes

Phase 4 records three exact live children in the affine target-syndrome family.
They are not ordinary subset, row-code, syzygy-code, or matroid enumerators.
Every normative taxonomy row remains `OPEN`; the terminal states below are
finite execution outcomes only.

| Outcome | Exact finite disposition | Boundary retained |
|---|---|---|
| THM | `P5A-SYNDROME-CENSUS-U2-GF2-WLE4`: `RR-P0-CENSUS-VALID/U2-GF2-WLE4` has coefficients `(0,0,0,0,0)` and complete zero G16 Burnside accounting at W0--W4. | The parent, W5--W6, W7, other fields/caps, intrinsic rank, and code/matroid enumerators remain OPEN or out of scope. |
| EXP_INCONCLUSIVE | `RR-P0-CENSUS-VALID/U2-GF2-W5-6`: the required `binom(1000,3)=166,167,000` triple frontier exceeds the committed 5,000,000 cap before enumeration. | The whole triple frontier is unexplored; neither coefficient is reported as zero.  `RR-P7-WEIGHT6-CERTIFIED-EXCLUSION/U2-GF2-CHART`, `P5-SUPPORT-CAP2-EXACT-VALUE/U2-GF2-CHART`, and the analytical parent remain OPEN. |
| THM | `P5A-SYNDROME-TOWER-K1-WLE4`: `RR-P7-SYNDROME-TOWER-CENSUS/K1-SOLVED-WEIGHTS` exactly mirrors the base W0--W4 zero census and all 16 terms. | K1 higher weights and the syndrome-tower parent remain OPEN. |
| THM | `P5A-SYNDROME-TOWER-K2-WLE3`: target flattening rank 16 versus rank-one product columns excludes W0--W3; every one of 512 wreath terms is cycle- and goal-verified with zero fixed count. | K2 W4+, every K3+ slice, the syndrome-tower parent, and tower asymptotics remain OPEN. |

W7 remains OPEN.  The four known leaders are typed only as upper witnesses
and are not included in coefficient or orbit accounting.  The complete
machine ledger is `census_coverage.json`, and
`evidence/p5-phase-4-syndrome-census.json` freezes the recomputed certificate.

## Plan-5 Phase-5 diagram and matroid outcomes

Phase 5 keeps presentation diagrams, the two linear codes, and the affine
goal coset in distinct types.  The diagram is presentation-relative; the
matroid is `M(epsilon)` on the fixed 1,000 labeled GF(2) columns; the affine
goal coset contributes no value to any Greene calculation.

| Outcome | Exact finite disposition | Boundary retained |
|---|---|---|
| EXP_INCONCLUSIVE | `RR-P5-DIAGRAM-CONSTRUCTION/V1`: on the exact-Q `<2,2,2>` locus, one vertex/strand is created per Brent slot and a virtual crossing is created only for an exact expanded tensor coordinate carrying a deterministic nonreused pair of opposite rational coefficients.  Naive Q has 0 such faces and Strassen Q has 12.  A preregistered preflight exposes witness 129 against the cap of 128 admitted presentations; the source-verified prefix and every scalar/slot/presentation frontier are recorded for all five branches in `diagram_coverage.json`. | Constructor totality and obstruction are both unresolved; collective unequal cancellations are outside V1 pairwise semantics.  Because constructor V1 is not THM, `RR-P5-MOVE-CORRESPONDENCE/V1` is not instantiated or executed and receives no attempt terminal.  Its deferral remains null before Phase-5 completion and may be signed only with the exact terminal record/certificate and two clear Phase-5 reviews.  Reidemeister, knot-class, alternative-constructor, and framework-retirement rows remain OPEN. |
| THM | `P5A-EPSILON-MATROID-RANK-U2-GF2`: the fixed represented matroid is simple on 1,000 labeled columns and has exact rank 64 by both the bit-packed oracle and `exact_linalg`. | This is only the fixed U2/GF(2), support-cap-two representation. |
| THM | `P5A-SYZYGY-CODE-SHELLS-U2-GF2-WLE4`: for `S=ker(epsilon)`, independent column-XOR circuits, the dual-rank support formula for `(S,M*(epsilon))`, and the pinned primary fixture give `(W0,...,W4)=(1,0,0,3000,31500)`. | W5+, the row-code shells, both full enumerators, and every affine-coset coefficient remain unresolved or separate. |
| EXP_INCONCLUSIVE | `RR-P5-GREENE-SLICES`: the row-code branch independently completes only W0=1; the syzygy branch completes W0--W4.  Both use the exact combined cap contract recorded in the taxonomy and `matroid_coverage.json`. | No unsupported Greene coefficient or full Tutte specialization is reported.  The support-at-most-3 dual-input scan is not an output shell. |
| REGISTERED | `RR-P5-FULL-WEIGHT-ENUMERATOR/TYPED-FORMULATION`: separate exact grammars and completion criteria are registered for `S^perp` and `S`. | No finite slice is a full enumerator; the affine coset is routed only to signed MacWilliams/Krawtchouk. |
| EXP_INCONCLUSIVE | `RR-P7-COMPLETE-DUAL-SHELLS/ORBIT-COMPRESSION`: the real preregistered G16 attempt admits at most 4,096 characters and only complete G16 orbits.  It expands 268 complete orbits containing 4,089 characters; the first orbit crossing 4,096 is not partially admitted.  Burnside gives the exact total orbit count, so the complement ledger records every remaining character and orbit. | The unexpanded complement remains unresolved; observed orbit weights are not complete output shells. |
| THM-NEG | `RR-P5-TAIT` under the declared **graphic `M(epsilon)`** convention: contracting 61 elements of an exact 64-column basis and deleting the 932-element complement leaves representatives `[0,11,44,101,404,441,444]`; all 128 quotient subset ranks equal the standard F7 ranks. | The exact F7 forbidden minor falsifies graphic, hence planar-graphic, realization under this convention.  The other minor searches and genus-zero/medial/checkerboard stages are logically unnecessary after this obstruction.  It proves no cographic alternative, link polynomial, knot class, Reidemeister statement, or framework retirement. |

`evidence/p5-phase-5-diagram-matroid.json` freezes the canonical recomputation.
`diagram_coverage.json` is the production constructor certificate;
`matroid_coverage.json` freezes the Greene, complete-orbit, and Tait branch
ledgers.  No matroid polynomial is presented as a link polynomial.

## Plan-5 Phase-6 classification-assembly outcomes

Phase 6 is complete at its reviewed finite scope.  The terminal map below is
restricted to the exact children and attempts in `classification_coverage.json`;
every maximal research parent in this registry remains **OPEN**.  The signed
aggregate is `evidence/p5-phase-6.json`; the final independent scope,
certificate, and engineering reviews are recorded in `reviews/reviews.json`.

| Outcome | Exact finite disposition | Boundary retained |
|---|---|---|
| THM | `P5A-GF2-RANK7-CLASSIFICATION`: the complete A-flattening quotient certificate excludes essential ranks at most six, leaves exactly 36 rank-seven presentations, and the faithful typed action has one orbit on them. | The classification is over GF(2) only; rational and general-field parents remain OPEN. |
| THM-NEG / THM | `RR-FOUNDATION-FULL-STABILIZER/GF2-AMBIENT-POINT` terminates negatively because the declared 2,592 descriptors induce only 1,296 distinct faithful tensor maps; corrected child `P5A-GF2-FAITHFUL-ACTION` certifies those 1,296 maps, target fixing, orbit 36, and stabilizer 36. | No group-scheme, algebraic-closure, or rational full-stabilizer theorem follows. |
| THM-NEG / THM | A concrete ambient mover proves that the full target action does not act on one fixed Jacobian kernel, terminating the two broader tangent rows negatively; `P5A-GF2-PRESENTATION-KERNEL-ACTION` certifies the order-36 presentation stabilizer on the recomputed 23-dimensional kernel, including its fixed-space histogram and 235,112 Burnside orbits. | Jacobian data remain first-order and prove no coarse/local moduli theorem. |
| THM | `P5A-K33-RECONSTRUCTION` covers all 36 classified cases, all simultaneous ground-set isomorphisms, and all six legal factor orders. | The bipartition is unordered and no canonical Hamiltonian rim or broader-field reconstruction is claimed. |
| THM / THM-NEG | `P5A-Q-THETA-SIGN-CUBE` checks all 2,187 assignments and 15,309 literal pivot evaluations on the fixed rational theta support, with one globally compatible all-one assignment.  `P5A-SIGNED-GRAM-RECORDED-ORBIT` gives a same-locus sandwich counterexample to signed-Gram descent on the recorded orbit. | Global rational realization/scalar rigidity remains OPEN; the negative descent result is confined to the declared orbit child. |
| EXP_INCONCLUSIVE | The four N3 source identities are pinned, but coefficient payloads are not redistributed because permission was not found.  Per source the untouched preregistered frontier is exactly 2,048 simultaneous factor-subset records (6,147 factor-rank queries), 621 projective scalars, 27 typed coordinate restrictions, 1,656 factor-minor records, 6,619,239 restricted seven-slot direct-summand/theta candidates, one GF(2) sieve, and one exact-Q tangent certificate. | Zero source-bound predicates are executed; external observations and GF(2) sieve collisions are not rational evidence.  Landscape, pairwise, lifting, tangent, and degeneration parents remain OPEN. |
| EXP_INCONCLUSIVE | The U3 dictionary has 91,125 columns, rank 729, and kernel dimension 90,396; weights one and two are excluded globally, while each of eight profiles receives exactly one deterministic p=0 and capped p=1 trial. | Unvisited p=1 collisions, p>=2, further information sets, weights 3--23, and every mandatory signed lift remain explicit frontiers. |

The canonical report is
`evidence/p5-phase-6-classification-assemblies.json`; the historical signed
aggregate and final review transition are validated without rewriting the
scientific report bytes.

## Plan-5 Phase-7 registration and integration checkpoint

This checkpoint closes formulation records only.  It does not execute a
solver, construct a lift or hull, prove an orbit-closure theorem, or promote
any maximal rational endpoint.  The exact machine record is
`evidence/p5-phase-7-integration.json`; `registry_taxonomy.json` records each
formulation row as `REGISTERED`, every finite child at its already evidenced
terminal, and every maximal theorem parent as `OPEN` with a terminal child,
complete ledger, or signed deferral.

The authoritative formulation artifact is
`evidence/p5-phase-7-formulations.json`, file SHA-256
`26bc5e4e1e3fbdc7183c64454bbfb6a29b10af718445f049f8cb387f90e8fa43`
and canonical payload SHA-256
`702126b468aca6db4bb0eded591e0864ab993a8b4d144552d8010f599b2d4ebd`.
It uses `P5-EXACT-PREDICATE-AST-V1`; every input schema has an exact required
field list, strict JSON and mathematical types, `additional_properties=false`,
content-addressed sources, structured invariants, branch completion tests, and
an explicit nonclaim boundary.  The exact row-to-branch rendering is:

- `RR-FOUNDATION-TK/AUT-EPSILON-FINITE-ATTEMPT` — `FINITE-DICTIONARY-AUTOMORPHISMS`; the fixed 64-by-1000 GF(2) epsilon matrix and equation `Q*E=E*P`.
- `RR-P5-DVC-KL-STRATA` — `FORMULATION`; the six nonzero complex DVC strata, seven cover edges, every comparable interval, and exact IC/KL certificate records.
- `RR-P5-FRAMED-VIRTUAL-SIGNATURE-ESCAPE` — disjoint `FRAMED-VIRTUAL-N2` and `HIGHER-N` characteristic-zero schemas.
- `RR-P5-FULL-WEIGHT-ENUMERATOR/TYPED-FORMULATION` — separate complete `ROW-CODE-FORMULATION` and `SYZYGY-CODE-FORMULATION` domains; the affine coset is excluded.
- `RR-P5-MODULE-LIFTS/FORMULATION` — separate `RATIONAL-LIFT-FORMULATION` over Q with five named `G16`-stable `Z_(2)` lattices and `INTEGRAL-LIFT-FORMULATION` over Z.  Both declare the exact Phase-1 tensor, gadget, syzygy, atom, and relator bases; all 80 ordered `G16` action matrices; and the exact evaluation, atom-boundary, and relator-inclusion maps.  Reduced actions and maps are compared entrywise through declared isomorphisms.  The separate 23-dimensional Brent-Jacobian tangent kernel and later order-36 presentation-stabilizer `H` action are outside this row; no tangent lift is registered here.
- `RR-P5-QUANTUM-FUNCTIONALS` — `FORMULATION` over C fixes the CVZ order-3 singleton-weight convention, base-2 entropy, normalized `GL(2,C)^3` orbit, exhaustive orbit-closure moment polytope, `E^theta=E_theta=max sum theta_i H_2` and `F^theta=F_theta=2^E`, an exact symbolic value/upper-bound certificate, and a separately labeled finite-degree Kronecker/projector approximation; it makes no generic algebraicity claim.
- `RR-P5-SHITOV-GEOMETRIC-MECHANISM` — `FORMULATION` over Q with two tensors, block embeddings, exact component-rank certificates, a direct-sum decomposition, and geometric incidence certificate.
- `RR-P5-SIGNED-COSET-MACWILLIAMS` — `FORMULATION` for all `2^936` affine-coset words and all `2^64` signed dual characters under the exact Krawtchouk identity.
- `RR-P5-SIGNED-GRAM-DETERMINANT-GROWTH` — `FORMULATION` for every supplied tensor-power level, exact Gram matrices, determinants, Smith factors, and normalization.
- `RR-P5-SPARSE-BASIS-BEAM-PERFORMANCE` — one concrete GF(2) protocol comparing the persisted 34,500 moves with the greedy 936-vector basis at width 128, depth 12, seed 0, and a fixed lexicographic score/metric grammar.
- `RR-P5-STRUCTURED-BASIN-CONDUCTANCE` — the exact uniform 34,500-move Cayley kernel on all `2^936` coset states, basins at radii 7, 15, and 23, exact conductance, and an exact TV profile/tail certificate.
- `RR-P5-TOPOLOGICAL-RANK7-PROOF` — a Q-chain-complex schema with a universal rank-at-most-six case cover, boundary matrices, comparison maps, obstruction cocycle, and nonzero target pairing.
- `RR-P5-VASSILIEV-WEIGHT-SYSTEMS` — all framed degree-`d` cyclic chord diagrams, the complete 4T-only quotient, raw defining-representation `gl_n` contractions, layer projection, and framed move targets; the one-chord witness evaluates to `n^2!=0`, so 1T and implicit deframing are explicitly excluded.
- `RR-P7-ANALYTICAL-WEIGHT6-EXCLUSION/U2-GF2-EXACT-ATTEMPT` — seven pairwise-inequivalent `W0` through `W6` formal systems over exact Q/Z Boolean and bounded-carry equations with a proved GF(2) reduction bridge, characteristic-zero cardinality `sum x_i=w`, certificate-kind-specific rules, and a final contradiction; parity-only replacements and census transcripts are inadmissible.
- `RR-P7-EXACT-LASSERRE-BOUND/FORMULATION` — `FORMULATION` fixes all 1,384 Boolean variables, 1,384 Boolean generators, 64 carry equations, origin, objective, level/order/degree contract; `CERTIFICATE-GATE` requires rational Gram factors with real PSD semantics and coefficientwise equality over Q.
- `RR-P7-Z4-HULL/FORMULATION` — `FORMULATION` fixes the Z/4Z generator, complete code/dual/hull, residue/torsion codes, Lee and symmetrized enumerators, and exact MacWilliams/domain-qualified identity certificates.

These are parameter schemas or a named concrete protocol, not execution
records.  Missing branches, generic contexts, promise-only prose, missing
source hashes, or malformed required fields invalidate `REGISTERED`.

The mutable unsigned review, finding, and status prefix is frozen separately
in `evidence/p5-phase-7-unsigned-snapshot.json`, SHA-256
`16c6266a220f134b34b44688a29038267ab3c72668d66d3fb5dd9c8bdf25c471`.
Its strict base64 entries decode to the exact raw unsigned files with SHA-256
values `bbff2d72b4e9864fc3643534d817e339930348b955eb45a0c9100d967bdc1b9f`,
`c12259a4002c39a39632719bf4af851ad37df03652797add8e89d7556d9f764f`,
and `5a3e2503b4ee6321ba3975344a4a75031c5f5ebc5360782555704ecffde12852`
for reviews, finding events, and implementation status respectively.  A
future reviewed final delta is acceptable only when removing exactly that
delta reconstructs objects byte-bound to these immutable unsigned snapshots;
central semantic validation remains required in addition to the byte pins.

`P5A-INTEGRATION` remains `in_progress` with empty aggregate-evidence and
review-ID lists.  The six round-1/round-2/round-3 mathematics and engineering
NOT CLEAR records are registered monotonically and hash-bind their memos; all
six round-1, five round-2, and two round-3 findings remain open, and all three
source ledgers remain `pending_final_review`.  Fresh round-4 mathematics and
engineering reviewers must each audit the exact chronological union of 21
source IDs and 13 remediation IDs.  Mathematics owns the R1/R3 partition plus
mathematics findings 001 through 007 (23 IDs total); engineering owns R2 plus
engineering findings 001 through 006 (11 IDs total).  No close, final
aggregate, or completion is claimed here.
