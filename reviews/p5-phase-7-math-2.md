# Plan-5 Phase 7 mathematics/scope review — round 2

Review ID: P5A-P7-MATH-2  
Role: mathematics_scope  
Reviewer: /root/phase7_math_review_round2  
Deliverable: P5A-INTEGRATION  
- Outcome: **NOT CLEAR**

Counts: 0 blockers, 4 majors, 0 minors  
Findings: P5A7-MATH-003, P5A7-MATH-004, P5A7-MATH-005, P5A7-MATH-006  
Closes: none

## Disposition

The remediation is materially stronger than the round-one checkpoint. It
introduces a content-addressed structured artifact with 22 exact analysis
contexts, 16 registration records, 26 branch schemas, closed required-field
lists, typed fields, invariant AST records, completion tests, and explicit
nonclaims. The integration report binds each registration to its structured
record and exact source IDs, and the checker rejects prose-only substitution.
The quantum/DVC contexts are now characteristic zero, the Lasserre row
distinguishes rational certificate coefficients from real PSD semantics, the
module row has separate rational and integral branches, the beam/conductance
rows are fixed GF(2), and W0 through W6 are separate branches.

That structural remediation does not yet make the deliverable
mathematics/scope-clear. Four exact schemas are completion-ready in name but
mathematically undefined or inconsistent in substance. These are formulation
defects, not objections that an OPEN research problem has not been executed.
The affected records correctly disclaim execution; the problem is that a
future result cannot soundly satisfy the registered completion grammar as
written.

The frozen checkpoint did not drift:

| Path | SHA256 |
|---|---|
| plan-5.md | 9657d6add2c1603989c1742daa08e8b492700f7a3f970052a5f367442ab564a1 |
| registry_taxonomy.json | bb515e7d43a4fd71c4de67b5bc26a9af5b7286dbd4b290c732ca6c56635485ef |
| evidence/p5-phase-7-formulations.json | fccf564c3c814c52df83294dfa09ec29edf86af7b280caf2269ae241b24dd7f8 |
| evidence/p5-phase-7-integration.json | 551fd6996aa9ffb05a16627981d821c06ca01528e71acc210a85d836a414672c |
| evidence/p5-phase-7-reviewed-sources.json | f5c045dbc16e42ce823c25a12882f5a94eafba6c6923134112cf43e47218c9f3 |
| p5_phase6_checks.py | f323a13ea4ca64a1b4c11bd4fa384ec4ee01205d435a676ba70fe042d6a7b846 |
| p5_phase7_checks.py | 856ef3a591b4182eb263a54de9e40145d1943d7b06de3125ee6ed6d70d93bd17 |

The structured artifact's canonical payload hash is
82116e490f4b103ad3a09eabc0bb3f78099dedb3a0895ef5c9881e4587a1755a.

## Findings

### P5A7-MATH-003 — major — the quantum-functional output has no defining functional equation

Location: evidence/p5-phase-7-formulations.json, context CTX-QUANTUM-C and
record RR-P5-QUANTUM-FUNCTIONALS / branch FORMULATION; mirrored in the
taxonomy and the integration registration.

The record now fixes a tensor, degree, all length-at-most-two partitions, the
ordinary symmetric-group character convention, all Kronecker coefficients, a
rational theta, marginal-spectrum records, and an object called
functional_output. It never defines the quantum functional that this output
must equal.

In particular:

- no invariant or completion test gives the entropy expression, extremum, or
  asymptotic convention relating theta and the marginal spectra to the output;
- orbit_closure_marginal_records has no declared exhaustive index/domain, so
  “every marginal certificate” is circular rather than a finite coverage
  condition;
- QF-004 checks only a normalization label involving F(<1>)=1, not equality
  between functional_output and a function of the supplied tensor, theta, or
  marginal data;
- typing every output as an ExactPositiveAlgebraicNumber is not justified for
  a general entropy extremum over algebraic spectra. A minimal polynomial and
  isolating interval can certify an arbitrary unrelated algebraic number
  without certifying a quantum functional.

The nonclaim “No Kronecker coefficient or quantum functional value is
computed by this schema” is appropriate, but it does not repair the
registration: a parameter schema may defer computation while still having to
define exactly what a valid computed value would mean.

Required acceptance: name the precise upper/lower quantum-functional
convention, logarithm/entropy normalization, admissible moment-polytope or
finite-degree domain, and exact formula or optimization linking tensor,
theta, marginal records, and output. Distinguish a finite-degree
Kronecker approximation from an asymptotic quantum functional. Give an
exhaustive certificate domain and an output representation that is valid for
that convention (or prove the claimed algebraicity). The checker must reject
removal or alteration of the functional equality, admissible domain,
extremum convention, or output certificate independently of the prose hash.

### P5A7-MATH-004 — major — the rational module branch reduces arbitrary Q matrices modulo two

Location: evidence/p5-phase-7-formulations.json, contexts CTX-MODULE-UNION and
CTX-MODULE-Q and record RR-P5-MODULE-LIFTS/FORMULATION /
RATIONAL-LIFT-FORMULATION, especially rational_actions,
reduction_isomorphisms, invariant MODQ-003, and MODQ-COMPLETE.

The branch correctly separates Q representations from Z lattice lifts, but
then asks MODQ-003 to compare “rho_Q mod 2” with the six GF(2) source
representations. Reduction modulo two is not defined for an arbitrary rational
matrix: a coefficient such as 1/2 has no image in GF(2). A GF(2)
reduction_isomorphism cannot itself supply the missing integral structure.

The integral branch is coherent on this point because its unimodular integer
actions reduce modulo two. The rational branch needs its own 2-integral
model. Without one, the advertised Q-versus-GF(2) compatibility equation and
completion test are not well-typed, so the round-one Q-versus-Z issue remains
open despite the branch split.

Required acceptance: either supply a G16-stable Z_(2) lattice (or an explicit
integral lattice) in every rational module, bases in which every action and
chain map has odd-denominator entries, proof of lattice stability, and the
resulting reduction maps; or define a different exact comparison that never
uses undefined rational reduction. Hostile tests must include an
even-denominator rational action and reject it before any GF(2) comparison.

### P5A7-MATH-005 — major — W0 through W6 fix only parity in the declared GF(2) formal system

Location: evidence/p5-phase-7-formulations.json, context
CTX-ANALYTICAL-GF2 and record
RR-P7-ANALYTICAL-WEIGHT6-EXCLUSION/U2-GF2-EXACT-ATTEMPT, all branches W0
through W6; mirrored by research-registry.md's claim that these are
“exact-weight axioms.”

Each branch puts Hx=Phi, x_i^2=x_i, and sum_i x_i=w into one FormalAxioms
field under a GF(2) context. In characteristic two, the last equation fixes
only parity:

- W0, W2, W4, and W6 all impose the same right-hand side 0;
- W1, W3, and W5 all impose the same right-hand side 1.

The completion text's alternative “over GF(2) or exact Q character algebra”
does not type a sound mixed-ring system: Hx=Phi is a parity equation, while
exact Hamming cardinality is an integer/characteristic-zero equation.
Nor does the generic statement that proof steps cite an “allowed exact rule”
enumerate certificate-kind-specific rules that bridge those systems. Thus the
seven branch labels and constant strings do not establish seven exact-weight
proof domains.

Required acceptance: provide a typed, sound encoding of both parity and exact
cardinality. For example, lift all 64 parity checks to integer/rational
Boolean equations with bounded carry bits and impose sum_i x_i=w over Q, or
give separate fully specified formal systems for Fourier, dual-polynomial,
and Nullstellensatz certificates with a proved semantics for exact Hamming
weight. Each W branch must be inequivalent to every other branch as a formal
axiom set, and mutations that replace W6 by its parity-equivalent W0 equation
or remove the carry/cardinality bridge must fail.

### P5A7-MATH-006 — major — the raw defining-representation gl_n evaluation cannot descend through 1T

Location: evidence/p5-phase-7-formulations.json, context CTX-VASSILIEV-Q and
record RR-P5-VASSILIEV-WEIGHT-SYSTEMS / FORMULATION, especially
relation_matrices, gl_evaluation_records, invariant VAS-002, and
VAS-COMPLETE.

The schema requires complete 1T and 4T relation rows and, at the same time,
the raw gl_n defining-representation contraction to vanish on every one of
those rows. The standard Lie-algebra weight system satisfies 4T, but the raw
framed gl_n evaluation does not satisfy 1T. For the one-chord diagram, which
1T kills, the trace-form contraction is

sum_(i,j) trace(E_ij E_ji) = n^2,

which is nonzero for every n at least one. The focused exact probe returned
1, 4, 9, and 16 for n=1,2,3,4. Consequently VAS-002 makes the registered
completion schema unsatisfiable under its stated defining-representation
convention.

Required acceptance: choose and type one coherent target. Either register a
framed chord-diagram weight system modulo 4T only, or provide an explicit
deframing/framing-correction map and prove that the corrected evaluation
annihilates 1T as well as 4T. Bind the chosen convention to layer projection
and move targets. A one-chord fixture must distinguish and reject the current
raw-gl_n-plus-1T combination.

## Audit of all 16 registrations and every branch

| Registration and branches | Round-two mathematics/scope result |
|---|---|
| RR-FOUNDATION-TK/AUT-EPSILON-FINITE-ATTEMPT — FINITE-DICTIONARY-AUTOMORPHISMS | Scope-clear: fixed 64x1000 GF(2) epsilon matrix, labeled columns/basis, Q*E=E*P, group-law test, exhaustive-list criterion, and explicit separation from Conjecture TK. |
| RR-P5-DVC-KL-STRATA — FORMULATION | Scope-clear: C/PGL(2,C)^3, six nonzero DVC strata, seven cover edges, all comparable intervals, normalization, and exact recurrence/resolution certificate route. |
| RR-P5-FRAMED-VIRTUAL-SIGNATURE-ESCAPE — FRAMED-VIRTUAL-N2; HIGHER-N | Scope-clear as two parameter schemas: each fixes exact signed data, an action/move domain, invariance checks, a non-tautology witness, and no theorem execution claim. |
| RR-P5-FULL-WEIGHT-ENUMERATOR/TYPED-FORMULATION — ROW-CODE-FORMULATION; SYZYGY-CODE-FORMULATION | Scope-clear: S-perp and S are disjoint full domains of sizes 2^64 and 2^936; the affine goal coset is excluded. |
| RR-P5-MODULE-LIFTS/FORMULATION — RATIONAL-LIFT-FORMULATION; INTEGRAL-LIFT-FORMULATION | Not clear under P5A7-MATH-004. The Z branch is typed; the Q branch's mod-two reduction is undefined without a 2-integral lattice. |
| RR-P5-QUANTUM-FUNCTIONALS — FORMULATION | Not clear under P5A7-MATH-003. The finite representation-theory inputs are typed, but no quantum-functional equality or admissible extremum domain connects them to the output. |
| RR-P5-SHITOV-GEOMETRIC-MECHANISM — FORMULATION | Scope-clear: exact component-rank certificates plus a shorter direct-sum decomposition and incidence mechanism are required; degeneration alone is explicitly insufficient. |
| RR-P5-SIGNED-COSET-MACWILLIAMS — FORMULATION | Scope-clear: the rank-64 dual-character domain, signs, all 1001 coefficients, Krawtchouk identity, integrality/nonnegativity, and total 2^936 normalization are exact and remain outside Greene. |
| RR-P5-SIGNED-GRAM-DETERMINANT-GROWTH — FORMULATION | Scope-clear as a finite-level composition proxy: every level 1..k_max, exact support-Gram/determinant/Smith data, singular branch, and no rank/descent/asymptotic claim. |
| RR-P5-SPARSE-BASIS-BEAM-PERFORMANCE — FORMULATION | Scope-clear concrete protocol: fixed source/move bytes, naive start, raw 34,500 versus greedy 936 moves, width 128, depth 12, deterministic tie-breaking, and ordered metrics. |
| RR-P5-STRUCTURED-BASIN-CONDUCTANCE — FORMULATION | Scope-clear parameter schema: all 2^936 states, uniform 34,500-move kernel, exact basins 7/15/23, boundary-flow definition, irreducibility/detailed balance, and exact TV horizon/tail certificate. |
| RR-P5-TOPOLOGICAL-RANK7-PROOF — FORMULATION | Scope-clear as a research schema: universal rank-at-most-six case cover, chain maps/overlaps, cocycle vanishing, nonzero target pairing, and explicit prohibition on citing the classical lower bound as completion. |
| RR-P5-VASSILIEV-WEIGHT-SYSTEMS — FORMULATION | Not clear under P5A7-MATH-006: raw defining-representation gl_n does not annihilate 1T. |
| RR-P7-ANALYTICAL-WEIGHT6-EXCLUSION/U2-GF2-EXACT-ATTEMPT — W0; W1; W2; W3; W4; W5; W6 | Not clear under P5A7-MATH-005: seven labels exist, but their GF(2) cardinality equations collapse to two parity classes. |
| RR-P7-EXACT-LASSERRE-BOUND/FORMULATION — FORMULATION; CERTIFICATE-GATE | Scope-clear for the reviewed issue: Q coefficient identities, real PSD via exact rational Gram factors, all 1,384 Boolean variables, 64 carry equations, objective/degree contract, and coefficientwise certificate verification are separated from solver output. |
| RR-P7-Z4-HULL/FORMULATION — FORMULATION | Scope-clear: Z/4Z generator/code/dual/hull, residue/torsion, Lee and symmetrized enumerators, exact transform certificates, and explicit nonconstruction/parent deferral. |

## Exact 27-ID audit in the required order

No finding below is formally closed by this review. “Supported” means the
underlying remediation/evidence passed this independent audit; “retain” means
final closure must wait for the four new formulation findings.

| Finding ID | Audit disposition |
|---|---|
| R1-B1 | Supported: the finite/bounded objective is explicit, full Q classification is a non-goal, and all 46 maximal parents remain OPEN. |
| R1-B2 | Supported: Phase 6 certificate-binds the cap-free GF(2) discrete, theta, realization, scalar/Brent, r<=6, exact-value, and assembly chains. |
| R1-B3 | Supported: the affine goal coset, row code S-perp/M(epsilon), and syzygy code S/M-star(epsilon) remain disjoint throughout the Phase-5 and Phase-7 formulations. |
| R1-B4 | Supported: the Tait terminal is only the declared graphic M(epsilon) convention via an exact F7 minor; cographic, link, checkerboard, and Reidemeister consequences remain unclaimed. |
| R1-M1 | Supported: the fixed presentation has the pair-groupoid tier, injective relation-cell tier, trivial categorical isotropy, and weight-difference coboundary. |
| R1-M2 | Supported: constructor V1 remains EXP_INCONCLUSIVE; correspondence V1 is uninstantiated, no framework retirement follows, and the signed prerequisite deferral is preserved. |
| R1-M3 | Supported: all attempt rows use only THM, scoped THM-NEG, or EXP_INCONCLUSIVE with coverage; registration is a separate nonexecution terminal. |
| R1-M4 | Retain: the instrumented rows are assigned and Lasserre/Z4 are now well-scoped, but the analytical W0-W6 registration is not an exact-weight formal system under P5A7-MATH-005. |
| R1-M5 | Supported: chart W0-W6 exclusion and the weight-7 witness assemble only the declared U2/GF(2)/cap-two value; no cross-field transport occurs. |
| R1-REC | Retain: objective and non-goals are corrected, but final approval cannot issue with four new Phase-7 majors. |
| R2-1 | Supported: full rational classification and every listed maximal endpoint remain explicitly outside completion. |
| R2-2A | Supported: the GF(2) lower/value, realization, scalar, and full-assembly children have independent exact evidence chains. |
| R2-2B | Supported: relation bridges close only the fixed U2/GF(2) child; the general parent remains OPEN. |
| R2-2C | Retain: all F-13 rows have assignments, but the analytical child is not registration-grade until P5A7-MATH-005 is fixed. |
| R2-3 | Supported: the canonical 114-row taxonomy has a complete 46-entry OPEN-parent resolution ledger and global validation. |
| R3-M1 | Supported: the strict Picard groupoid has pi0=S and pi1=0; its classifying two-type has pi1=S and pi2=0; 33,564 counts relation generators, not a surviving homotopy group. |
| R3-M2 | Supported: the GF(2) Jacobian is recomputed exactly with rank 61 and nullity 23; rational agreement is comparison-only. |
| R3-M3 | Supported: Phase 6 distinguishes 2,592 descriptors from 1,296 faithful target-fixing maps and limits equivalence to the target stabilizer plus presentation symmetries. |
| R3-M4 | Supported: signed atom lifts and integer-zero evaluation precede the capped saturated-kernel/torsion attempt; no GF(2)-to-Z inference is made. |
| R3-M5 | Supported: historical_threads.json has complete anchored provenance and zero dangling research dispositions, including the exact word-distance row. |
| R3-M6 | Supported: all three source-review artifacts exist, hashes and central records match, and every cited review ID resolves. |
| P5A7-MATH-001 | Retain: structured fields/tests now replace prose templates, but quantum, analytical, and Vassiliev schemas remain undefined or inconsistent under P5A7-MATH-003, P5A7-MATH-005, and P5A7-MATH-006. |
| P5A7-MATH-002 | Retain: contexts are substantially corrected, including Q/real PSD and fixed GF(2) rows, but the rational module branch still uses undefined Q-to-GF(2) reduction under P5A7-MATH-004. |
| P5A7-ENG-001 | Supported in this mathematics audit: the Phase-6 successor bridge binds the complete canonical Phase-7 report and rejects stripped-domain mutations; normal and optimized Phase-6 checks pass. |
| P5A7-ENG-002 | Supported: verify_all.py's full manifest executes Plan-5 Phase 0, 1, and 2 gates as well as Phases 3-7 in both modes. |
| P5A7-ENG-003 | Supported: central status validation, exact unsigned lifecycle binding, duplicate-row/type rejection, and evidence/review-field checks pass in normal and optimized modes. |
| P5A7-ENG-004 | Supported: the final memo parser requires one exact CLEAR outcome, an exact embedded JSON record, full checkpoint/audit bindings, byte-distinct reviewer memos, and rejects duplicate or negative substitutes in hostile fixtures. |

The required ordered 27-ID domain is therefore present and audited in full.
The mathematics review's authorized prospective partition is the 18 IDs
R1-B1 through R1-REC, R3-M1 through R3-M6, P5A7-MATH-001, and
P5A7-MATH-002. Because this review is not clear, none of that partition is
closed.

## P5-R1 / P5-R2 / P5-R3 source-ledger audit

- P5-R1 binds reviews/p5-review-1.md at
  78f47e14a999fbc9f12791cdafa9b45282131484a766c445639cff374fcbd470,
  contains exactly R1-B1, R1-B2, R1-B3, R1-B4, R1-M1, R1-M2, R1-M3,
  R1-M4, R1-M5, R1-REC in order, and has one matching disposition each.
  R1-M4 and R1-REC must remain pending because of the new findings.
- P5-R2 binds reviews/p5-review-2.md at
  4d0b72de28b48f65f44033dd0524a2f1efaae81fc4d412c6796fd5dbc3de0b28,
  contains exactly R2-1, R2-2A, R2-2B, R2-2C, R2-3, and exactly records the
  A/B/C case normalization. R2-2C remains pending.
- P5-R3 binds reviews/p5-review-3.md at
  e5b5d754748472712cd9cbd19efb2c773e5ccd9991d3f4d15baf90a8451c443c,
  contains exactly R3-M1 through R3-M6 in order, and all six substantive
  corrections are supported by the current evidence.

All three ledgers still correctly say pending_final_review. Their finding-ID
domains are disjoint and their ordered union is the first 21 IDs of the
required 27-ID audit. The proposed collective close partition remains
disjoint and exhaustive: this mathematics review would own P5-R1 and P5-R3,
while the engineering review would own P5-R2, but both reviewers audit all
three. No source ledger is closed by this not-clear result.

## Source provenance, nonclaims, and checker boundary

All 23 structured source bindings match their live SHA256 bytes, and the
separate reviewed-source manifest matches its frozen hash. Every registration
uses source IDs resolved by that source table; the integration report repeats
the corresponding source paths and binds the exact structured record, artifact
hash, specification kind, and nonclaims. The 16 records retain appropriate
nonexecution boundaries, including the maximal-parent deferrals for module
lifts, Lasserre, Z4, analytical exclusion, TK, full enumerators, and related
programs.

The checker correctly prevents prose from substituting for structured data:
it requires the exact formulation artifact and canonical payload, all
contexts/records/branches/fields/invariants/tests, taxonomy equality, exact
record bindings, and hostile structural mutations. The limitation exposed by
this review is different: the checker pins the current semantic strings, so
it also pins the four mathematical errors above. Passing byte-integrity and
schema-shape checks cannot establish that a pinned formula is well-defined.

## Commands and focused probes

The following read-only checks were run:

- sha256sum on the seven frozen paths listed above;
- python p5_phase7_checks.py;
- python -O p5_phase7_checks.py;
- python validate_claims.py;
- python -O validate_claims.py;
- python verify_all.py --suite full --mode both;
- structured JSON summaries covering all 22 contexts, 16 records, and 26
  branches;
- exact focused probes showing W0..W6 map to 0,1,0,1,0,1,0 in GF(2), that
  1/2 has no mod-two reduction, and that the raw gl_n one-chord contractions
  are 1,4,9,16 for n=1,2,3,4;
- direct inspection of plan-5.md, plan-1.md, plan-2.md, plan-3.md,
  terry_form.md, theory.md, the taxonomy, research registry, all three source
  reviews, both round-one Phase-7 reviews, lifecycle/review/finding records,
  and the relevant checker code.

All normal and optimized commands passed, including the full verification
manifest. There was no checkpoint drift. Those passes support the unaffected
registrations and lifecycle claims; they do not waive P5A7-MATH-003 through
P5A7-MATH-006.

## Final review result

No finding, source ledger, or Phase-7 lifecycle row is closed by this review.
The four majors require remediation and a fresh independent mathematics/scope
review. Because the outcome is not clear, this memo intentionally contains no
final-clear attestation.
