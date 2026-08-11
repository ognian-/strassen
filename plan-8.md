# Plan 8 — Fixed-corner residual discovery and steering

> **Status.** This is the first implementation plan extracted from
> `plan-8-seed.md`.  It does not attempt to implement the whole occurrence
> atlas.  It takes the strict fixed-corner sublane P8-J.0 from compiler facts
> through exact completion and rational replay, then stops with enough measured
> evidence to choose the next implementation plan.
>
> **Relationship to Plan 7.** Plan 8 does not supersede `plan-7.md`, reopen its
> production gate, or reinterpret an unfinished Plan-7 interval.  It reuses the
> canonical cap-two dictionary, target action, exact search services, fixtures,
> and candidate gates already present in the repository.  Its mathematical
> domain is a much narrower theorem-driven subatlas that Plan 7 did not single
> out as a root family.
>
> **Claim discipline.** `verified` below means reconstructed from literal
> supports or factors and checked independently.  A campaign value copied from
> `plan-8-seed.md` is only an acceptance target until the new compiler derives
> it.  Resource exhaustion, an unfinished interval, and a solver returning no
> witness are `unknown`, never exclusions.
>
> **Implementation outcome (2026-08-11).** Phases 0--2 derived a stronger
> terminal result than the planned pilots.  For each of the 45 low residual
> seeds, each of its two junk cells is reachable by flexible margin cover-one
> columns only from that seed's two already-matched endpoint goals.  Therefore
> every one of the 7,633 J.0 roots has six odd boundary cells and zero boundary
> cells reachable from its thirteen unmatched-goal domains.  J.0 is exactly
> empty at compiler time.  Phase 3 was retained only as independently checked
> generic, multi-junk-mask solver infrastructure; real-root DP and Phase-4
> pilots were waived as scientifically vacuous.  Phase 5 selects
> nonlinear-margin boundary completion as the next lane.  The prospective
> pilot schemas, Plan-7 backend comparison, ten-command campaign surface, and
> pilot cost dossier below are therefore superseded for this completed branch;
> they are not silently claimed as implemented.  The executable status is in
> `u3_plan8.py` and `u3_plan8.md`.

---

## 1. Objective and stopping point

Plan 8 will turn one sharply bounded implication from the seed into an
executable discovery lane:

```text
fixed exact Strassen corner
  -> one residual three-matching
  -> three forced low-curvature seed boxes
  -> an exact open junk boundary
  -> thirteen flexible one-goal choices
  -> GF(2) completion
  -> deterministic integral lift
  -> 729 Brent equations.
```

The chosen family is valuable because coefficient solving disappears after
support completion.  The seven anchor terms have known exact factors, the
three residual seed boxes have disjoint all-one sections, and every remaining
box is flexible.  Consequently every GF(2)-valid support completion in this
family has the explicit integral lift proved in `plan-8-seed.md` §25.4.

The purpose of this first plan is not necessarily to exhaust all such
completions.  It is to answer, with exact records:

1. what the complete fixed-corner root and boundary population looks like;
2. which structural features actually control exact completion cost;
3. whether the specialized boundary formulation materially outperforms the
   reused general Plan-7 machinery;
4. whether a real root produces a verified 23-term presentation;
5. whether complete J.0 enumeration is affordable; and
6. whether the next plan should exhaust J.0, improve its backend, classify a
   hit, or widen to transformed block roots and zero-boundary junctions.

Plan 8 ends when it emits a replayable steering dossier and selects exactly
one of those next directions.  It does not continue automatically into the
selected direction.

### 1.1 Final acceptance contract

The plan is complete only after all of the following exist.

- A generic deterministic flexible-lift adapter has turned the current
  all-flexible dirty fixture into a positive 729-equation regression.
- The fixed anchor, spatial split, residual graph, all 7,633 raw J.0 roots,
  and every root's literal boundary problem have been rebuilt from the
  dictionary.
- The complete cheap structural census has run over all 7,633 roots.
- A specialized exact completion backend has passed independent controls.  A
  comparison with the reused general backend is required only if a real root
  survives the compiler and reaches completion search.
- At least one actual J.0 root has reached a terminal outcome: either a
  verified support and integral lift, or an exact completed zero-solution
  interval for that root.  A resource frontier alone does not satisfy this
  integration gate.
- If any real root survives the complete cheap census, bounded pilots sample
  every predeclared coarse structural cost stratum or preserve exact
  first-unvisited frontiers.  A literal all-root compiler exclusion waives
  this conditional search work.
- A steering report binds the evidence actually produced: complete raw-root
  coverage and the exact scoped negative in the compiler-exclusion outcome;
  otherwise operation counts, resources, prediction error, and hits from the
  executed search campaign.  It recommends one next branch.

A verified hit may end the search portion early because it already answers
the main steering question.  In that case the remaining pilot-coverage
requirement is waived; all compiler, lift, and independent-candidate gates
still apply, and the steering report records exactly which pilot work was not
run.  A compiler-level certificate rejecting all 7,633 roots likewise waives
real-root backend pilots and proceeds directly to the exact-miss branch in
§9.  A checked counterexample to the fixed-anchor or reduced-boundary premise
instead ends the downstream phases with the repair recommendation.  It does
not count as a successful search implementation, but it is enough to prevent
a series of plans from being built on a false premise.

---

## 2. Frozen mathematical domain

### 2.1 Anchor and residual target

Fix the coordinate corner

$$
c_0=((0,1),(0,1),(0,1))
$$

and the exact embedded seven-term Strassen presentation used by
`plan6_fixtures.block26_u3_fixture()`.  The implementation must extract its
supports and coefficients from the fixture construction; a hard-coded list of
global column ordinals is not a proof.

The anchor must independently satisfy all of the following.

- Its seven boxes are pure: their complete expansions lie in the 64-cell
  physical corner.
- Their exact coefficient sum is the embedded $M_2$ target on the eight
  corner goals.
- Their coefficient sum is zero on every exterior cell.
- The factors are nonzero and pass the literal integer Brent equations for
  the restricted target.
- Its support stabilizer and its coefficient-point stabilizer are recorded as
  different objects.  Neither is inferred from the order-48 corner
  stabilizer.

Removing the eight corner goals leaves nineteen exterior goals.  Plan 8 owns
only the following weight-23 branch:

$$
(r,q,z,s_{\rm res},u_{\rm res})=(23,0,0,3,13).
\tag{2.1}
$$

Thus each root selects three pairwise vertex-disjoint distance-one edges of
the residual goal graph, takes the unique curvature-one seed above each edge,
and assigns one flexible margin cover-one column to each of the thirteen
unmatched goals.

### 2.2 Exact root population

The compiler must derive, rather than trust, the following finite model.

- The residual graph is $K_{19}$.
- It contains 45 distance-one edges, 78 distance-two edges, and 48
  distance-three edges.
- Every distance-one edge has nine seed columns, exactly one of which has
  local rectangle codimension one.
- The J.0 seed is that unique curvature-one column; the other eight seed
  choices are outside this plan.
- There are exactly 7,633 vertex-disjoint three-matchings using only the 45
  distance-one edges.
- The three chosen seed boxes are margin boxes, are pairwise disjoint as full
  physical boxes, and are disjoint from the complete anchor corner.

The 7,633 raw matchings are the required coverage base.  They are small
enough that Plan 8 does not depend on a symmetry quotient for completeness.
An optional quotient may be reported only after transport of the complete
decorated object

```text
(corner, exact anchor point, matching, seed boxes, boundary, domains)
```

has been verified.  A count under the order-48 corner stabilizer or the
order-12 support stabilizer cannot replace the raw-root manifest.

### 2.3 The boundary-completion problem

For one root $R$, let $B_R$ be the XOR of the three seeds' junk masks.  Each
of the thirteen unmatched goals $g$ has a typed domain $D_g$ of flexible,
margin, one-goal columns.  The full GF(2) completion equation is

$$
\bigoplus_g m(c_g)=
\Phi_3\oplus m(W_{\rm anchor})\oplus
\bigoplus_{s\in R}m(s),
\qquad c_g\in D_g.
\tag{2.2}
$$

The compiler is expected to prove a stronger literal reduction.  For every
unmatched residual goal, its 25 choices should split as

| profile | choices | junk cells per choice |
|---|---:|---:|
| `111` | 1 | 0 |
| `112` | 8 | 1 |
| `121` | 8 | 1 |
| `211` | 8 | 1 |

After the goal coordinates are discharged, (2.2) should therefore become the
multiple-choice parity problem

$$
\boxed{
  \text{choose one }j_g\in\{0\}\cup J_g\text{ for every unmatched }g,
  \qquad \bigoplus_g e_{j_g}=B_R,
}
\tag{2.3}
$$

where $|J_g|=24$ and $e_0=0$.  The implementation must derive this from full
729-bit masks and compare (2.3) with (2.2) for every root.  Until that gate
passes, the solver must use the full masks and no parity-boundary
simplification has claim authority.

### 2.4 What a result means

| outcome | permitted claim |
|---|---|
| support completion plus independent flexible lift and Brent replay | verified integral/rational 23-term presentation in the fixed-anchor J.0 family |
| exact completion of one root with count zero | that one decorated raw root has no J.0 completion |
| exact completion of a bound raw-root interval | no J.0 completion in precisely that interval and configuration digest |
| exact completion of all 7,633 roots | complete miss for the fixed anchor, unique-low-seed, all-margin flexible J.0 family |
| bounded pilot with no hit | cost/density evidence only; unvisited states remain unknown |
| compiler contradiction applying to every root | scoped family exclusion only after the independent root and mask checker replays its coverage |

No result in this plan excludes other corners, other rational anchor points,
the eight higher-curvature seeds, nonlinear margin terms, junction terms,
leaking anchors, dirty support charts, or unrestricted rank-23
decompositions.  Even a complete J.0 miss is not a tensor-rank lower bound.

---

## 3. Reuse boundary and new ownership

Plan 8 must adapt existing services rather than fork them.

| existing source | Plan-8 use | forbidden reinterpretation |
|---|---|---|
| `u3_compiler.py` | canonical columns, full expansion masks, profiles, goal/junk cells, local rectangle codimension | profile totals or cached rows are not substitutes for root-local masks |
| `u3_symmetry.py`, `u3_moves.py` | goals, target action, corner transport, optional decorated stabilizers | no quotient by a group that fixes less than the serialized object |
| `plan6_fixtures.py` | exact block-26 presentation and embedded Strassen anchor | block-26 is a positive anchor control, not a 23-term J.0 hit |
| `u3_phase1.py` | canonical keys, stabilizer conventions, deterministic interval patterns | its four-matching orbit totals do not count the residual three-matchings |
| `u3_branch.py`, `u3_live.py`, `u3_live_search.py`, `u3_completion.py` | independent general completion backend, active-domain checks, cursors, and mask replay | generic DFS performance does not define the specialized domain |
| `u3_results.py`, `u3_lift.py`, `brent.py` | candidate envelope, factor reconstruction, and independent 729-equation checking | an export hash or solver status never replaces the literal equations |

The preferred new ownership split is:

- `u3_flexible_lift.py`: known-core/flexible projection and deterministic
  factor reconstruction;
- `plan8_records.py`: versioned manifests, roots, boundary problems, work
  intervals, certificates, and steering records;
- `u3_anchor.py`: corner classification, anchor verification, residual graph,
  and root/boundary compilation;
- `u3_anchor_completion.py`: specialized exact solver and resumable frontier;
- `u3_plan8.py`: command-line coordinator that is not imported by checkers;
- `test_plan8_flexible_lift.py`, `test_plan8_anchor.py`,
  `test_plan8_completion.py`, and `test_plan8_campaign.py`: independent and
  mutation controls.

Names may change to fit repository conventions, but these proof boundaries
must remain.  In particular, the independent checker may import canonical
dictionary primitives, but not the producer's compiled boundary equation or
DP table.

Every stabilizer record has an authority status such as `verified_exact`,
`not_computed_not_used`, or `unknown`.  Because raw-root coverage is primary,
Plan 8 may leave a coefficient-point stabilizer uncomputed; it may not use an
uncomputed group to reduce work.

---

## 4. Phase 0 — Freeze contracts, resources, and controls

### 4.1 Versioned records

The prospective search path originally called for canonical serialization and
stable digests for:

1. `Plan8Manifest`;
2. `FlexibleLiftRequest` and `FlexibleLiftCertificate`;
3. `CornerSplitCertificate` and `AnchorCertificate`;
4. `AnchoredRootRecord`;
5. `BoundaryProblemRecord`;
6. `BoundarySolveInterval` and `BoundaryFrontier`;
7. `CandidateCertificate` or `ScopedZeroCertificate`; and
8. `Plan8SteeringReport`.

Every record binds the target, field, coordinate convention, dictionary and
compiler digests, anchor identity, raw-root key, mode, enabled exact rules,
ordering policy, resource envelope, interval, and proof scope.  Inputs are
validated before canonicalization.  Unknown fields are rejected by versioned
decoders unless a later schema explicitly defines their handling.

**Executed-path override.** The Phase-2 theorem fires before boundary search,
so no solve interval, resume campaign, candidate, or scoped-zero algebraic
certificate is produced.  Implementing empty schemas and decoders for those
nonexistent objects would add no checking power.  The completed path instead
uses four literal objects: the manifest, the directly replayable
`FlexibleLiftResult`, compiler-derived anchor/root reports, and the steering
record.  Root claims are rebuilt from edge ordinals; an independent matching
enumerator recompiles all 7,633 literal boundary masks; flexible results bind
their requested support and known coefficient point.  This compact contract
supersedes the standalone serialized-schema requirement for items 2--7; their
executed mathematical payloads remain present as typed objects.  A later plan
must introduce the deferred interval/campaign formats before it launches that
search path.

### 4.2 Resource envelope

Freeze the following initial campaign ceiling before completion outcomes are
examined:

| resource | ceiling |
|---|---:|
| aggregate CPU time | 64 hours |
| parallel workers | 8 |
| peak RSS per worker | 16 GiB |
| persistent campaign output | 20 GiB |
| one atomic work unit | 2 wall-clock hours |
| whole campaign | 7 wall-clock days |

These numbers are planning ceilings, not an allocation and not a definition
of a mathematical interval.  An exceeded cap emits an exact first-unvisited
frontier.  Raising a ceiling requires a new manifest and belongs to a later
decision; it must not silently change the proof scope of an old record.

The structural census is complete and uncapped by a root sample, although it
still obeys the hard memory and campaign ceilings.  Only if that census leaves
surviving roots, freeze a `PilotManifest` before inspecting completion
outcomes, containing:

- at most 192 primary roots chosen by the deterministic stratification rule
  in §8.2;
- at most 32 roots for independent full-mask/backend comparison;
- a default limit of 2,000,000 specialized state transitions per pilot root;
- a default limit of 2,000,000 general-backend node expansions per audited
  root; and
- one named vertical-slice root with a limit of 20,000,000 specialized state
  transitions.

The manifest may lower these defaults to fit the frozen aggregate ceiling.
It may increase none of them after solver outcomes are known.  In the realized
compiler-exclusion branch no pilot manifest exists or is needed.

### 4.3 Frozen controls

The following controls precede real-root search.

- Rebuild the canonical 91,125-column dictionary and 729-cell target.
- Replay `block26_u3_fixture()` and independently restrict its exact factors
  to the base corner.
- Replay the naive-27 clean positive candidate gate.
- Preserve a genuinely nonlinear dirty fixture as `export/unknown`.
- Bind the current `DIRTY_EXPORT_FIXTURE` contents and its pre-Plan-8
  `export_only` status before changing the expected result in Phase 1.
- Freeze deterministic small boundary instances with brute-force-answerable
  domains, including positive, zero-solution, duplicate-label, and parity
  mutation cases.

### Phase-0 exit gate

- Every record used by the executed path validates its literal mathematical
  payload; deferred interval/campaign schemas are not an exit requirement
  unless the compiler exposes a root that needs them.
- Resource limits and exact frontier semantics appear in the manifest.
- Existing Plan-7 records still replay unchanged.
- No real J.0 completion has run.

---

## 5. Phase 1 — Install flexible absorption and the anchor substrate

### 5.1 Deterministic flexible lift

Implement the exact known-core absorption adapter required by
`plan-8-seed.md` §§7.4--7.5 and Core Wave A.1.

For a support word $W=N\sqcup F$, the request contains exact factor data for
every known nonlinear term in $N$.  The adapter must:

1. rebuild every full box and tagged occurrence;
2. verify that every term in $F$ has profile `111`, `112`, `121`, or `211`;
3. evaluate the known terms coefficientwise;
4. compute the exact residual $r_p$ and flexible multiplicity $f_p$ at all
   729 cells;
5. enforce

   | $f_p$ | exact rational condition |
   |---:|---|
   | 0 | $r_p=0$ |
   | 1 | $r_p\ne0$ |
   | at least 2 | no condition |

6. choose a deterministic nonzero rational decomposition of each admissible
   $r_p$ among its $f_p$ flexible occurrences;
7. factor each flexible occurrence table back into its three factor vectors;
8. construct a `FlexibleLiftResult` carrying exact rational factor entries;
   the older sign-times-one-scalar `U3LiftCertificate` is reused only when its
   unit-magnitude locus actually contains the result; and
9. pass an independent exact-support and 729-equation Brent replay.

For $f_p\ge2$, one canonical assignment is to use $f_p-1$ values equal to
$1$ and the final value $r_p-(f_p-1)$ when that value is nonzero.  In the
exceptional case $r_p=f_p-1$, use $2,1,\ldots,1,-1$.  This rule is over
$\mathbb Q$; it must not be advertised as field-uniform.  The all-integral
$\{\pm1\}$ specialization may be used when the parity and magnitude
hypotheses of the anchored disjoint-seed theorem hold.

Convert `u3_search_check.py::DIRTY_EXPORT_FIXTURE` into a positive regression
with independently derived facts

$$
|W|=30,
\qquad q_{\rm goal}=1,
\qquad 27\times111+3\times112,
$$

and multiplicity histogram $\{1:26,2:2,3:1\}$.  Keep a separate fixture with
a `122`, `212`, `221`, or `222` term routed to the nonlinear export path.
This phase must not make all dirty exports look liftable.

### 5.2 Corner and anchor compiler

Build `corner_split_report(c0)` directly from factor supports and full box
masks.  It must derive:

| spatial class | columns | $N_0$ | $N_1$ | $N_2$ |
|---|---:|---:|---:|---:|
| pure | 1,000 | 552 | 384 | 64 |
| junction | 26,000 | 18,908 | 6,688 | 404 |
| margin | 64,125 | 52,981 | 10,613 | 531 |

It must also derive the nineteen residual goals, the goal-location split for
junction columns, and the fact that every margin goal hit is exterior.  The
spatial tag is stored independently of flexible/core class.

Build the `AnchorCertificate` from the actual block-26 factors.  In addition
to the conditions in §2.1, record:

- the eight corner goals and nineteen residual goals;
- literal support and coefficient data for all seven anchor terms;
- the corner, full target-action, corner-stabilizer, support-stabilizer, and
  coefficient-point-stabilizer records;
- the restriction and extension maps between $2\times2\times2$ and
  $3\times3\times3$ coordinates; and
- all 729 coefficients of the extended anchor sum.

The block-26 fixture then supplies a positive factorization control: append
the nineteen canonical exterior singleton terms and replay the exact target.
It remains a 26-term reference, not evidence about J.0 completion density.

### 5.3 Independent checks and mutations

The flexible-lift checker reconstructs literal equations from factor data;
the corner checker reconstructs spatial classes from coordinate supports.
Mutation tests must change, one at a time:

- a flexible/core tag;
- an occurrence-to-cell map;
- one residual value;
- a zero/nonzero factor entry;
- an anchor sign;
- a corner coordinate;
- a restriction-map entry; and
- a claimed stabilizer permutation.

Each mutation must pass the outer schema when structurally well formed and
fail the intended mathematical assertion.

### Phase-1 exit gate

- The old dirty fixture is a verified positive lift, while the nonlinear
  dirty control remains outside the adapter's authority.
- `corner_split_report(c0)` derives every table entry above.
- The fixed anchor and block-26 extension pass independent exact checks.
- No cached expected count or global column ordinal is accepted as the
  corresponding witness.

---

## 6. Phase 2 — Compile every anchored root and boundary

### 6.1 Residual graph and low seeds

Construct the residual goal graph from literal goal cells.  Label an edge by
its complete E/N difference mask, not only by its Hamming distance.  For each
edge, derive all seed columns from the dictionary, their profiles, rectangle
codimensions, full boxes, goal masks, junk masks, and spatial classes.

Rebuild the weighted $K_{19}$ identity

$$
45\times9+78\times1+48\times1=531
\tag{6.1}
$$

and separately identify the 45 unique curvature-one choices used by J.0.
Enumerate all vertex-disjoint three-matchings of those 45 edges in canonical
lexicographic order and derive the exact total 7,633 through a second
independent dynamic program or direct streaming enumerator.

### 6.2 Root and boundary records

For each raw root, store:

- its three edge keys and three literal seed-column keys;
- matched and unmatched residual goals;
- $(\delta_{26},q,z,s_{\rm res},u_{\rm res})=(3,0,0,3,13)$;
- full seed boxes and proof of pairwise and corner disjointness;
- the six-cell seed-junk boundary, or the literal size if a failed invariant
  changes it;
- all thirteen typed 25-column domains;
- the full 729-bit residual and reduced junk-boundary RHS;
- every variable-to-junk-label incidence;
- connected components of the variable/junk factor graph;
- the actual decorated-root stabilizer, used as telemetry unless transport is
  fully certified; and
- dictionary, anchor, ordering, and compiler digests.

The producer must assert distinct columns, but the checker derives
distinctness again from the selected support masks.

### 6.3 Prove the reduced problem literal

For every root, independently establish:

1. each unmatched goal has exactly 25 flexible margin choices;
2. those choices have the `1 + 8 + 8 + 8` profile split in §2.3;
3. the singleton choice has no junk and every other choice has exactly one
   junk cell;
4. choosing one column per domain satisfies every residual goal exactly once
   over GF(2);
5. matched and corner goals cannot be touched by a completion column;
6. no completion column meets the anchor corner;
7. the reduced boundary equation (2.3) is equivalent to the full 729-bit
   equation (2.2); and
8. any selected completion has 23 distinct boxes in the cap-two chart.

This is the phase that earns the specialized parity formulation.  If any
item fails, retain the full-mask boundary problem and record which proposed
simplification was false.

### 6.4 Complete cheap structural census

Without running the exponential completion backend, compute for every root:

- edge-orientation multiset and canonical boundary mask;
- degree of every boundary and nonboundary junk label in the thirteen
  domains;
- uncovered required boundary labels;
- factor-graph component-size multiset;
- variable and junk elimination-width estimates under fixed deterministic
  orders;
- number of immediately forced or forbidden options under degree-zero and
  degree-one parity propagation;
- remaining domain-size histogram after that propagation;
- rank of the unconstrained option-syndrome span, explicitly labelled as a
  necessary relaxation rather than an exact one-hot test;
- decorated stabilizer size; and
- canonical structural-signature digest.

An uncovered odd boundary label, an empty domain, or a failed relaxed-span
test is an exact root rejection only when accompanied by its literal witness.
Treewidth, rank, and component scores otherwise remain cost telemetry.

### Phase-2 exit gate

- Two enumerators agree on all 7,633 raw roots.
- Every root has a validated boundary record, or a typed compiler failure that
  blocks search rather than silently dropping it.
- The raw-root manifest is complete even if optional symmetry grouping fails.
- The full-mask and reduced equations agree for every root.
- The all-root structural census is frozen before real-root solver outcomes
  are opened.

---

## 7. Phase 3 — Exact boundary completion and candidate replay

### 7.1 Primary specialized backend

Implement an exact solver for (2.3), treating it as a multiple-choice parity
factor graph rather than iterating over $25^{13}$ assignments.  The first
backend should combine:

1. degree-zero/degree-one parity propagation;
2. exact-one-domain propagation;
3. decomposition into connected variable/junk components;
4. deterministic variable elimination or frontier DP inside each component;
5. convolution of component boundary signatures; and
6. arbitrary-precision solution counting with extraction of the
   lexicographically first witness.

The state key contains the exact parity on the active frontier and all
remaining exact-one obligations needed for equivalence.  Dominance is allowed
only for identical mathematical states.  A min-fill or similar order may be
used, but its tie-breaking and resulting order digest are frozen in the work
record.

Each completed root returns an exact number of support completions, not only a
Boolean.  If retaining all counts is more expensive than deciding existence,
the implementation may expose separate `count` and `first-hit` modes.  A zero
claim requires `count` mode or an equivalently complete exact decision
interval.

### 7.2 Intervals and resume semantics

The atomic mathematical interval is

```text
(raw root key, canonical prefix-assignment interval, solver configuration).
```

If a DP table or component exceeds its cap, split on the next canonical
domain assignment and serialize:

- completed prefix intervals;
- the exact current component and elimination position;
- canonical pending states or a reproducible reconstruction key;
- the first unvisited prefix; and
- partial counts that cannot be mistaken for complete counts.

Changing propagation, ordering, or state-key semantics changes the solver
configuration digest.  Old frontiers are not resumed under a new digest.

### 7.3 Independent backend

Adapt the existing Plan-7 active-domain/full-mask machinery to accept the
thirteen root-local domains and exact-one goal obligations.  This backend is
an independent audit path, not the expected production implementation.  On
the frozen audit roots it must compare:

- complete/unfinished status;
- first witness, when one exists;
- exact count whenever both backends finish counting;
- full 729-bit XOR of every compared witness; and
- exact interval coverage.

For tiny induced subproblems, compare both backends with literal Cartesian
brute force.  Add planted positive controls by selecting one option per
domain, deriving its boundary, and asking both solvers to reconstruct it.
Such a planted boundary validates the solver but is not an $M_3$ discovery.

### 7.4 Terminal candidate gate

For every claimed J.0 hit:

1. rebuild the seven anchor terms from their exact factors;
2. give the three disjoint low seeds their all-one rank-one sections;
3. verify the support word against all 729 GF(2) coordinates;
4. run `flexible_lift` on the thirteen selected flexible terms;
5. verify every factor has exactly the advertised nonzero support;
6. replay all 729 integer/rational Brent equations independently;
7. verify weight 23, distinct supports, cap-two admission, fixed-anchor scope,
   and root membership; and
8. compute canonical comparison keys against registered repository
   presentations without making novelty depend on an unavailable external
   corpus.

The deterministic theorem is the lift producer, not the lift checker.  The
checker rebuilds occurrence sums and factors from the certificate and must
not import the producer's residual table.

### Phase-3 exit gate

- Brute-force, planted, mutation, block-26 anchor, and nonlinear-delegation
  controls pass.
- The two exact backends agree on the frozen audit set wherever both finish.
- At least one actual J.0 raw root completes or the phase reports a blocking
  correctness failure; a mere timeout does not certify integration.
- Every emitted hit has passed the complete terminal gate.

---

## 8. Phase 4 — Bounded steering campaign

### 8.1 No outcome-driven sampling

The `PilotManifest` is built from the Phase-2 structural census before real
completion outcomes are inspected.  Solver timings from synthetic controls
may calibrate safe caps, but they may not select apparently promising real
roots.

All roots rejected by a Phase-2 exact certificate remain in the coverage
ledger.  The unresolved roots are stratified by the coarse feature vector

$$
(\text{edge orientations},
 \text{boundary-degree histogram},
 \text{component sizes},
 \text{propagated domain histogram},
 \text{width bin},
 \text{relaxed-rank defect},
 \text{decorated stabilizer size}).
\tag{8.1}
$$

Bins and tie-breaking are serialized before pilot execution.

### 8.2 Deterministic sample rule

First coarsen numeric coordinates using the predeclared bins

```text
0, 1, 2, 3-4, 5-8, 9-16, >16
```

while retaining the exact feature tuple in the census.  If this produces at
most 64 nonempty pilot strata, use them directly.  Otherwise order their
feature tuples lexicographically and partition that ordered list into 64
consecutive superstrata with root populations as balanced as possible.  The
manifest stores the complete exact-stratum-to-superstratum map; this merge is
performed without solver outcomes.

Choose the lexicographically first, middle, and last root of every final pilot
stratum, deduplicated.  This gives at most 192 primary roots and represents
every final stratum.  The independent 32-root audit set is selected
round-robin from the lexicographically first roots of those final strata.

Name the vertical-slice root before running the campaign.  Prefer the first
root in the median width bin whose propagation leaves a nonempty problem;
fall back deterministically to the first unresolved root.

### 8.3 Measurements

For every work unit record:

- exact roots and prefix intervals attempted and completed;
- propagation events by typed reason;
- component and frontier widths actually reached;
- specialized DP states, transitions, cache hits, and peak table entries;
- general-backend nodes and decoder calls on audit units;
- CPU, wall time, peak RSS, and persistent bytes;
- solution count or lower bound implied by completed subintervals;
- first exact frontier when unfinished;
- terminal gate time and result; and
- producer/checker digests.

Hold out at least one selected root per populated coarse width bin from the
initial cost fit.  Compare predicted and measured transitions on the holdout
set.  Report median, 90th percentile, and maximum underprediction factors;
wall-clock time alone is not the workload model.

### 8.4 Optional complete run inside the existing envelope

Plan 8 does not schedule a production enumeration.  It may nevertheless
finish all 7,633 roots if, before launching the omitted roots, the completed
pilots give a conservative deterministic projection satisfying all of:

- twice the projected aggregate cost is at most 32 CPU hours;
- projected peak RSS is at most 8 GiB per worker;
- projected persistent output is at most 10 GiB;
- no holdout cost was underpredicted by more than a factor of two; and
- the complete run fits the already frozen Plan-8 manifest without changing
  solver semantics.

This opportunistic completion is useful but not required.  If any condition
fails, stop at the pilot frontier and leave exhaustive J.0 coverage to the
next plan.

### Phase-4 exit gate

- Every selected pilot root has a completed result or an exact frontier.
- Every exact structural stratum appears in the coverage ledger and maps to a
  final pilot stratum; every final pilot stratum has a representative unless
  the campaign ended early on a verified hit.
- The independent audit set has no unexplained answer or coverage mismatch.
- The workload model has a held-out error report.
- No omitted root is described as searched or excluded.

---

## 9. Phase 5 — Steering dossier and forced next branch

Build one canonical `Plan8SteeringReport` containing:

1. the exact corner, anchor, residual-edge, root, and boundary checksums;
2. the full 7,633-root structural census and stratum population table;
3. exact compiler-level rejection counts with witness types;
4. pilot and optional-completion coverage intervals;
5. backend agreement, cost, memory, and prediction-error tables;
6. verified presentations and exact root-scoped zero results;
7. the conservative projected cost of completing unresolved J.0 roots;
8. the dominant remaining width or obstruction mechanism;
9. all invalidated records and rollback actions; and
10. exactly one primary recommendation for Plan 9.

For the realized exact-miss branch, items 4, 5, 7, and 9 are recorded as
`waived_by_compiler_theorem` or empty rather than populated with invented
campaign data.  The dossier additionally includes the independent literal
boundary digest and the root-local widening census: after adjoining nonlinear
margin cover-one choices to the flexible choices, every one of the 7,633 roots
can reach all six boundary cells, with 142--270 port incidences per root.

The recommendation follows this decision order.

1. **Verified 23-term hit:** stop discovery expansion.  Recommend a
   hit-audit/classification plan that binds novelty, orbit transport, exact
   tangent data, and nearby anchored solutions before widening the grammar.
2. **Exact all-root J.0 miss:** recommend the next anchored widening:
   first retain the same roots and admit nonlinear margin cover-one terms,
   which are the smallest compiled class that can touch the low-seed boundary;
   only then consider transformed block roots and fixed-zero-boundary junction
   atoms (P8-J.1).  Preserve the J.0 exclusion at its exact scope.
3. **No hit and no full miss, but conservative completion projection satisfies
   §8.4:** recommend an exhaustive J.0 production plan with frozen shards and
   independent coverage aggregation.
4. **J.0 remains viable but the projection fails because of DP width or
   memory:** recommend a backend plan targeted at the measured obstruction,
   such as a better elimination order, compiled decision diagram, component
   cache, or exact SAT/counting adapter.  Do not widen the mathematical class
   merely because its first backend was poor.
5. **The literal boundary compiler falsifies the expected J.0 reduction:**
   recommend repair of the anchor/root theorem or the smallest corrected
   domain.  Do not proceed to J.1 on an invalid foundation.

Corpus-derived leakage, native-U3 Markov generation, hub/Kronecker towers,
topological carriers, ribbon diagnostics, convex lower bounds, and general
nonlinear coefficient fibers are not fallback work inside Plan 8.  The report
may name them as later branches, but it cannot start them.

---

## 10. Certificate and checker contract

### 10.1 Positive certificates

A positive J.0 certificate contains:

- the manifest and raw-root key;
- literal anchor factors and their source fixture digest;
- three seed supports and all-one factor sections;
- thirteen flexible support choices;
- full 729-bit target, anchor, seed, flexible, and total masks;
- the complete flexible occurrence assignment;
- reconstructed factor vectors for all 23 terms;
- all term scalars and coordinate conventions; and
- exact Brent-checker output.

The independent checker rebuilds the dictionary columns and the target,
checks exact support before arithmetic, expands all factors coefficientwise,
and verifies all 729 equations.  Hashes authenticate serialized objects; they
do not replace those witnesses.

### 10.2 Negative and coverage certificates

The specialized finite solver's negative certificate is a completed exact
interval plus independently replayable DP/propagation records.  At minimum it
contains:

- the literal multiple-choice domains and boundary;
- every exact propagation deletion with its parity or exact-one premise;
- component decomposition and elimination order;
- complete state-table cardinalities and transition checksums;
- zero terminal count for the declared interval; and
- exact aggregation evidence when several intervals are united.

A root-level zero does not need a general algebraic Nullstellensatz
certificate because it is a finite support-completion claim.  It also cannot
exclude a nonlinear coefficient chart.  Later J.1/J.2 algebraic negatives
will require the localized certificate formats from `plan-8-seed.md` Wave C;
Plan 8 deliberately does not implement them.

### 10.3 Independent-checker separation

The checker must not:

- import producer DP tables, reduced boundary masks, or expected answer
  counts;
- trust a canonical key before validating the underlying raw object;
- infer action on coefficients from action on supports;
- accept a resumed suffix as completion of its missing prefix; or
- turn a timeout, cap, decode error, or unsupported schema into zero.

Mutation tests must reach the mathematical gates.  At least one mutation for
each record family must survive JSON/schema parsing and then fail a literal
support, boundary, interval, factor, or equation check.

---

## 11. Reproducibility and rollback

All commands are deterministic under a manifest.  The completed compiler path
has the following deliberately small command surface:

```text
python u3_plan8.py check
python u3_plan8.py compile
python u3_plan8.py verify
python u3_plan8.py report
python u3_plan8.py status
```

The original ten-command surface was conditional on real roots surviving into
a pilot campaign.  `compile` and `verify` now expose the complete all-root and
independent-boundary replays; `report` emits the steering result.  The unused
pilot-freezing, vertical-slice, and campaign commands are explicitly
superseded, not claimed as aliases.  Small canonical fixtures and manifests
may be committed.  Large future DP tables and campaign logs belong in a
manifest-addressed results directory and are never imported as source truth.

Rollback is explicit.

| failure | response |
|---|---|
| flexible lift fails independent Brent replay | invalidate the adapter and every dependent J.0 hit; retain support results as GF(2)-only |
| corner or anchor restriction disagrees | stop Plan 8 before root compilation |
| two root enumerators disagree | stop; no root coverage claim and no pilot sampling |
| reduced boundary differs from the 729-bit equation | disable the reduction and diagnose; do not run the specialized backend |
| specialized solver disagrees with brute force | invalidate its records and repair before real-root use |
| specialized and general backends disagree | quarantine the smallest differing interval and make no negative claim from either |
| decorated symmetry transport fails | enumerate raw roots; symmetry is telemetry only |
| resource cap is reached | serialize the first-unvisited frontier and report `unknown` beyond it |
| ordering or compiler digest changes | start new intervals under a new manifest; never resume old cursors |
| candidate support passes GF(2) but lift fails | retain a failed-theorem diagnostic; make no rational claim and audit the theorem hypotheses |
| pilot cost projection fails | stop the campaign and recommend backend work; do not enlarge an arbitrary prefix |
| optional external corpus is absent | no effect; corpus work is outside Plan 8 |

---

## 12. Immediate implementation order

1. Add Plan-8 schemas, manifest, resource envelope, and frozen controls.
2. Implement and independently check the generic flexible-lift adapter;
   convert the all-flexible dirty fixture to a positive regression.
3. Implement `corner_split_report(c0)` and the exact fixed-anchor certificate.
4. Compile the residual $K_{19}$, its unique low seeds, and the two independent
   7,633-root enumerators.
5. Compile every root's full-mask boundary and thirteen domains.
6. Prove the `1 + 24 one-junk` reduction for every domain and compare it with
   the full 729-bit equation for every root.
7. Run and freeze the complete structural census.
8. Implement the exact specialized boundary solver with arbitrary junk XOR
   masks, prefix-replayed resume, and independent small-instance controls.
9. If any root reaches the solver, adapt and compare the general Plan-7
   backend.  **Outcome:** waived because all 7,633 roots terminate earlier.
10. If roots survive, freeze the pilot sample and run a root-to-terminal
    vertical slice.  **Outcome:** waived by the complete compiler theorem.
11. If needed, run the stratified pilot and independent audit work units.
    **Outcome:** waived by the complete compiler theorem.
12. Optionally finish all roots through the §8.4 preflight.  **Outcome:** the
    cheaper literal boundary census already finished every root exactly.
13. Emit the steering dossier, update the repository status entry point, and
    select the next plan without beginning it.  **Outcome:** complete.

---

## 13. Success criteria and non-goals

### 13.1 Implementation success

Plan 8 succeeds as an implementation plan when the mandatory evidence in
§1.1 exists and the steering report is independently replayable.  This is a
legitimate success even if the bounded pilots find no presentation, provided
their unvisited scope remains explicit and the report identifies a measured
next step.

### 13.2 Scientific outcomes

The possible scientific outcomes, strongest first, are:

1. an independently verified integral 23-term presentation in the fixed J.0
   family, labelled new only to the scope of the canonical comparison actually
   completed;
2. a complete exact exclusion of that 7,633-root family;
3. a nontrivial exact exclusion of named root strata with complete raw
   coverage;
4. an exact census of support-solution multiplicities on the completed pilot
   intervals; or
5. a validated complexity model showing which boundary structure controls
   the next exhaustive or backend plan.

Infrastructure alone is not a discovery.  A faster prefix, a nonzero prune
counter, or a sampled absence of hits is not an exclusion.

### 13.3 Explicit non-goals

Plan 8 will not:

- search P8-J.1 zero-boundary junctions or P8-J.2 leaking anchors;
- download or require the external rank-23 corpus;
- build the relative molecule groupoid or claim a native-U3 Markov basis;
- implement the sheared block-26 atlas, beyond allowing it to be named as the
  next transformed-root branch;
- run Plan-7's broad production search;
- solve general dirty curvature-core fibers or issue algebraic UNSAT claims;
- perform U3 post-hit rigidity until a hit exists;
- build hub/Kronecker towers, inverted carriers, knot invariants, or convex
  rank bounds; or
- infer an unrestricted rational-rank lower bound from any finite miss.

The plan's deliberate endpoint is narrower and more useful: by then the
project will know whether the fixed-corner automatic-lift mechanism contains
solutions, whether its complete enumeration is cheap, and exactly which
mathematical or computational layer the next plan should add.
