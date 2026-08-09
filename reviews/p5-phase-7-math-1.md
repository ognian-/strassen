# Plan 5 Phase 7 mathematics/scope review — round 1

Review ID: `P5A-P7-MATH-1`  
Role: `mathematics_scope`  
Reviewer: `/root/phase7_math_review`  
Deliverable: `P5A-INTEGRATION`  
Outcome: **NOT CLEAR**  
Counts: 0 blockers, 2 majors, 0 minors  
Findings: `P5A7-MATH-001`, `P5A7-MATH-002`  
Closes: none

## Disposition

The unsigned Phase-7 checkpoint is strong on preservation and traceability:
all earlier Plan-5 phase gates pass in normal and optimized modes; the 114-row
taxonomy is canonical and keeps all 46 maximal parents OPEN; the exact 21
source-review finding IDs and all three source ledgers reconcile; the 120
historical threads have no dangling research disposition; and no final review,
finding close, aggregate, waiver, or completed Phase-7 status is fabricated.

It is not mathematics/scope-clear. Several rows are terminalized as
`REGISTERED` even though their records only say what a future registration
must declare, while omitting those declared values. Several of the same rows
also use generic or mathematically incompatible analysis contexts and
registry-only dependencies. Those defects hit the core Phase-7 deliverable in
Plan 5 section 12: registration-grade formulations with exact completion
evidence. They do not promote a theorem, but they prevent the registration
deliverable itself from being complete.

## Findings

### `P5A7-MATH-001` — major — templates are terminalized as exact registrations

`evidence/p5-phase-7-integration.json` marks all 16 formulation rows
`REGISTERED`, but several records are imperatives or templates rather than the
exact formulation their own completion criterion says is fixed.

- `RR-P5-QUANTUM-FUNCTIONALS` says “for one declared tensor or presentation”
  and degree `d`, but declares no tensor/leader identity, degree, finite
  partition universe, character convention, admissibility inequalities, or
  normalization. Its completion criterion says those data “are all fixed”.
- `RR-P5-DVC-KL-STRATA` says to fix the Dür–Vidal–Cirac labels, action,
  closure order, comparable intervals, and polynomial convention, but records
  none of the labels, group/action data, closure edges, intervals, or the
  promised recurrence/certificate schema. Its completion criterion likewise
  says every one is typed.
- The same promise-in-place-of-record shape occurs in additional
  terminalizations, most clearly
  `RR-P5-SPARSE-BASIS-BEAM-PERFORMANCE` (no algorithm, basis version,
  budgets, seeds, or metric definitions),
  `RR-P5-STRUCTURED-BASIN-CONDUCTANCE` (no state space, transition kernel,
  basin, or quantitative output convention),
  `RR-P5-TOPOLOGICAL-RANK7-PROOF` (no chain objects, maps, or obstruction),
  `RR-P5-VASSILIEV-WEIGHT-SYSTEMS` (no diagram domain, relations, or fixed
  evaluation/invariance target), and
  `RR-P7-ANALYTICAL-WEIGHT6-EXCLUSION/U2-GF2-EXACT-ATTEMPT` (the branch IDs
  exist, but the “allowed exact identities” and per-branch proof-certificate
  grammar are not supplied).

The checker does not establish the missing semantics. Its general registration
gate checks field equality with the taxonomy, nonempty strings, prose length,
and a few marker words for the five mandatory rows. Consequently a long
description of data that should someday be fixed passes as evidence that the
data are fixed.

Required correction: make every terminalized registration a concrete,
machine-readable formulation record. Either instantiate its declared domain
and conventions, or define a genuinely parameterized schema with explicit
required fields, types, invariants, and branch-specific completion tests.
Bind those exact fields in `registry_taxonomy.json`, the integration report,
the research registry, and hostile semantic mutations. A row whose formulation
is still only a promise to register must not be terminalized `REGISTERED`.

### `P5A7-MATH-002` — major — contexts and dependencies are not exact

Several registration records contradict their own scope or use placeholders
where Plan 5 requires the standard exact analysis-context tuple.

- `RR-P5-QUANTUM-FUNCTIONALS` and `RR-P5-DVC-KL-STRATA` both use
  `base_ring = "arbitrary base allowed by the maximal endpoint"` and
  `characteristic = "unrestricted"`, although neither row has a maximal
  parent. The cited three-qubit/DVC and quantum-functional formulations do not
  acquire field-independent orbit labels, closure order, or quantum data from
  that dangling phrase.
- `RR-P7-EXACT-LASSERRE-BOUND/FORMULATION` is explicitly an exact rational
  SOS certificate with real PSD semantics, rational Gram factors, and
  coefficientwise polynomial identities. Its context nevertheless says
  arbitrary base and unrestricted characteristic. This conflicts directly
  with `terry_form.md`, which derives real moment equations and requires exact
  rational PSD matrices.
- `RR-P5-MODULE-LIFTS/FORMULATION` has distinct rational and integral
  branches but one generic arbitrary/unrestricted tuple. It does not bind each
  source module to its exact acting group and the corresponding `Q` or `Z`
  lift/lattice context.
- Additional fixed finite questions are also broadened by generic contexts:
  the sparse-basis beam and short-syzygy conductance questions are about the
  declared binary move system, not an unrestricted base. Several historical
  registrations list only `registry_taxonomy.json` and
  `research-registry.md` as dependencies, omitting the mathematical or
  computational objects named by their formulations.

Required correction: give every registration its actual field/ring,
characteristic, format, locus, action, and branch-specific relation kind;
split mixed-ring branches when one tuple cannot state them honestly. Replace
registry-only dependency placeholders with the exact source objects and
version/hash bindings needed to determine the formulation. Extend the gate to
reject generic context text for fixed-domain registrations and to check the
structured dependency/domain fields.

## Mandatory and additional registration audit

| Row | Audit result |
|---|---|
| `RR-FOUNDATION-TK/AUT-EPSILON-FINITE-ATTEMPT` | Nonclaim and finite epsilon scope are retained, but its final structured grammar should be checked as part of `P5A7-MATH-001`. |
| `RR-P5-DVC-KL-STRATA` | Not complete: missing instantiated labels/action/closure/interval data and exact field context. |
| `RR-P5-FRAMED-VIRTUAL-SIGNATURE-ESCAPE` | No execution claim; branch distinction is honest, but dependencies are registry-only and the exact branch schema is not present. |
| `RR-P5-FULL-WEIGHT-ENUMERATOR/TYPED-FORMULATION` | Scope-clear: separate fixed `S^perp`/`M(epsilon)` and `S`/`M*(epsilon)` branches; affine coset excluded. |
| `RR-P5-MODULE-LIFTS/FORMULATION` | Detailed intended outputs and nonclaims, but mixed `Q`/`Z` branches lack exact branch contexts/actions. |
| `RR-P5-QUANTUM-FUNCTIONALS` | Not complete: no declared input/degree/convention/admissibility domain; generic dangling context. |
| `RR-P5-SHITOV-GEOMETRIC-MECHANISM` | Honest nonclaim, but only a future-formulation template with registry-only dependencies. |
| `RR-P5-SIGNED-COSET-MACWILLIAMS` | Enumerator separation and GF(2) scope are clear; dependency binding is registry-only. |
| `RR-P5-SIGNED-GRAM-DETERMINANT-GROWTH` | Rational/tower nonclaims are clear; dependency binding is registry-only. |
| `RR-P5-SPARSE-BASIS-BEAM-PERFORMANCE` | Not exact: fixed GF(2) empirical objects and declared budgets/seeds/metrics are absent. |
| `RR-P5-STRUCTURED-BASIN-CONDUCTANCE` | Not exact: fixed binary state/kernel/basin and output conventions are absent. |
| `RR-P5-TOPOLOGICAL-RANK7-PROOF` | Not exact: no actual chain/diagram/obstruction formulation is recorded. |
| `RR-P5-VASSILIEV-WEIGHT-SYSTEMS` | Not exact: no fixed diagram relations/evaluation/invariance formulation is recorded. |
| `RR-P7-ANALYTICAL-WEIGHT6-EXCLUSION/U2-GF2-EXACT-ATTEMPT` | Branch universe and nonclaim are honest; promised proof-certificate grammar is absent. |
| `RR-P7-EXACT-LASSERRE-BOUND/FORMULATION` | Certificate identity and nonclaims are good, but arbitrary-base context contradicts rational/real PSD semantics. |
| `RR-P7-Z4-HULL/FORMULATION` | Scope-clear: `Z/4Z`, dual/hull/residue/torsion/enumerator grammar, no construction claim, signed parent deferral retained. |

No registration is being rejected for lack of theorem execution. The findings
concern only whether the formulation and exact completion evidence promised by
Phase 7 are actually present.

## Exact 21-ID source-finding audit

No source finding is formally closed by this NOT CLEAR review. “Supported”
below means its substantive implementation evidence passed this independent
audit; “retain” means the final close must wait for the new Phase-7 finding.

| Finding ID | Disposition and evidence |
|---|---|
| `R1-B1` | Supported: the preamble and section 15 state the bounded, field-scoped objective honestly; all 46 maximal parents remain OPEN and no rational/global endpoint is promoted. |
| `R1-B2` | Supported: `evidence/p5-phase-6-classification-assemblies.json` and `classification_coverage.json` bind the cap-free GF(2) discrete, theta, realization, scalar/Brent, `r<=6`, and exact-value chain. |
| `R1-B3` | Supported: the Phase-5 report keeps the affine goal coset, row code, and syzygy code disjoint and binds Greene only to `(S^perp,M(epsilon))` and `(S,M*(epsilon))`. |
| `R1-B4` | Supported: the exact F7 minor certificate terminates only the declared graphic `M(epsilon)` convention; cographic/link/Reidemeister consequences are explicitly not claimed. |
| `R1-M1` | Supported: the Phase-3 report has the pair-groupoid theorem, injective relation-cell tier, trivial categorical isotropy, and cost coboundary `wt(y)-wt(x)`. |
| `R1-M2` | Supported: constructor V1 is `EXP_INCONCLUSIVE`; correspondence V1 is uninstantiated, has no attempt terminal, and carries the exact signed prerequisite deferral. |
| `R1-M3` | Supported: all 24 taxonomy attempt rows use only THM, scoped THM-NEG, or EXP_INCONCLUSIVE; phase and integration ledgers expose the capped frontiers. |
| `R1-M4` | **Retain**: execution attempts/deferrals are present, but exact-Lasserre and related registration completion is not exact under `P5A7-MATH-001/002`. |
| `R1-M5` | Supported honestly: the chart row remains `EXP_INCONCLUSIVE` because weights 5–6 were not exhausted; the separate cap-free GF(2) exact-value chain is not transported to the chart/Q. |
| `R1-REC` | **Retain**: objective and non-goals are corrected, but final approval cannot issue while two Phase-7 majors remain. |
| `R2-1` | Supported: the plan and registry make full rational classification an explicit non-goal. |
| `R2-2A` | Supported: GF(2) lower/value, realization, scalar, and full assembly children are independently certificate-bound in Phase 6. |
| `R2-2B` | Supported: `evidence/p5-phase-3-relation-bridges.json` closes only `RR-FOUNDATION-RELATION-BRIDGES/U2-GF2`; the general parent remains OPEN. |
| `R2-2C` | **Retain**: the F-13 assignments and bounded terminals exist, but the analytical/registration-grade closeout still contains the template/context defects above. |
| `R2-3` | Supported: the 114-row canonical taxonomy has an exact 46-entry OPEN-parent resolution ledger (30 child resolutions, 10 signed deferrals with child, 6 signed deferrals). |
| `R3-M1` | Supported: Phase 3 records `pi0=A/K~=S`, trivial `pi1` for the Picard groupoid, shifted classifying two-type `pi1~=S, pi2=0`, and no surviving 33,564-dimensional homotopy group. |
| `R3-M2` | Supported: Phase 1 recomputes the GF(2) Jacobian exactly (`rank=61`, `nullity=23`) and marks characteristic-zero agreement as comparison-only, not inheritance. |
| `R3-M3` | Supported: Phase 6 distinguishes 2,592 descriptors from 1,296 faithful maps, certifies target fixing/orbit 36/stabilizer 36, and restricts tangent action to the presentation stabilizer. |
| `R3-M4` | Supported: every signed atom lift and integer-zero evaluation is checked before the 34,500-column algebra cap; saturated kernel/torsion remain explicitly `EXP_INCONCLUSIVE`. |
| `R3-M5` | Supported: `historical_threads.json` has 120 anchored entries (96 research, 24 closure provenance), 18 policy exclusions, and zero dangling research disposition; Plan-1/2/3/4 contributions are 7/23/13/30. |
| `R3-M6` | Supported: all three source review artifacts exist, their hashes match their central records and integration ledgers, and every cited review ID resolves. |

## P5-R1 / P5-R2 / P5-R3 ledger audit

- `P5-R1` binds `reviews/p5-review-1.md` at
  `78f47e14a999fbc9f12791cdafa9b45282131484a766c445639cff374fcbd470`,
  its exact ten IDs including `R1-REC`, and an ordered disposition for each.
- `P5-R2` binds `reviews/p5-review-2.md` at
  `4d0b72de28b48f65f44033dd0524a2f1efaae81fc4d412c6796fd5dbc3de0b28`,
  its exact five IDs, and the exact `R2-2A/B/C` to plan `R2-2a/b/c`
  normalization.
- `P5-R3` binds `reviews/p5-review-3.md` at
  `e5b5d754748472712cd9cbd19efb2c773e5ccd9991d3f4d15baf90a8451c443c`,
  its exact six IDs and dispositions.

All three remain `pending_final_review`; their ordered union is 21 unique IDs.
The unsigned checkpoint contains no future review record or finding event.
The proposed collective partition is disjoint and exhaustive: mathematics
would close R1+R3, engineering R2, and both reviewers must audit all 21 IDs.
That partition is mathematically acceptable because R2 is the source
coverage/traceability ledger and receives a separate full mathematics audit.
It cannot be applied in this round: this NOT CLEAR review closes neither a
finding nor a source ledger. A fresh independent mathematics/scope review is
required after remediation.

## Parent, terminal, history, and nonclaim audit

- Canonical taxonomy: 114 unique rows; status partition is 46 OPEN, 22 THM,
  3 ENG_COMPLETE, 21 EXP_INCONCLUSIVE, 5 THM-NEG, 16 REGISTERED, and 1
  DEFERRED. Every maximal parent is OPEN and phase-null.
- All attempt rows have one legal terminal. Every EXP row is represented in a
  pinned phase source or one of the five integration ledgers; exact branches
  carry no false frontier, and capped branches name their cap and unexplored
  set.
- The fixed Phase-5 constructor terminal does not activate correspondence;
  the signed prerequisite deferral binds its production terminal record and
  the two clear Phase-5 reviewers.
- GF(2) classifications, tangent data, matroid/code slices, and census results
  are not transported to `Q`; bounded, corpus, chart, and registration results
  are not promoted to maximal parents.
- All Plan-1/2/3/4 historical research anchors resolve to a live taxonomy row
  or reviewed terminal; no retirement waiver exists and none is silently
  inferred.
- `P5A-INTEGRATION` remains exactly `in_progress` with empty evidence and
  review-ID arrays and a null waiver. The integration report remains
  `unsigned_in_progress` and explicitly disclaims execution, theorem status,
  full rational classification, and fabricated final records.

## Frozen checkpoint and commands

The supplied checkpoint matched before review, after all executable probes,
and immediately before this memo was written:

```text
9657d6add2c1603989c1742daa08e8b492700f7a3f970052a5f367442ab564a1  plan-5.md
97b93a7144108fae3fbdb1e39bf064cd68ef603359398edc5d3a1f6c047a3638  registry_taxonomy.json
2dfaf6263f6b4e49a80823c8955164a0fa6501863d3b8a308f9c19474117bae9  evidence/p5-phase-7-integration.json
0941e485d938457da67d44c974e6568f827a57383d4ad0a7c2d23e7c92a454e4  evidence/p5-phase-7-reviewed-sources.json
b272a936ef184ebc5ac6a97479e5a434395437068816ed62d04e7d461d4b19c9  research-registry.md
8a648a3323b79ffbcb8c27c8fda83693390625ecdc6789c6c7f0478b2a5284f1  implementation_status.json
639d0c0009e5fbc3bbd14dc4da9867dcc408f4fb8a9a5b6dfb33291835d01ddf  p5_phase7_checks.py
fd031a796dc2c8f770ae3dc308559cfb6b002a9fd801ce4710894814ef2d5b36  p5_phase6_checks.py
```

Independent canonical serialization reproduced normative-row SHA-256
`78b768038d120b9e3e6fba4fceb0372d60dd3bfbc432be99ba2edfa610709e5d`,
historical-inventory SHA-256
`ba7f32db983e9136ef62cec21192c84076afaa4e78b5e7f3deb2930bcf4a4ef0`,
and integration payload self-hash
`9c723ea75e16d1e2f37f8868f578fb73591c3bcfb31f4acd9bd0403f166884a8`.

The following all passed:

```text
python p5_phase0_checks.py
python -O p5_phase0_checks.py
python p5_phase1_checks.py
python -O p5_phase1_checks.py
python p5_phase2_checks.py
python -O p5_phase2_checks.py
python p5_phase3_checks.py
python -O p5_phase3_checks.py
python p5_phase4_checks.py
python -O p5_phase4_checks.py
python p5_phase5_checks.py
python -O p5_phase5_checks.py
python p5_phase6_checks.py
python -O p5_phase6_checks.py
python p5_phase7_checks.py
python -O p5_phase7_checks.py
python validate_claims.py
python -O validate_claims.py
```

Read-only targeted probes additionally checked canonical/self hashes, all 16
registration records, all 46 OPEN-parent resolutions, every attempt terminal,
literal terminal-source coverage, all 120 historical dispositions, the exact
21-ID union and normalizations, the three source-record hashes, the unsigned
lifecycle, and absence of future closes.

## Final outcome

**NOT CLEAR**

