# Plan 5 — Finite Composition, Bounded Discharges, and Classification Assemblies

This plan rectifies the composition failures left by `plan-4.md`, and it has
been revised under three review rounds (review IDs `P5-R1`, `P5-R2`,
`P5-R3`; records at `reviews/p5-review-1.md`, `reviews/p5-review-2.md`,
`reviews/p5-review-3.md`, mirrored in `reviews/reviews.json`; dispositions
in section 2).  Plan 4 delivered audit-complete foundations as
disconnected instruments and registered every ambitious endpoint **OPEN** at
maximal scope without assigning any phase to assemble what the instruments
already support.  Plan 5 assigns those assemblies.

**Objective, stated honestly (per review recommendation).**  This is a plan of
finite composition and bounded discharges, made classification-facing.  It
does **not** reach full gadget classification over `Q`: the rational normal
form, full-stabilizer identification, global realization rigidity, scalar
uniqueness over all rational realizations, and the rational `r <= 6`
exclusion remain **OPEN** at maximal scope.  What this plan is required to
reach:

1. a complete, independently certified, **field-scoped** classification
   assembly at `GF(2)` — all four obligations of
   `strassen_classification.md` (discrete exhaustion, theta-only survival,
   projective realization rigidity, scalar compatibility) plus the `r <= 6`
   exclusion and the exact-value node, executed by exhaustive methods that
   are cap-free over `GF(2)` because the factor space `GF(2)^4` is finite —
   or a recorded `EXP`-inconclusive state with complete coverage;
2. closure of every dischargeable restricted instance of every existing
   **OPEN** row, with typed children;
3. mandatory classification-facing gates on the rational side — attempts
   with logged certificates, never silent skips;
4. no unregistered thread, and a validator that makes silent loss
   unrepresentable.

The rule of this plan:

> Every implemented asset is either **composed** into an exactly-scoped
> claim or **certified closed** by exact evidence, including negative
> evidence.  No thread is silently dropped: each registry row ends this plan
> discharged, falsified at its declared scope with a certificate, left
> `EXP`-inconclusive with a complete coverage ledger, or formally deferred
> with a written rationale and reviewer sign-off.

Nothing here weakens plan-4's claim contract.  Timeouts, bounded runs,
samples, and solver failures remain non-evidence.  All results use the same
status tags, the same analysis-context tuple, the same `python` /
`python -O` double gate, and the same mutation-fixture standard.

## 1. Findings rectified

Findings **F-1**–**F-9** record the pre-review gaps between available assets
and their application.  Findings **F-10**–**F-13** were added by review.

| id | finding | available pieces that were not composed |
|---|---|---|
| **F-1** | The knot bridge was quarantined with no intermediate targets: `RR-P0-KNOT-BRIDGE` demands a full diagram functor plus completeness, and `phase4_checks.py` even string-forbids knot vocabulary. | `K_{n,n}` embedding genus data (`matrix_complex.py`), the orientation double cover (`theory.md` §2.3), the verified `gl_n` weight-system engine (`knot_invariants.py` §D), the signed `W7` form `L±` with det 13500, and plan-2 §2.2's already-articulated framed/virtual routes. |
| **F-2** | The Greene/Tutte/Thistlethwaite stretch vanished from `research-registry.md` entirely — not discharged, not registered. | The ε-column matroid (`syzygy_graph.py`, `audit1_factor_matroids.py`), exact weight-transform machinery (`coset_macwilliams.py`). |
| **F-3** | Representation theory ran only on the Fourier/abelian side (`mixing_bound.py`).  The symmetry side never touched the move data: no orbit/fixed-point data for the 936-dim syzygy kernel, the 34,500-atom module, or the 33,564-dim relator kernel under any action. | Verified `G16` action (`gadget_isotropy.py`), wreath cycle-index engine (`tower_meinardus.py`), goal-isotropy orbit machinery (`coset_macwilliams.py`), exact GF(2) linear algebra. |
| **F-4** | The valid-algorithm census stopped one composition short: subset orbits and cycle indices exist, the syndrome was never hooked in (`tower_meinardus.py` prints its own disclaimer). | The above plus the 64-bit syndrome and meet-in-the-middle machinery (`uniform_search.py`, `isd_decode.py`). |
| **F-5** | The named theorem of the program — a finite presentation of the GF(2) transition structure — was fully in hand and neither claimed nor registered. | Complete move presentation (`secondary_syzygies.py`: 34,500 atoms, rank 936, complete 33,564-dim relator basis), spanning weight-3 basis (`syzygy_basis.py`), evaluation functor ε, cost data, the 11-move `d*` witness (`u_dstar_witness.pkl`), proved PROP soundness (`gadget_prop.md`). |
| **F-6** | The PROP signature structurally cannot express the calculus's own moves: no hub/linear-gadget zero-cost nodes (grep "hub" in `gadget_prop.py`: zero hits), and Kronecker distribution is one-directional.  The R1-analog row of plan-2's dictionary is therefore inexpressible in principle. | The uniform model with hubs and its cost bookkeeping (`theory.md` §3); the typed witness machinery of `relations.py`. |
| **F-7** | Finite classification content sat as supplied-case instruments: the unlabeled `K_{3,3}` reconstruction attempt never ran though `small_ground_automorphisms` exists; the degeneration machinery was exercised only on fixtures, never on the pinned corpus; cross-corpus comparisons were computed but never promoted to even EXP claims; no corpus pair received a recorded rational equivalence/separation attempt. | `intrinsic.py` automorphism enumeration, `u2_classification.py` encoders, `operations.py`/`laurent.py`/`relations.py` certificate kinds, `n3_experiment.py` per-scheme reports. |
| **F-8** | Representation-theory applications (Kronecker-coefficient quantum functionals; 2×2×2 orbit-closure small-strata polynomials) were dropped with no registry row. | Plan-2 §7 and framework 8 record exact formulations worth registering even if never executed. |
| **F-9** | Meta-cause, first half: the registry admitted only maximal endpoints and plan-4 §13/§14 mapped audit findings to quarantine enforcement, not discharge attempts. | The registry itself, `validate_claims.py`, and the review protocol. |
| **F-10** | `RR-FOUNDATION-RELATION-BRIDGES` is the same failure shape as F-3/F-4: `relations.py` ships all six typed witness kinds (presentation gauge, isotropy, reversible syzygy, directed reduction, restriction, orbit degeneration / border decomposition), and nothing composes them into typed implication/equivalence claims even on the fixed U2-GF(2) presentation, where such bridges are finite and certifiable. | `relations.py`, `equivalence.py`, `secondary_syzygies.py`, `operations.py`, `laurent.py`. |
| **F-11** | Even the GF(2) classification chain was left half-assembled: only the discrete children (matroid cases, theta-only, `r<=6`) were scheduled.  The dependency graph (`strassen_classification.md`) also routes projective realization rigidity and scalar uniqueness over all surviving realizations into global classification; no children existed for them, and the discrete enumeration was not required to re-verify Brent compatibility for every enumerated realization. | `u2_classification.py` (`encode_realization_equations`, `encode_residual_equivalence`, `encode_brent_scalar_compatibility` and their verifiers), `finite_normal_form.py`. |
| **F-12** | Meta-cause, second half: the restricted-instance rule was enforced per-phase and by historical-thread checks only.  An OPEN row touched by no phase escapes both.  Enforcement must be a validator-level global audit: every OPEN row needs typed children or a signed deferral. | `validate_claims.py`, `claims_registry.json`, `implementation_status.json`. |
| **F-13** | Instrumented rows with neither a finding nor a restricted child: `RR-P0-SIGNED-GRAM-DESCENT` (`linking_signed.py` exists), `RR-P4-BOUNDED-LOCAL-GENERATION` (the complete kernel is in hand), `RR-P3-GENERAL-FINITE-NORMAL-FORM` (GF(2^k)/n=2 children undeclared), `RR-P7-NEW-SUBSTITUTION-LOWER-BOUND` / `P5-UNIVERSAL-SUBSTITUTION-ELIMINATION` (`substitution_checker.py` is a typed step checker), `RR-P6-REMAINING-EXACT-Q-TANGENTS`, `RR-P7-ANALYTICAL-WEIGHT6-EXCLUSION`, `RR-P7-SIGNED-INTEGRAL-KERNELS`, `RR-P7-Z4-HULL`, and the structured U3 ISD-plus-lift front (`plan-1.md` closeout: kernel dim 90,396 + the lift gate). | The cited scripts and `exact_linalg.py`'s integral kernels. |

## 2. Review findings and dispositions

Severity per plan-4: blocker = plan invalid or unverifiable as written;
major = required claim/gate unsound or incomplete.  All blockers and majors
are fixed in place; none is waived.

| review id | severity | substance | disposition |
|---|---|---|---|
| **R1-B1** / **R2-1** | blocker | Maximal classification endpoints were excluded by definition, making the plan's title claim unattainable by construction. | Objective renamed to "finite composition, bounded discharges, classification assemblies" with an explicit honest-scope statement (preamble); classification-facing phases added (Phase 6 Tracks A/B, §11). |
| **R1-B2** / **R2-2a** | blocker | Phase 6 omitted realization rigidity and scalar uniqueness (both are explicit dependencies in `strassen_classification.md`), and never required Brent compatibility per enumerated realization. | Phase 6 restructured: the full four-obligation chain plus value-chain children at GF(2) scope, with a mandatory joint Brent-compatibility gate at every enumerated realization; Q-side gates mandatorily attempted (§11). |
| **R1-B3** | blocker | The Greene phase conflated three enumerators: the coset distribution `a_w`, the row code `S^\perp` governed by `M(ε)`, and the syzygy code `S = ker ε` governed by the dual matroid; the goal coset needs signed-coset (MacWilliams/Krawtchouk) data, not an ordinary Tutte specialization; coset slices were falsely reused as row-code shells. | Phase 4 preamble declares the three typed objects with incompatible types; reuse claim deleted; Phase 5 Part B rewritten with per-enumerator exactness and the Greene pair `M(ε) ↔ S^\perp`, `M*(ε) ↔ S` (§9, §10-B). |
| **R1-B4** | blocker | "Graphic" is insufficient for a Tait conclusion: Thistlethwaite starts from a planar Tait graph with checkerboard data; a declared convention and embedding are required. | `RR-P5-TAIT` rewritten: minor set `{F7, F7*, M(K5), M(K3,3), M*(K5), M*(K3,3)}` (planar-graphic under the declared convention), rotation-system genus-0 embedding certificate, medial construction, checkerboard/sign data, declared `M` vs `M*` convention (§10-B). |
| **R1-M1** | major | A GF(2)-linear kernel certificate among atom boundaries is not a category presentation; the translation action groupoid, involution/commutation relations, and a faithfulness proof are required; "cost norm additive" must be a source-dependent cost-difference cocycle. | Phase 3 rewritten as the action-groupoid presentation theorem with relations R1–R3, a faithfulness clause (null-boundary words reduce to identity), and the cost 1-cocycle (§8). |
| **R1-M2** | major | One constructor's counterexample cannot falsify the whole knot framework; a fatgraph with gadget vertices is not automatically a PD-coded link (strand components, four-valent crossings, over/under or virtual data need definition). | THM-NEG scope narrowed to the declared constructor and crossing semantics; constructor output requirements strengthened (PD code with strand components, four-valent structure, declared crossing data); framework-level retirement requires a separately signed retirement decision drawn from the falsification record, not from one counterexample (§3 rule 1, §10-A). |
| **R1-M3** | major | Completion rules conflicted: Phase 5 demanded exactly one of THM/THM-NEG while final completion allowed bounded/EXP fallbacks. | Contract amendment adds `EXP` inconclusive-with-coverage-ledger as the third legal terminal state for attempt rows; applied uniformly (§3 rule 4, §10, §12 definitions). |
| **R1-M4** / **R2-2c** | major | Several instrumented rows were only registered or absent (structured U3 ISD+lift front, exact Lasserre, analytical weight-6 exclusion, signed integral kernels, Z4 hull; the F-13 cluster). | Phase-0 global sweep assigns every one a typed child or signed deferral; capped execution attempts added where instruments exist (U3 structured ISD+lift; integral kernels of the fixed boundary; exact-Q tangents; substitution restricted claims) (§5, §11-B, §13). |
| **R1-M5** | major | An exact `w <= 6` zero census was underclaimed: over GF(2) in the declared cap-2 universe it is an exact chart-scoped value theorem when matched with the weight-7 upper witness. | New child rows `P5-SUPPORT-CAP2-EXACT-VALUE/U2-GF2-CHART` and certified-weight-6-exclusion close on that evidence, with non-transportability stated; the dismissive sentence is removed (§9). |
| **R2-2b** | major | `RR-FOUNDATION-RELATION-BRIDGES` was the same F-pattern and missing from the findings list. | Added as finding F-10; discharged at U2-GF(2) scope inside Phase 3 (§8 deliverable 3). |
| **R2-3** | major | F-9 was self-defeating: per-phase enforcement never touches untouched rows. | Added as finding F-12; enforcement moved to validator-level global row-coverage audit with the complete row-by-row disposition table (§5, §13). |
| **R3-M1** | major | The transition-groupoid statement was contradictory: the acting group is `S = ker ε`, not the gadget module; words modulo all kernel relators act freely and transitively, so trivial isotropy (not a kernel-module homotopy group) is what the certificates establish; the 33,564-dim relator kernel supplies relation 2-cells; and the 24 neutral moves are source-dependent (neutral at naive, not everywhere). | Phase 3 rewritten in two coherent tiers: the pair-groupoid theorem `F_2^34500/ker∂ ≅ S`, and the relation-cell inclusion `i:K=ker∂ -> A` with `H1=A/K≅S`, `H2=ker(i)=0`.  The strict Picard groupoid has `pi0≅S`, `pi1=0`; its classifying 2-type has `pi1≅S`, `pi2=0`.  The 33,564 R3 vectors count independent generating 2-cells, not a surviving homotopy group.  Cost is the weight coboundary `δ(wt)` with only source-named neutrality claims (§8). |
| **R3-M2** | major | Phase 1 imported the certified rational tangent dimension (23) into characteristic 2, which plan-4 §7 forbids. | Phase 1 now recomputes the GF(2) Jacobian rank/nullity exactly and persists the actual values; the stabilizer-module child is defined on the recomputed module and executed in Track A (§6 deliverable 7, §11-A). |
| **R3-M3** | major | Computing a stabilizer inside a preselected group proves completeness only relative to that group; and the equivalence action on presentations of a fixed target is the target's stabilizer (times gauge and slot permutations), not the full ambient group. | Track A now opens with the exhaustive enumeration of `Stab_GF(2)(<2,2,2>)` inside the ambient GF(2) format group (finite only because the field is finite), with per-element tensor-identity certificates; dedup uses `gauge ⋊ S_r ⋊ Stab`; the child is renamed `RR-FOUNDATION-FULL-STABILIZER/GF2-AMBIENT-POINT` with written non-claims (§11-A, §13). |
| **R3-M4** | major | Reinterpreting GF(2) atom boundaries over Z does not ensure `ε_Z ∂_Z = 0`. | Phase 3 integral-kernel attempt restructured: signed/oriented integer atom lifts, per-atom integer-zero evaluation verification, then saturated kernel plus cokernel/homology torsion; partial liftability yields an explicitly renamed unsigned-integer experiment and the row stays OPEN (§8). |
| **R3-M5** | major | The taxonomy audit cannot discover unregistered historical ideas; witness: the plan claimed the exact naive-to-Strassen word distance had a registered row while none existed. | New machine-readable `historical_threads.json` (source file, line anchor, thread id, disposition) enforced by the validator; new row `RR-P5-EXACT-WORD-DISTANCE-DSTAR` added (§5, §13). |
| **R3-M6** | major | The cited review IDs lacked repository artifacts. | `reviews/p5-review-{1,2,3}.md` created and mirrored in `reviews/reviews.json`; Phase-0 and Phase-7 gates require every cited review ID to resolve in the review records (§5, §12). |

## 3. Claim contract amendments

Plan-4 §1 stands.  Amendments:

1. **`THM-NEG`**, scoped exactly.  A negative certificate closes exactly the
   declared construction, formalism, or locus named in the row's scope.  It
   never closes a family of alternative constructions.  Falsifying
   constructor v1 falsifies constructor v1; broader retirements require a
   separate signed retirement decision (rule 3 below).
2. **Restricted-instance rule.**  Every **OPEN** row must name, as separate
   child rows, its strongest currently supported restricted instances
   (field, locus, weight bound, domain, presentation).  Children are
   dischargeable; a child result is never promoted to its parent.
3. **Retirement rule.**  A row or thread may be retired only with a written
   rationale, changed-artifact list, and both phase reviewers' sign-off,
   recorded in `implementation_status.json` as a waiver of type
   `retirement`.  Silence is not retirement.
4. **Terminal states of attempt rows.**  An attempt row closes with exactly
   one of: **THM** (positive certificate), **THM-NEG** (scoped negative
   certificate), or **EXP inconclusive** with a complete coverage ledger
   naming every unexplored branch and the cap that stopped it.  "Remained
   open" without a ledger is not a terminal state anywhere in this plan,
   including the diagram phases.
5. **Quarantine lifecycle.**  Plan-4's source-string quarantine on knot
   vocabulary remains until Phase 5 Part A resolves the declared
   constructor.  On **THM** it lifts exactly inside the discharged
   construction's claim scope and tightens elsewhere; on **THM-NEG** it
   becomes permanent for that construction, with the certificate cited.
6. **Enumerator typing (review-mandated).**  The affine solution coset
   `x_0 + ker ε`, the row code `S^\perp = im ε*`, and the syzygy code
   `S = ker ε` are three incompatible typed objects.  Greene's theorem
   applies to a code paired with its column matroid: `(S^\perp, M(ε))` and
   the dual pair `(S, M*(ε))`.  The goal-coset distribution is the signed
   MacWilliams/Krawtchouk transform of `S^\perp` (plan-3 §2.1) and is never
   a Tutte specialization.  No artifact may reuse counts across these types.

## 4. Review protocol amendments

Plan-4 §3 stands.  Additions:

- **Global row-coverage audit (fixes F-12 / R2-3).**  Phase 0 produces
  `registry_taxonomy.json`: every OPEN row either gains typed
  child/attempt rows each assigned a phase, or an explicit `deferral` field
  with written rationale and both reviewers' recorded approval.
  `validate_claims.py` fails at Phases 0 and 7 if any OPEN row lacks both.
  The audit also fails on unreferenced historical threads (F-9's original
  rule) and on any OPEN row untouched by all phases without deferral.
- A phase review must verify the restricted-instance rule for every row its
  phase touches, including any children the phase closes or leaves
  inconclusive.
- Negative-resolution certificates receive the same adversarial review as
  positive ones, including mutation rejection of the obstruction witness,
  and a separate review of the *scope* of every THM-NEG (rule 1 of §3).

## 5. Phase 0 — Registry repair and global sweep **[ENG]**

### Deliverables

- `claims_registry.schema.json` v2: `parent_row`, `restricted_instance_of`,
  `deferral` (with rationale and reviewer fields), and the `retirement`
  waiver type; `validate_claims.py` implements the global row-coverage audit
  of §4.
- `registry_taxonomy.json`: the machine-checked inventory assigning every one
  of the ~45 live OPEN rows its children/attempts or its signed deferral —
  no exceptions; the human-readable rendering is section 13 of this plan.
- `historical_threads.json` (R3-M5): a machine-readable inventory of
  historical ideas, independent of registry rows: entries
  `{thread_id, source_file, line_anchor, disposition}`, where disposition is
  a live registry/child row id or a signed retirement id.  The validator
  fails if any thread entry dangles, if any registry closure lacks its
  thread back-reference, or if a cited review id does not resolve in
  `reviews/reviews.json`.  The lint enumerates open-question markers in
  `plan-1.md`–`plan-4.md` and `theory.md` and requires thread entries.
  `RR-P5-EXACT-WORD-DISTANCE-DSTAR` is its first entry (the plan previously
  asserted this row existed; it did not — recorded as fixed under R3-M5).
- `research-registry.md` amendments: the new rows of section 13; the
  `RR-P0-KNOT-BRIDGE` chain (`RR-P5-DIAGRAM-CONSTRUCTION` →
  `RR-P5-MOVE-CORRESPONDENCE` → `RR-P4-REIDEMEISTER`); enumerator typing
  notes on `RR-P7-COMPLETE-DUAL-SHELLS`; THM-NEG completion alternatives
  added wherever a discharge-or-falsify row exists.
- `implementation_status.json` rows for plan-5 deliverables `P5A-REGISTRY`
  through `P5A-INTEGRATION`.
- `p5_phase0_checks.py`.

### Gates

- The validator's global audit passes: every OPEN row has children with
  phase assignments or a signed deferral; rows newly touched by this sweep
  include at minimum the F-13 cluster.
- The sweep itself is a reviewed deliverable: the two phase reviewers sign
  every deferral rationale explicitly.
- `historical_threads.json` has zero dangling entries; every review id cited
  anywhere in plan/claim documents resolves in the review records.
- Registry integrity and historical-thread checks pass under both modes.

### Research boundary

This phase changes records only; no mathematical claim moves status here.

## 6. Phase 1 — Symmetry decomposition of the gadget, syzygy, move, and relator modules **[ENG]**

Rectifies **F-3**.  All claims are exact finite linear algebra over GF(2)
under the verified cube-induced group `G16` (and any further declared finite
action that passes Gate 1).  Group orders here are even and the ground field
has characteristic 2: semisimple/Maschke language is forbidden.  Deliverables
are permutation-orbit data, fixed-space nullities, invariant-section
dimensions, and intertwiner dimensions — never "irreducible decomposition."
Report prose must say "modular setting; orbit and fixed-point data."

### Deliverables

- `symmetry_decomposition.py`:
  1. **Gate 1 — ε-equivariance.**  For every declared group element, a
     verified action on the 64-bit tensor module with `ε(g·x) = ρ(g)·ε(x)`
     on all 1,000 gadgets.  Elements failing equivariance are excluded and
     the phase proceeds over the residual verified-equivariant subgroup,
     recorded explicitly.  Nothing below is asserted for a failed element.
  2. Orbit decomposition of the 1,000-gadget set and the 448-goal-covering
     subset, reconciled against the cycle-index totals of `orbit_census.py`.
  3. Induced action on the 34,500 move atoms: orbit count/sizes and
     incidence with the weight-3/4 strata; the per-orbit refinement of the
     exact 135-syzygies-per-gadget regularity number.
  4. Per-element fixed-space nullities of `(g + I)` on the 936-dim syzygy
     kernel and on the 1,000-dim gadget module; invariant-section dimensions
     of the kernel under the group and each cyclic subgroup.
  5. Fixed-space nullities on the image of the atom boundary and on the
     33,564-dim relator kernel, with rank/nullity reconciliation per element.
  6. The one-toggle explanation target: exact determination of whether the
     24 neutral weight-4 toggles are a union of orbits, and the
     orbit/stabilizer structure of the 25-basis-vector support of the `d*`
     reduction.
  7. **GF(2) tangent recomputation (prerequisite instrument).**  The Brent
     Jacobian at the Strassen fixture is recomputed exactly over GF(2):
     rank, kernel nullity, and declared-action orbit-tangent rank are
     recomputed and persisted as GF(2) values.  The certified rational
     values (rank 61, nullity 23, quotient dimension zero) are
     characteristic-0 data and are forbidden as inherited characteristic-2
     claims (plan-4 §7 gate); agreement or divergence with the rational
     values is recorded as data only.  The stabilizer-module child that
     consumes this module is defined on the recomputed kernel and executed
     in Phase 6 Track A (`RR-P5-TANGENT-STABILIZER-DECOMPOSITION`), after
     the ambient stabilizer enumeration it depends on.  Parent row
     `RR-P0-DEFORMATION-TO-MODULI` remains OPEN.
- `p5_phase1_checks.py`.

### Gates

- Gate 1 runs first and its result is persisted; every downstream report
  names the actual acting group.
- Orbit and nullity totals reconcile with all previously certified totals
  (135 regularity, rank 936, relator nullity 33,564, point-orbit counts).
  Any mismatch invalidates the phase.
- Mutation fixtures: one flipped orbit assignment and one perturbed
  fixed-space claim are rejected by the verifier.
- "Irreducible," "semisimple," or "isotypic" applied to GF(2) modules fails
  the phase.

### Research boundary

Brauer character theory applies only to odd-order elements.  Rational and
integral lifts of these modules are **OPEN** (`RR-P5-MODULE-LIFTS`); the
integral kernel of the fixed atom boundary is attempted at Phase 3 (F-13).

## 7. Phase 2 — PROP signature completion **[ENG + foundational THM]**

Rectifies **F-6**.  Completes the syntax so the calculus of `theory.md` §3
is expressible; asserts nothing topological.

### Deliverables

- `gadget_prop.py` extensions:
  1. **Hub nodes**: typed zero-cost linear gadgets with a declared side
     (A/B/C), a declared producer slot, and hub closure checked at
     validation: every hub cancels in evaluation.  Closure is a
     well-typedness condition, not a post-hoc filter.
  2. **Invertible distribution**: both Kronecker-distribution rewrites gain
     formal inverse rewrites (`collect`), typed and cost-tracked.
  3. Hub expand/collapse rewrites with explicit signed cost effects
     (multiplicative cost zero; linear cost stated).
- `gadget_prop.md` v2: soundness proof extended to hubs (closedness ⇒
  evaluation unchanged, by induction on hub-nesting depth) and to invertible
  distribution (coefficientwise bilinearity both directions); theorem tag
  versioned; the v1 tag remains valid for the hub-free fragment.
- `p5_phase2_checks.py` with mutation fixtures: an unclosed hub rejected at
  construction; collect-after-distribute round-trip identities on
  randomized-in-schema fixtures; corrupted closure witness rejected.

### Gates

- All pre-existing `phase4_checks.py` PROP gates pass unmodified.
- Multiplicative cost of every hub move is verified zero coefficientwise,
  including composition-through-Kronecker fixtures.
- The v2 proof document is independently re-reviewed as a foundational THM;
  fixtures are labeled non-proof.
- The plan-2 dictionary's R1-analog row is now *expressible*, demonstrated
  on a declared Strassen expression, with an explicit non-claim:
  expressibility is not a diagram move and discharges no part of Phase 5.

### Research boundary

Kernel completeness and coherence at general scope remain **OPEN**
(`RR-P4-PROP-KERNEL-COMPLETENESS`, `RR-P4-COHERENCE`), with the completed
signature recorded as their parent scope.  No interchange beyond what
evaluation soundness supplies is asserted.

## 8. Phase 3 — Transition-groupoid presentation theorem **[THM + ENG certificates]**

Rectifies **F-5**, **F-10**, and part of **F-13**.  Review correction
applied: the certified kernel is linear data; a presentation theorem for the
transition structure additionally requires the groupoid statement, the
involution/commutation relations, and a faithfulness clause.

### The statement (scoped, corrected under R3-M1)

Inside the declared GF(2), support-cap-2, `n=2` universe, let `X = naive + S`
be the solution coset, where `S = ker ε`.  The acting group is `S`, not the
ambient gadget module: translation by a vector outside `S` changes the
syndrome and leaves the coset.  Arrows are, for each state `x` and each of
the fixed 34,500 move atoms, the translation arrow `(x,a): x → x + ∂a`,
with `∂` the atom-to-gadget-module boundary.  Because the atoms span `S`,
`im ∂ = S`.

Generating relations:

- **R1 (involution).**  `(x,a)·(x+∂a,a) = id_x` — toggling is self-inverse
  over GF(2).
- **R2 (commutation).**  Independent toggle words that are path-composable
  both ways are equal; these are word-level relations reducing to elements
  of the kernel of the induced boundary on words.
- **R3 (linear relators).**  The certified complete 33,564-element basis of
  the atom-boundary kernel, each basis vector inducing the displayed
  null-boundary word relation.

**Theorem, Tier 1 — the presented transition 1-groupoid is a pair
groupoid.**  Words in the atoms form, under R1 (involution) and R2
(commutation), the free GF(2) vector space `F_2^34500`; quotienting by R3 —
the certified complete basis of `ker ∂` — gives

```text
F_2^34500 / ker ∂  ≅  im ∂  =  S ,
```

where the second equality is the certified spanning fact (weight-3 atoms
alone span the 936-dimensional `S`).  Since `S` acts on `X = naive + S`
freely and transitively, the action groupoid `X ⋊ S` is a **pair
groupoid**: any two valid presentations of the declared coset are connected,
and connected by a unique `S`-element.  Equivalently — and this is the
faithfulness clause — every closed word with zero boundary reduces to the
identity through R1–R3.  Isotropy is trivial *because of* that clause: the
relator kernel does **not** survive as 1-categorical automorphisms.  (The
previous revision asserted both a kernel-valued homotopy group and the
reduction clause; those contradict each other and the reduction clause is
the one the certificates support.)

**Theorem, Tier 2 — relations as 2-cells.**  Set `A=F_2^34500` after R1/R2,
set `K=ker ∂` with its certified 33,564-element R3 basis, and use the actual
inclusion `i:K→A` as the relation-cell boundary.  The R3 basis is independent:
its projection to the ordered nonpivot coordinates is the identity.  Hence
`rank(i)=33,564`, `H1=coker(i)=A/K≅S` has dimension 936, and
`H2=ker(i)=0`.

Unshifted standard indexing is explicit.  The underlying strict Picard
groupoid has objects `A`, a morphism `k:a→a+i(k)` for each `k∈K`,
`pi0=A/K≅S`, and `pi1=ker(i)=0`.  Its classifying 2-type has `pi1≅S` and
`pi2=0`.  Thus the 33,564-dimensional `K` is the independent generating
2-cell module/count, not a surviving homotopy group.  Taking components gives
the `S`-labels of Tier 1 and preserves its trivial isotropy.  Scope is exactly
this finite presentation; the stronger constructions named below remain OPEN.

**Cost coboundary.**  Any path `p: x → y` has total cost effect
`wt(y) − wt(x)`, independent of representative, so cost is the coboundary
1-cocycle `c = δ(wt)` on the pair groupoid: additive along composition, and
zero along every closed path.  The certified 11-move path has total cost
`wt(Strassen) − wt(naive) = −1` because its endpoints differ, not because
individual arrows are negative in general.  The 24 weight-4 atoms certified
neutral by the one-toggle computation are neutral **at the naive source
state** — a property of the arrows `(naive, a)` — and no vanishing claim is
made for the same atoms at arbitrary sources.  The exact word distance
naive→Strassen is registered as `RR-P5-EXACT-WORD-DISTANCE-DSTAR`
(certified upper bound ≤ 11 via `u_dstar_witness.pkl`; exact minimum OPEN).

### Deliverables

- `transition_presentation.md`: the theorem document with the faithfulness
  proof assembled from the cited certified components (spanning,
  independence, `ε ∘ ∂ = 0`, the `d*` reduction, the 11-move witness),
  dependencies listed with evidence paths, scope in the first paragraph.
- `transition_presentation.py`: the independent bundle verifier, recomputing
  all components from primary fixtures and rejecting one-bit mutations of
  atom fixture, kernel certificate, and path witness.
- **Relation bridges (F-10).**  `relation_bridges.py` + report: over the
  same fixed presentation, the typed disposition of the six witness kinds of
  `relations.py` — certified implications (a presentation-gauge or
  isotropy witness mapping into the chart induces a reversible-syzygy word,
  exhibited for every such declared witness pair; a directed reduction is a
  cocycle-nonincreasing arrow sequence) and certified non-implications
  (exhibited pairs at which syzygy transition holds and isotropy fails, and
  at which degeneration preorder holds and equivalence fails, each as typed
  counterexample records).  Closes `RR-FOUNDATION-RELATION-BRIDGES/U2-GF2`;
  the general-field parent remains OPEN.
- **Bounded local generation child (F-13).**  The spanning certificate is
  promoted to the typed claim: over the declared GF(2) presentation, every
  kernel element factors through weight-3 atoms — closing
  `RR-P4-BOUNDED-LOCAL-GENERATION/U2-GF2`.  General-field parent OPEN.
- **Integral-kernel attempt (F-13, restructured under R3-M4).**  The GF(2)
  toggle boundary does not automatically define an integer complex
  (mod-2 cancellation need not cancel over Z), so the attempt runs the
  full chain in order: (i) construct signed/oriented integer lifts of the
  atoms, oriented by the signed-decomposition data (`lift_check.py`,
  `linking_signed.py`) or by an exact signing solver, with a per-atom
  lift-or-impossibility certificate; (ii) verify `ε_Z(lifted a) = 0`
  over the integers for every lifted atom; (iii) only then compute the
  saturated integer kernel and the cokernel/homology torsion of the lifted
  boundary, resource-capped.  `RR-P7-SIGNED-INTEGRAL-KERNELS/FIXED-PRESENTATION`
  closes only if the whole chain completes exactly on the full atom set.
  Partial liftability produces an explicitly named **unsigned integer
  kernel experiment** (ENG data) with its coverage, never the row.
- Registry amendments: `RR-P4-MINIMAL-HIGHER-RESOLUTION` and
  `RR-P4-PROP-KERNEL-COMPLETENESS` cite this THM as their discharged finite
  parent instance; `RR-P5-TRANSITION-PRESENTATION` created with this exact
  statement.
- `p5_phase3_checks.py`.

### Gates

- The theorem text states acting group `S`, both tiers, the faithfulness
  clause with the trivial-isotropy explanation, and the cost *coboundary*;
  the phrases "homotopy group at `x` is the kernel module" and "cost norm"
  must not appear; the words "minimal," "universal," "free resolution,"
  and "Reidemeister" appear only inside explicitly flagged non-claim
  sentences.
- Faithfulness is proved in the document from pivot/independence
  certificates; the bundle verifier independently recomputes the
  certificates but is labeled non-proof.
- The relation-cell gate recomputes the identity nonpivot projection,
  `rank(i)=33,564`, quotient dimension 936, and `ker(i)=0`; stale wording that
  retains `K` as a homotopy group is rejected.
- Every bridge disposition (implication or counterexample) is a typed record
  that the corresponding `relations.py` witness verifier independently
  re-checks; a relation-kind mismatch is rejected.  Every nonempty atom word
  is bounded, consists only of registered in-range atoms, and has full XOR
  equal to its chart endpoint difference.
- Public bundle and signed-lift verifiers validate complete exact nested
  schemas, fixed lengths, ranges, and work caps before caller-controlled
  equality, hashing, indexing, or arithmetic.  Atom overrides are exact
  bounded tuples; caller-controlled iterators are rejected without a pull.
- Adversarial certificate review signs the assembly argument, including the
  faithfulness clause, not only the components.

### Research boundary

Other fields, caps, dimensions, and presentations remain **OPEN**.  The
theorem certifies exactly what the short-move program established, with its
non-claims bound into the statement.

## 9. Phase 4 — Syndrome-constrained census and tower slices **[ENG/EXP]**

Rectifies **F-4**; review corrections applied (R1-B3 typing, R1-M5
underclaim).  Preamble (mandatory, per §3 rule 6): this phase works on the
**affine solution coset** — signed-coset data, never a Tutte object.  Any
reuse of these counts as code shells is a claim-contract violation.

### Deliverables

- `syndrome_census.py`:
  1. Goal-isotropy Burnside at declared weight slices: for each verified
     goal-isotropy element, cycle-respecting weight-`w` subset counts with
     syndrome equal to the goal; the identity term by meet-in-the-middle /
     convolution with exact big-integer arithmetic and a distinctness
     (inclusion-exclusion over collision patterns) correction, validated
     against brute force on toy subuniverses.
  2. Committed budget table:

     | identity-term slice | budget class | disposition if exceeded |
     |---|---|---|
     | `w <= 4` | exact, ENG | must complete |
     | `w = 5, 6` | exact-attempt, resource-capped | cap overrun ⇒ EXP inconclusive, row stays OPEN with ledger |
     | `w = 7` | registered (`a_7` unknown) | OPEN unless the cap clears |

     Non-identity terms at every solved weight are exact by cycle counting
     and required wherever the identity term is exact.  Corrupting a cycle
     structure or the syndrome is rejected by the verifier.
  3. Orbit partitions for slices with complete Burnside accounting:
     valid-algorithm orbit counts, stabilizer accounting, reconciliation
     against the independent coefficient.
  4. **Restricted exact-value assembly (R1-M5).**  If the solved slices
     establish zero valid words through weight 6, the plan composes the
     child rows `RR-P7-WEIGHT6-CERTIFIED-EXCLUSION/U2-GF2-CHART` (closes the
     certified variant; the *analytical* parent
     `RR-P7-ANALYTICAL-WEIGHT6-EXCLUSION` remains OPEN until an analytic
     proof exists) and `P5-SUPPORT-CAP2-EXACT-VALUE/U2-GF2-CHART`
     (zero-below-7 + the verified weight-7 Strassen witness = exact value 7
     on the identical declared chart locus).  Both children state
     chart-relativity (support-cap-2 universe, GF(2)) and forbid transport
     across fields, caps, and the intrinsic field-complete `GF(2)` value of
     Phase 6 Track A, which is a separate statement.
  5. Tower slices: syndrome-enforced cycle-index evaluation at level `k=1`
     on solved weights; `k=2` restricted slices (`w <= 3`) with per-term
     coverage; higher levels registered, not silently skipped.
  6. `census_coverage.json`: every term of every declared slice marked
     `exact`, `capped-inconclusive`, or `open`, with commands.
- `p5_phase4_checks.py`.

### Gates

- Toy-universe regressions: corrected orbit counts agree with exhaustive
  enumeration on at least three reduced universes.
- The four leaders appear in `w=7` accounting iff that slice is exact; they
  are never re-labeled the complete coefficient.
- Every report's first line declares "syndrome-valid coset" or
  "arbitrary-subset"; mixing families fails the phase; coset counts are
  never exported to any matroid/code module.
- The coverage ledger is complete; `tower_meinardus.py`'s disclaimer is
  updated to name the syndrome-enforced slices.

### Registry effect

`RR-P0-CENSUS-VALID` and `RR-P7-SYNDROME-TOWER-CENSUS` gain closed children
for exactly the solved slices/levels; parents remain OPEN with unsolved
slices enumerated.

### Research boundary

Chart-scoped value certificates are not the field-complete GF(2) rank value
and not any rational statement; both distinctions are wording-checked.

## 10. Phase 5 — Diagram bridge and matroid polynomial: discharge or falsify **[THM / THM-NEG / EXP-inconclusive]**

Rectifies **F-1**, **F-2**.  Review corrections applied: THM-NEG is scoped
to the declared construction; the Tait target is planar-graphic with
embedding and checkerboard data; the three enumerators are typed; terminal
states follow contract rule 4.

### Part A — Diagram construction and move correspondence

#### Deliverables

- `wiring_diagram.py`: a typed diagram object built from any decomposition
  in a declared coordinate chart.  Required content (review-mandated):
  strand components; a four-valent crossing structure with declared
  over/under data or declared virtual crossings (the plan-2 §2.2 virtual
  route is the default declared semantics: apex-projected cancelled face =
  virtual crossing); a rotation-system fatgraph shadow (vertices = gadget
  slots, signed edges = shared-face incidences, declared cyclic orders) with
  sign data from the orientation double cover; PD-code export.
- The per-generator expected-diagram-move table for every implemented PROP
  generator (post-Phase-2 signature, hubs included), and the
  rebuild-and-compare checker across all typed fixtures plus
  randomized-in-schema fixtures within declared caps.
- `wiring_diagram.md`: the generic per-generator argument.  Standing of the
  object: the diagram is a functor on *presentations*; the sought theorem is
  a presentation-relative move correspondence.  Class-level knot invariance
  is never asserted.

#### Terminal states (independent per attempt row, per contract rule 4)

Constructor V1 is an actual attempt.  Move-correspondence V1 begins as a
conditional registered target, not an attempt; this distinction does not
weaken rule 4 for any attempt that is actually instantiated.

- `RR-P5-DIAGRAM-CONSTRUCTION/V1` is **THM** only when every in-scope
  presentation produces the declared well-formed typed diagram.  It is
  **THM-NEG** only from an exact construction or well-formedness obstruction
  on that same domain.  A cap or unresolved construction branch is **EXP
  inconclusive** with its complete branch ledger.  A move-correspondence
  counterexample is inadmissible evidence for constructor THM-NEG.
- **Attempt activation / prerequisite rule.**  Constructor V1 **THM** is the
  sole activation event for `RR-P5-MOVE-CORRESPONDENCE/V1`.  Only then is the
  correspondence attempt instantiated and required to end in exactly one of
  rule 4's existing terminals: **THM** when every generator type induces its
  declared move, **THM-NEG** only from an exact typed generator
  counterexample, or **EXP inconclusive** after an executed attempt hits a
  declared cap and supplies the complete unexplored-generator ledger.  No
  fourth attempt terminal is introduced; in either THM case the valid
  constructor remains THM.
- If constructor V1 instead ends **THM-NEG** or **EXP inconclusive**, no
  correspondence attempt was instantiated or executed, so correspondence V1
  receives no attempt terminal at all—especially not EXP inconclusive, and
  the failed prerequisite is not called a cap.  The conditional target stays
  OPEN and receives a formal signed prerequisite deferral under §§3–4.  That
  record must cite the exact constructor terminal, give a rationale, and cite
  two independent clear Phase-5 reviews (mathematics/scope and engineering)
  bound to `P5A-DIAGRAM-MATROID`.  Until that signed record exists, silence is
  neither a terminal nor a deferral.

The taxonomy makes that future state machine-representable without adding an
attempt terminal.  The conditional row's `activation_contract` binds the
constructor prerequisite, activation terminal **THM**, nonactivation terminals
**THM-NEG** and **EXP_INCONCLUSIVE**, disposition
`SIGNED_PREREQUISITE_DEFERRAL`, actual Phase 5 deliverable
`P5A-DIAGRAM-MATROID`, an exact constructor terminal-record/evidence path, and
two distinct CLEAR mathematics/scope and engineering reviewers for that same
phase and deliverable.  A triggered prerequisite record is typed
`prerequisite`; the 16 Phase-0 scope records are separately typed
`maximal_scope`.  Before the constructor has a recorded terminal, the
conditional row has `deferral: null`.

The path is not evidence by itself.  It must resolve to strict
`P5-PREREQUISITE-TERMINAL-RECORD-V1` JSON binding the exact prerequisite row,
terminal, actual phase/deliverable, and the deferral's identical two review
IDs.  Its SHA256-bound certificate is either a
`constructor_obstruction` record for THM-NEG—with typed source expression,
well-formedness obstruction, and verifier evidence—or a
`constructor_coverage_ledger` for EXP_INCONCLUSIVE—with the declared cap and
exactly one complete `P5-COVERAGE-LEDGER-V1` entry for every constructor
branch, including every unexplored frontier.  Fixture-only records are
permanently inadmissible as production evidence.

`RR-P4-REIDEMEISTER` and all class-level content remain OPEN under every V1
terminal.  Alternative constructors may be registered as `…/V2`, `…/V3`
children.  Framework-level retirement of plan-2's knot program is always a
separate signed retirement decision; neither V1 negative terminal retires it.

### Part B — ε-matroid, Greene pairing, and the Tait question

#### Deliverables

- `matroid_polynomial.py`:
  1. The ε-column matroid as a first-class GF(2)-represented object
     (1,000 elements, rank 64), rank-oracle reconciled against
     `exact_linalg.py`.
  2. **Typed Greene-pair checks.**  Greene's theorem is invoked only on the
     typed pairs `(S^\perp, M(ε))` and `(S, M*(ε))`.  For each, the slices
     asserted are exactly the shells made exact by that enumerator's own
     enumeration: low-weight codeword shells of `S^\perp` require an
     output-weight-indexed enumeration (the support-≤3 dual-input scan of
     plan-3 is *not* a complete output-weight shell, plan-3 §2.4, and is
     used only as named partial data); syzygy-code low-weight shells use the
     exact wt ≤ 4 data plus any shell completed by declared enumerations.
     Each verified slice is an exact coefficientwise check of the Greene
     specialization with independent verification and explicit coverage.
     The goal-coset distribution is not input to any of these checks.
  3. **The Tait target, corrected.**  `RR-P5-TAIT` seeks a *planar graphic*
     realization (or, under a separately declared dual convention,
     cographic) of the ε-matroid together with: the certified
     excluded-minor result — under the graphic convention the set
     `{F7, F7*, M(K5), M(K3,3), M*(K5), M*(K3,3)}`, each found minor
     shipped as an exact deletion/contraction certificate; a genus-0
     rotation-system embedding certificate with face tracing; the medial
     graph/link construction; checkerboard coloring with declared Tait sign
     data; and the declared `M` vs `M*` convention in the row text.
     A capped unsuccessful search is EXP inconclusive with coverage.
- Registry rows: `RR-P5-GREENE-SLICES` (slice-scoped), `RR-P5-TAIT` (as
  corrected), `RR-P5-FULL-WEIGHT-ENUMERATOR` (tied to
  `RR-P7-COMPLETE-DUAL-SHELLS`, OPEN).

#### Gates (both parts)

- Fixture-only agreement never closes a row; arguments operate at
  generator-type / matroid-axiom level.
- No coset count enters a matroid check; no matroid polynomial is presented
  as a link polynomial without the full Tait chain above.
- If Part A returns THM-NEG(v1), every document motivating knot language
  gains a pointer to the v1 falsification certificate and the pending
  retirement decision; chart statistics keep their plan-4 labels.

### Research boundary

Reidemeister completeness, class-level knot invariants, and any knot reading
of `det L` remain OPEN absent the full chain including completeness; the
matroid polynomial layer is matroid content regardless of the Tait outcome.

## 11. Phase 6 — Classification assemblies **[THM + EXP]**

Rectifies **F-7**, **F-11**, and the F-13 cluster's classification-facing
parts.  Review correction applied (R1-B2 / R2-2a): all four obligations of
the global classification are scheduled, at the scope where the instruments
are exhaustive, with Brent compatibility enforced per realization.

### Track A — the field-scoped GF(2) classification chain

Over `GF(2)` the essential-nonzero factor space is finite
(`GF(2)^4 \ {0}` has 15 vectors), so the four obligations are, in
principle, exhaustively checkable **without any support cap**.  Track A
runs that assembly with committed resource caps and per-branch certificates;
cap overruns are EXP inconclusive with complete ledgers, never theorems.

Deliverables, in dependency order:

- **Ambient stabilizer enumeration (first; R3-M3).**  The equivalence group
  acting on presentations of a fixed target tensor is the target's
  stabilizer (times gauge and slot permutations) — an ambient nonsquare
  element moves the tensor and so produces a presentation of a *different*
  target.  Over GF(2) the ambient format group `GL(2,2)^3 ⋊ D6` is finite
  (2,592 elements), so `Stab_GF(2)(<2,2,2>)` is enumerated exhaustively
  inside the ambient group with a per-element tensor-identity certificate;
  no preselected subgroup is involved.  Child row
  `RR-FOUNDATION-FULL-STABILIZER/GF2-AMBIENT-POINT`: certified agreement (or
  exhibited discrepancy) between this exhaustively enumerated ambient point
  stabilizer and the stabilizer generated by the declared action
  generators.  Row scope: the point stabilizer in the ambient GF(2) tensor
  action at the fixed target; written non-claims: the stabilizer *group
  scheme*, anything over the algebraic closure, anything over Q.  All
  Track-A deduplication uses the resulting presentation-equivalence action
  `gauge ⋊ S_r ⋊ Stab_GF(2)` (GF(2) gauge is trivial).
  **Phase-6 implementation erratum (2026-08-08).**  The displayed order
  2,592 double-counts the square factor symmetry: the faithful typed square
  symmetry is `C3 ⋊ C2 ≅ D6 ≅ S3` of order six, not an additional
  order-twelve action.  The all-64-basis action certificate has exactly
  `6^3 * 6 = 1,296` distinct target-fixing maps.  Therefore the original
  2,592-scoped child remains in the taxonomy and terminates `THM-NEG`, while
  the corrected restricted child
  `RR-FOUNDATION-FULL-STABILIZER/GF2-FAITHFUL-ACTION` terminates `THM` at the
  faithful 1,296-map scope.  Downstream Track-A quotienting uses only this
  corrected action; the maximal parent remains OPEN.
- `gf2_exhaustion.py`: cap-free exhaustive enumeration of
  essential-nonzero rank-7 factor-configuration triples over `GF(2)`
  satisfying flattening constraints, with simultaneous-isomorphism
  deduplication under the presentation-equivalence action computed above and
  **mandatory joint Brent compatibility at every enumerated realization** — a matroid-level
  survivor without a verified Brent-compatibility certificate is a hard
  gate failure, not a case.  The same machinery runs the sibling `r <= 6`
  enumeration.  Children fed: `P5-RANK7-CASE-EXHAUSTION/GF2`,
  `P5-GENERALIZED-THETA-ONLY/GF2`, `P5-RLE6-EXHAUSTIVE-INFEASIBILITY/GF2`.
- **Realization rigidity, GF(2)** (`P5-PROJECTIVE-REALIZATION-RIGIDITY/GF2`):
  a complete projective chart cover over GF(2) (pivot patterns enumerated,
  no nonvanishing assumption left unchecked), classification of every
  surviving realization modulo the enumerated residual action using
  `encode_realization_equations` / `encode_residual_equivalence` and their
  independent verifiers, with orbit witnesses.
- **Scalar compatibility, GF(2)** (`P5-SCALAR-UNIQUENESS-ALL-REALIZATIONS/GF2`):
  the exact Brent-scalar system solved on every surviving realization/residual
  orbit via `encode_brent_scalar_compatibility`; over GF(2) the gauge-torus
  condition `(K*)^7` is triviality-checked and the solution-space structure
  per orbit recorded.
- **Assembly node** `P5-GLOBAL-STRASSEN-CLASSIFICATION/GF2`: the combined,
  independently re-verified statement modulo the full GF(2) isotropy
  equivalence — legitimate wording because the acting group is the
  exhaustively computed ambient stabilizer from the first step — every
  essential rank-7 decomposition lies in the enumerated orbit set
  (theta-only layer, rigid realizations, unique compatible scalars), and
  every essential `r <= 6` configuration is excluded, with a computed
  orbit/stabilizer table **reconciled against `finite_normal_form.py`**
  under the same isotropy action (a mismatch invalidates the assembly).
- **Value chain**: `P5-INTRINSIC-RANK7-LOWER-BOUND/GF2` (the certified
  `r <= 6` infeasibility) and the exact GF(2) rank-value statement
  `R_GF2(<2,2,2>) = 7` (lower certificate + the verified Strassen GF(2)
  upper witness), field-scoped in the claim text and forbidden to transport.
- **Tangent child** `RR-P5-TANGENT-STABILIZER-DECOMPOSITION`: the
  originally scheduled full-ambient action on one Phase-1 **recomputed**
  GF(2) Jacobian kernel is false: an exact target-fixing mover sends the fixed
  Strassen presentation to a different presentation and transports
  `K_X` isomorphically to `K_{gX}`, while its first transported basis vector
  fails rows 32, 35, 44, and 47 of `J_X`.  Thus the broad row and its
  `/GF2-RECOMPUTED-KERNEL` formulation terminate `THM-NEG`.  The corrected
  restricted child
  `RR-P5-TANGENT-STABILIZER-DECOMPOSITION/GF2-PRESENTATION-STABILIZER-KERNEL`
  uses the exact order-36 unordered-presentation stabilizer `H`, which really
  acts on the fixed 23-dimensional `K_X`; its representation law, fixed
  spaces, common invariant, and Burnside count are certified `THM`.  All
  tangent data are recomputed over GF(2), never imported from rational
  figures; `RR-P0-DEFORMATION-TO-MODULI` remains OPEN.
- **Intrinsic-completeness child** `RR-FOUNDATION-INVARIANT-COMPLETENESS/GF2`:
  check, on the exhausted classification output, the separation behavior of
  the declared intrinsic tuple (factor-matroid triple, stabilizer data;
  oriented data is ordered-field-only and is marked not-applicable over
  GF(2)).  Certified separation or exhibited collision.  Parent OPEN.
- `k33_reconstruction.py`: the unlabeled-reconstruction discharge (THM:
  canonical rule with equivariance proof over all enumerated simultaneous
  automorphisms and legal factor permutations, plus a rejected mutation
  fixture; or THM-NEG with an exact automorphism/crossing obstruction).
  Closes `RR-P2-UNLABELED-K33-RECONSTRUCTION` either way.

Gates for Track A:

- Every killed enumeration branch ships a certificate the independent
  verifier accepts without rerunning the search; branch totals reconcile
  with the declared enumeration.
- Brent compatibility is re-verified for every surviving realization, not
  sampled.
- Every closure states `GF(2)` in its context tuple and its claim id;
  GF(2)-scoped results are wording-checked never to rationalize.

### Track B — rational-side gates and corpus assemblies

Mandatory attempts with logged certificates; parents remain OPEN unless a
gate actually clears.

- `q_classification_attempts.py`:
  1. **Realization-rigidity gate over Q**: chart-cover harness driven by
     `encode_residual_equivalence` on the computed surviving realizations
     from declared starts; every orbit witness is verified; uncovered charts
     are ledger entries.  Feeds, never closes by itself,
     `P5-PROJECTIVE-REALIZATION-RIGIDITY`.
  2. **Scalar-uniqueness gate over Q**: exact solves on surviving
     realizations; the `(K*)^7` essential-locus check explicitly enforced;
     every zero-weight return is recorded as defecting that realization.
  3. **Substitution restricted claims (F-13)**: typed universal-elimination
     attempts on declared subdomains via `substitution_checker.py`; a
     claimed restricted elimination theorem requires the full
     zero/nonzero case split inside its declared subdomain, verified
     case-by-case.
  4. **Signed-Gram descent decision (F-13)**: `RR-P0-SIGNED-GRAM-DESCENT`
     is decided at declared loci: either an action-stable coefficient/lift
     locus is exhibited with generatorwise descent certificates (THM at that
     locus), or an exact same-locus, same-orbit counterexample is shipped
     (THM-NEG at that locus).  Loci examined are ledgered.
  5. **Exact-Q tangent completion attempt (F-13)**: remaining corpus entries
     receive certified-modular + minor-witness attempts toward exact rational
     tangent ranks within declared caps; each outcome updates
     `RR-P6-REMAINING-EXACT-Q-TANGENTS` child slices.
  6. **Structured U3 ISD+lift attempt (F-13)**: a resource-capped execution
     of the plan-1 closeout front: ISD over class-restricted column sets
     (kernel dim 90,396) feeding the mandatory signed lift gate; outcome is
     EXP with a recorded work-factor/coverage frontier; any candidate hit
     requires the lift gate to pass before any claim.
- `n3_cross_corpus.py`: typed EXP cross-corpus claims — per-scheme
  preregistered theta-layer predicates (seven-slot restriction records,
  restriction/minor/direct-summand tests) in one comparison table with exact
  coverage, answering the audit's gate question *for the declared corpus*;
  every pairwise rational equivalence/separation attempt executed and logged
  (witness verified coefficientwise, or inconclusive with exact stopping
  point; GF(2) sieve output never counts as rational evidence).
- `n3_degeneration_probe.py`: the plan-4 degeneration machinery applied to
  the corpus for the first time: declared bounded Laurent-family shapes per
  scheme; every hit ships a typed orbit-degeneration or border-decomposition
  certificate; zero-hit outcomes are exact zero-within-declared-bounds.
- `p5_phase6_checks.py`.

Gates for Track B:

- K33: the discharged direction (THM or THM-NEG) appears in the claim text;
  fixture agreement never closes the row.
- Corpus EXP claims name the four-scheme scope; `block-26` remains excluded;
  timeouts are labeled.
- Degeneration certificates reject wrong targets, uncancelled poles, wrong
  leading orders, and singular generic action maps.
- Every Track-B attempt writes to its row's ledger; a row with no ledger
  entry fails the phase audit (this is the machinery enforcing F-13).

### Registry effect

Track A closes its declared GF(2) children (or records their exact
inconclusive ledgers); the parents, including
`P5-GLOBAL-STRASSEN-CLASSIFICATION` (rational), remain OPEN with the GF(2)
assembly cited as their completed field child.  Track B parents remain OPEN
unless a listed gate clears.

### Research boundary

No GF(2) classification result transports across fields (the
`strassen_classification.md` ledger's no-descent analysis stands); no
four-scheme table is a landscape claim; no bounded probe is a neighborhood
theorem; no attempt log is an equivalence certificate.

## 12. Phase 7 — Registration of dropped threads and integration **[ENG]**

Rectifies **F-8** and **F-12**, and closes out.

### Deliverables

- Registration-grade rows (exact completion evidence; no execution
  obligation): `RR-P5-QUANTUM-FUNCTIONALS`, `RR-P5-DVC-KL-STRATA`,
  `RR-P5-MODULE-LIFTS`, `RR-P7-Z4-HULL` (carried with its formulation and a
  signed deferral-of-execution), `RR-P7-EXACT-LASSERRE-BOUND` (formulation
  reinforced by the exact-certificate gate; execution deferred with
  rationale).
- `registry_taxonomy.json` final reconciliation; `research-registry.md`
  updated with closures and ledgers; `verify_all.py` plan-5 manifest;
  `implementation_status.json` final update; `p5_phase7_checks.py`.

### Gates

- Global row-coverage audit passes repository-wide: every OPEN row has
  discharged children, ledgers, or signed deferrals (F-12).
- Every plan-1/2/3/4 thread is a live row, a closed row, or a signed
  retirement (F-9); `historical_threads.json` has zero dangling entries.
- Every review id cited in plan documents resolves in `reviews/reviews.json`
  (R3-M6); `P5-R1`, `P5-R2`, `P5-R3` findings are dispositioned in §2 and
  their closure is checked here.
- Full suite deterministic in both modes; fixtures/hashes unchanged except
  through reviewed updates.
- Two independent final reviews close every plan-5 finding ID and both
  review ledgers (`P5-R1`, `P5-R2`).

### Definitions

Final completion of this plan means: every ENG id passes; every attempt row
ends in one of its three legal terminal states with its ledger; Track A
delivers the GF(2) assembly or complete inconclusive ledgers; and no
OPEN row is unassigned.  Maximal rational endpoints remain visibly OPEN
except precisely the children this plan closes.  Full classification over
Q is explicitly not claimed.

## 13. Complete registry disposition table

Review-mandated (R2-3): every live OPEN row, with its disposition under this
plan.  This table is the human rendering of `registry_taxonomy.json`; the
validator compares the two.

| row | disposition |
|---|---|
| `RR-P0-SIGNED-GRAM-DESCENT` | decided at declared loci in Phase 6-B (THM or THM-NEG per locus) |
| `RR-P0-CENSUS-VALID` | slice children in Phase 4 (w≤4 exact; w5–6 capped; w7 OPEN) |
| `RR-P0-CENSUS-MODULI` | deferral: depends on full stabilizer + quotient construction; reviewed rationale |
| `RR-P0-KNOT-BRIDGE` | restructured chain; `/V1` constructor rows in Phase 5-A |
| `RR-P0-RATIONAL-NORMAL-FORM` | deferral: requires genuinely new rational algorithms; finite-field sieve rows stay scrupulously scoped |
| `RR-P0-DEFORMATION-TO-MODULI` | precondition: exact GF(2) tangent recomputation in Phase 1 (deliverable 7); child `RR-P5-TANGENT-STABILIZER-DECOMPOSITION` on the recomputed module in Track A; parent OPEN |
| `RR-P2-UNLABELED-K33-RECONSTRUCTION` | discharged THM or THM-NEG in Phase 6-A |
| `P5-RANK7-CASE-EXHAUSTION` | child `/GF2` in Track A; parent OPEN |
| `P5-GENERALIZED-THETA-ONLY` | child `/GF2` in Track A; parent OPEN |
| `P5-PROJECTIVE-REALIZATION-RIGIDITY` | child `/GF2` in Track A; Q gate attempted in Track B; parent OPEN |
| `P5-SCALAR-UNIQUENESS-ALL-REALIZATIONS` | child `/GF2` in Track A; Q gate attempted in Track B; parent OPEN |
| `P5-RLE6-EXHAUSTIVE-INFEASIBILITY` | child `/GF2` in Track A; parent OPEN |
| `P5-UNIVERSAL-SUBSTITUTION-ELIMINATION` | restricted typed claims in Track B; parent OPEN |
| `P5-INTRINSIC-RANK7-LOWER-BOUND` | child `/GF2` in Track A; parent OPEN |
| `P5-SUPPORT-CAP2-EXACT-VALUE` | chart child `/U2-GF2-CHART` via Phase 4; field value via Track A value chain; parent scoping enforced |
| `P5-GLOBAL-STRASSEN-CLASSIFICATION` | child `/GF2` assembled in Track A; parent (rational) OPEN |
| `RR-P4-PROP-KERNEL-COMPLETENESS` | finite parent instance discharged in Phase 3; general row OPEN |
| `RR-P4-COHERENCE` | child `RR-P5-FINITE-PRESENTATION-COHERENCE` registered against the Phase-3 presentation (capped attempt); parent OPEN |
| `RR-P4-BOUNDED-LOCAL-GENERATION` | child `/U2-GF2` closed in Phase 3; general row OPEN |
| `RR-P4-MINIMAL-HIGHER-RESOLUTION` | finite parent instance cited; row OPEN |
| `RR-P4-USEFUL-DEGENERATIONS` | corpus candidates probed in Track B; row OPEN absent ranked consequence |
| `RR-P4-REIDEMEISTER` | chain-dependent; OPEN |
| `RR-P6-RANK23-LANDSCAPE` | deferral: exhaustive parameterization beyond current instruments |
| `RR-P6-RATIONAL-PAIRWISE-RELATIONS` | attempt-log child in Track B; parent OPEN |
| `RR-P6-COMPLETE-DEGENERATION-NEIGHBORHOOD` | bounded-probe child in Track B; parent OPEN |
| `RR-P6-REMAINING-EXACT-Q-TANGENTS` | capped-attempt children per corpus scheme in Track B |
| `RR-P7-ANALYTICAL-WEIGHT6-EXCLUSION` | certified-enumeration child in Phase 4; analytic parent OPEN |
| `RR-P7-COMPLETE-DUAL-SHELLS` | enumerator-typed in Phase 5-B; orbit-compression capped attempt registered; parent OPEN |
| `RR-P7-EXACT-LASSERRE-BOUND` | registration with exact-certificate gate; execution deferred (reviewed rationale) |
| `RR-P7-NEW-SUBSTITUTION-LOWER-BOUND` | via substitution restricted claims; OPEN |
| `RR-P7-SYNDROME-TOWER-CENSUS` | level-slice children in Phase 4 |
| `RR-P7-TOWER-ASYMPTOTICS` | deferral: requires infinite-level generating functions |
| `RR-P7-SIGNED-INTEGRAL-KERNELS` | child `/FIXED-PRESENTATION` attempted via the Phase-3 signed-lift chain (lift → integer-zero verification → saturated kernel + torsion, capped); partial liftability registers an unsigned-integer experiment only; parent OPEN |
| `RR-P7-Z4-HULL` | formulation-grade registration + signed deferral |
| `RR-FOUNDATION-BOUNDED-SUPPORT` | deferral: no current instrument |
| `RR-FOUNDATION-GENERAL-LIFTING` | corpus lift-status child via Track B; general row OPEN |
| `RR-FOUNDATION-INVARIANT-COMPLETENESS` | child `/GF2` in Track A on exhausted output; parent OPEN |
| `RR-FOUNDATION-TK` | formulation retained; finite-universe `Aut^⊗(ε)` capped attempt registered; parent OPEN |
| `RR-FOUNDATION-FULL-STABILIZER` | original 2,592-scoped child `/GF2-AMBIENT-POINT` terminates THM-NEG; corrected `/GF2-FAITHFUL-ACTION` certifies the 1,296 distinct typed target-fixing maps, orbit 36, stabilizer 36; group-scheme/algebraic-closure/rational parent OPEN |
| `RR-FOUNDATION-RELATION-BRIDGES` | child `/U2-GF2` closed in Phase 3 (F-10); parent OPEN |
| `RR-P3-GENERAL-FINITE-NORMAL-FORM` | children `GF(2^k)/n=2` registered with capped attempts; parent OPEN |
| `RR-FOUNDATION-QUOTIENT-STACK` | deferral: requires stack machinery |
| `RR-FOUNDATION-VALUATED-MATROIDS` | deferral: border-rank valuation layer unbuilt |
| `RR-P5-EXACT-WORD-DISTANCE-DSTAR` (R3-M5) | certified upper bound ≤ 11 (`u_dstar_witness.pkl`); exact minimum OPEN |
| `RR-P5-TANGENT-STABILIZER-DECOMPOSITION` | broad full-ambient-on-one-kernel row and `/GF2-RECOMPUTED-KERNEL` terminate THM-NEG by an exact mover; corrected `/GF2-PRESENTATION-STABILIZER-KERNEL` certifies the order-36 H action on the recomputed 23-dimensional kernel; parent `RR-P0-DEFORMATION-TO-MODULI` OPEN |
| other new rows (`RR-P5-*` and per-slice/per-locus children) | as created by Phases 0–6; each carries the standard exact completion evidence |

## 14. Findings → phase traceability

| finding | phases | completion disposition |
|---|---|---|
| **F-1** knot bridge parked all-or-nothing | 0, 5A | v1 correspondence THM, v1 falsification, or inconclusive ledger; maximal Reidemeister endpoint OPEN |
| **F-2** Greene/Tutte/Tait silently dropped | 0, 5B | enumerator-typed Greene slices closed; Tait forced to planar-graphic THM, certified-minor THM-NEG, or ledger |
| **F-3** symmetry never applied to move data | 1, 6-A | orbit/fixed-point tables for all four modules; GF(2) tangent module recomputed exactly and its stabilizer datum computed in Track A; modular honesty enforced |
| **F-4** census missing syndrome composition | 4 | exact solved slices with Burnside accounting; coverage ledger; tower hook at solved levels |
| **F-5** transition presentation unclaimed | 3 | groupoid presentation THM with faithfulness clause and cost cocycle; non-claims bound in |
| **F-6** PROP signature gaps | 2 | hubs + invertible distribution; v2 soundness THM; R1-analog expressibility restored without topology |
| **F-7** finite classification left as instruments | 6 | K33 discharge-or-refute; corpus comparison claims; degeneration machinery applied to the corpus; attempt logs |
| **F-8** dropped applications unregistered | 7 | formulation-grade rows; no silent drops |
| **F-9** maximal-endpoint registry shape | 0, 7 | restricted-instance rule + global audit make the failure mode unrepresentable |
| **F-10** relation bridges uncomposed | 3 | typed implications and counterexamples on the fixed presentation; `/U2-GF2` child closed |
| **F-11** GF(2) chain half-assembled | 6-A | full four-obligation chain + value chain with per-realization Brent gates; assembly reconciled with the finite normal form |
| **F-12** enforcement gap | 0, 7 | validator-level global row-coverage audit; complete disposition table (§13) |
| **F-13** instrumented rows untouched | 3, 4, 6, 7 | each row assigned a phased attempt/child or signed deferral |

## 15. Explicit non-goals and honest scope

Full gadget classification over `Q` is not reached by this plan: the
canonical sparse-chart theorem and rational normal form, Conjecture TK and
the rational full stabilizer, general-field PROP completeness/coherence,
minimal/universal higher resolutions, the class-level Reidemeister
correspondence, global realization rigidity and scalar uniqueness over Q,
the rational intrinsic `r <= 6` exclusion, complete dual shells and full
weight enumerators, complete degeneration neighborhoods, the rank-23
landscape, censuses of moduli, and tower asymptotics remain **OPEN** at
maximal scope.  The plan's content is that the **field-scoped GF(2)**
classification is assembled as a complete certified object (or its exact
obstruction ledger is recorded); every other maximal question is advanced
through its strongest dischargeable restricted instance with mandatory
attempt logs; and composition of available machinery is a reviewed,
validator-enforced deliverable class — never again an afterthought.
