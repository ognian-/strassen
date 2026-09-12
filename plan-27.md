# Plan 27 — Target-rooted two-supplier closure for the literal `d602` shell

> **Status:** first implementation scope after Plan 26 Decision E.
>
> **Measured input:** `u3_plan26.md`, commit `0404161`, with
>
> ```text
> I/E/S/M/K/Z = 9/15/0/0/0/0
> ```
>
> and the unique handoff
>
> ```text
> plan27_add_one_target_restricted_supplier_layer.
> ```
>
> **Question:** can one of the 15 exact unit-integral target relations be
> grounded from the frozen Plan-25 source by **at most two executions** from
> the same inherited 37,030-service shelf, when every exact sequential order
> and every target-rooted atomic cancellation presentation is retained?
>
> **One changed coordinate:** Plan 26 allowed the target atom `G` and at most
> one inherited service.  Plan 27 allows `G` and at most two inherited service
> executions.  It does not change the atom shell, coefficients, source,
> overlap, peak ceiling, `K4`, charts, or repair.

---

## 1. What Plan 26 localized

Plan 26 removed three possible explanations for the failed grounding:

1. the local shell is not empty: nine supports and 15 exact toward-`d602`
   orientations exist;
2. the target is literal, not merely support-, `TermKey`-, or gauge-matched;
   and
3. identity plus each of 37,030 inherited directed services was exhausted,
   including all 1,156 nonempty exact `G/service` cancellation-count
   presentations, with no source-ready prefix.

The failure is therefore an external-demand failure at supplier depth at most
one.  The smallest new question is supplier depth two.

The Plan-26 source-demand atlas has 75 rows, but those rows are **not 75
independent demand equations**.  They are five compressed service-selector
strata over each of 15 exact `CompanionDemand` objects.  Plan 27 computes once
per `demand_id`, retains the complete 75-to-15 incidence map, and never treats
the selector rows as statistical samples or separate algebraic ports.

The intended object is a small, exact, target-rooted port chart:

```text
frozen occurrence source
        |
        v
  C1 -- C2 -- G              at most two inherited services, each once
        |      |
        |      +--> literal d602 checkpoint
        |                  |
        +---- exact R2 ----+
                           v
                     collapsed K4
                           v
                 one of 12 frozen tails
                           v
                      fixed repair
```

The displayed arrows indicate possible exact witness flow, not a prescribed
order.  Parallel fan-in, chains, cooutput consumption, sequential DAGs, and
simultaneous atomic gluings are different presentations and remain separate.

---

## 2. Frozen domain and hard boundary

Plan 27 inherits without repricing:

- the Plan-26 handoff, source occurrences, owners, source peak, boundary,
  goals, and 12 contexts;
- the literal target
  `d6029da89ea9a04a68df9c3b2e6e5d479dda9c6f6f06fd5853110830727721a7`
  at column 61,348;
- the 15 exact toward-target unit-integral weight-three relations `G` in the
  minimum-overlap `221` shell;
- the 37,030 deduplicated exact directed service classes, their complete
  sides, adaptations, resources, and provenance;
- protected `m` at column 61,933 and its literal source occurrence/owner;
- the sealed anchor, exact `R2`, collapsed output `X`, expanded controls,
  chart operations, chart resources, and fixed repair;
- the Plan-26 peak ceiling of 32; and
- exact `TermWitness` equality with signed multiplicity in 729 coordinates.

The supplier budget is:

```text
one designated primary target relation G
+ zero, one, or two inherited service executions C1,C2
```

Zero- and one-service cases are calibration subsets and must reproduce Plan
26.  A scientific Plan-27 positive must use two essential service executions.
Because Plan 26 proved that no smaller prefix is source-ready, a valid
two-service prefix is automatically irredundant; the compiler nevertheless
checks essentiality directly.

Two execution slots may name the same service class only if occurrence replay
constructs two distinct execution events with sufficient input multiplicity
and without reusing a linear resource or source occurrence.  Equal service IDs
never silently collapse the slots, and a template identity is not permission
to execute one occurrence twice.

Plan 27 excludes:

- a new provider atom or a second signing/support census;
- weight four, a new overlap/corner layer, rational or nonunit coefficients;
- a third inherited service, service closure, or generic BFS;
- a larger peak ceiling;
- a supplier after collapsed `K4`;
- expanded/fused/new `K4`, a new chart, or a different repair;
- recursive use of discovered ambiguity relations;
- owner transfer, formal-target insertion, or aggregate tensor matching; and
- any native-U3, rank-23, or global-generation conclusion.

This deliberate exclusion resolves the only scope ambiguity in the Plan-26
handoff.  A demand-generated provider atom is a legitimate later branch, but
including it now would vary supplier depth and supplier alphabet together.

---

## 3. The completeness principle: essential suppliers are connected

The raw product

```text
15 * 37,030^2 = 20,568,313,500
```

is the wrong base.  Plan 27 uses the following finite deletion principle.

### 3.1 Target-rooted deletion lemma to verify

Let a successful prefix contain `G` and at most two inherited service
executions.  Delete any service whose ports are disconnected from:

1. a required or produced port of `G`;
2. the other service on a path to such a port; or
3. the unchanged exact `R2` input of the immediate collapsed-`K4` boundary.

Deleting such a spectator cannot create a missing input, consume a needed
output, remove a source occurrence, introduce a collision, damage an owner or
resource, or raise peak weight.  Therefore every co-minimal success has a
connected target-rooted witness-flow graph.  Since zero- and one-service
successes are absent, both services in a Plan-27 success are essential.

A service which consumes a harmful `G` cooutput is connected and is retained.
A chain `C1 -> C2 -> G` is connected even when `C1` has no direct seam with
`G`.  A service producing `R2` is retained through the declared downstream
port, although Plan-26 `S=0` is expected to make an `R2`-only spectator
unnecessary.

The checker proves this lemma operationally for the frozen grammar by
deleting every allegedly nonessential service and replaying the resulting
external demand, collisions, owners, resources, and peak.  The lemma is a
bounded scheduling result, not a theorem about arbitrary tensor relations.

### 3.2 Sparse two-hop factorization

Start from every exact nonempty `G/C1` seam presentation.  Plan 27 must
reconstruct the complete Plan-26 facts:

```text
1,108 relation/service seam pairs
1,156 nonempty cancellation-count variants.
```

The 1,156 rows are all variants, not an assumed target-preserving subset.
Target provenance and every external guard are reclassified in Plan 27.

For each retained first-stage presentation, expose its exact mandatory
interface:

```text
external required witness Counter
external produced witness Counter
missing source inputs with multiplicity
protected/anchor inputs which would need internal supply
harmful or colliding outputs which need an internal consumer
literal target provenance and multiplicity
exact R2 state
connected components and external roots
peak lower bound
```

Then query full-witness postings for a second service which:

- produces an exposed missing requirement;
- consumes an exposed harmful output;
- supplies exact `R2` when it is genuinely required by the fixed boundary;
  or
- connects through the first service to one of those ports.

Complete-side post-filtering is mandatory.  Producing one demanded witness is
only a candidate-generation event, never a join.

This gives a simple independent fallback ceiling:

```text
1,156 first-stage variants * 37,030 services = 42,806,680
```

compact stage/service predicate checks—about 480 times smaller than the raw
service square.  The producer uses sparse postings; the independent checker
may use this fallback scan or an algorithmically distinct exact-side join.

---

## 4. Phase 0 — Rebuild the handoff and bind Environment A

Use `/home/ogi/github/poly_complex/SETUP.md` as in Plans 9–26.  The neighboring
repository is read-only.  The expected authoritative invocation is

```text
PLAN27_RUN_LIVE_APOLY=1 \
/home/ogi/miniforge3/bin/conda run --no-capture-output -n apoly \
python -B -m unittest -v test_plan27_apoly.py
```

Record before and after:

- the pinned `SETUP.md` git object and SHA-256;
- the current worktree `SETUP.md` hash separately;
- neighbor `HEAD`, status, tracked diff, staged diff, and untracked inventory;
- explicit `apoly` package inventory, Python executable/version, and runtime
  identity; and
- the repository inputs and Plan-26 content IDs used by this campaign.

No install, environment mutation, copied environment, or neighbor write is
authorized.  An already-dirty neighbor is described without attribution and
must be byte-for-byte unchanged by the campaign.

Rebuild from live objects rather than trusting the prose report:

- the Plan-26 `GroundingHandoff`, literal shell, connector atlas, replay
  controls, analysis atlas, and Decision E;
- `9/15/0/0/0/0`, the 3,000-row schedule, 240 signed rows, 37,030 services,
  555,465 one-service logical rows, 1,108 seam pairs, 1,156 variants, and 75
  compressed residual rows;
- the 15 unique `demand_id` objects and the exact five-stratum incidence per
  relation; and
- the collapsed/expanded/inverse/formal controls used downstream.

Any disagreement is a handoff failure.  Plan 27 does not repair or reinterpret
Plan 26 in place.

---

## 5. Phase 1 — Compile exact demand interfaces and port postings

Compile one `DemandInterface` for each of the 15 primary relations.  It stores
complete witnesses, not only IDs:

```text
primary G relation and full signed factors
required and produced Counters
source-bound inputs and still-missing inputs
non-target cooutputs
literal d602 producer port and target multiplicity
R2 checkpoint requirement/state
protected-m and anchor occurrence guards
column, owner, resource, boundary, and peak guards
five Plan-26 selector strata and all underlying service IDs
```

Build exact multiplicity-aware postings over the 37,030 services:

```text
required witness -> service, input port, multiplicity
produced witness -> service, output port, multiplicity
complete directed side signature -> all service/provenance members
source-applicable required submultiset -> service execution candidates
```

Literal witness, harmless factor gauge, `TermKey`, support column, and tensor
effect remain separate indices.  Only the literal index schedules operational
joins.  The others are diagnostics and hostile controls.

Do not inherit Plan-26 static service exclusions as permanent.  Exact tensor
failure is permanent; protected, anchor, downstream, and source-readiness
failures are recomputed after the full three-operation exterior is known,
because lawful internal cancellation can remove an apparent requirement.

Publish producer/consumer degrees for every demand port, one-hop and two-hop
closure sizes, exact-side signature multiplicities, and the complement
partition of unscheduled services.

---

## 6. Phase 2 — Freeze the target-rooted two-supplier schedule

For every `G`:

1. reconstruct every exact `G/C1` seam and all nonzero cancellation-count
   vectors, including nonmaximal vectors;
2. classify rather than prefilter target loss, ownerless closure, source
   deficit, protected/anchor demand, collision, and `R2` state;
3. expose the remaining exact interface;
4. query the postings for every possible `C2` adjoining that interface;
5. admit the reversed service-slot spelling when it carries a distinct port
   graph or execution binding;
6. include repeated service IDs as separate slots subject to later
   occurrence/resource replay; and
7. retain a compressed complement proof for every unscheduled `(G,C1,C2)`
   class under the connectedness lemma.

The schedule covers:

- parallel fan-in `C1 -> G <- C2`;
- chains `C1 -> C2 -> G` and the reverse directions;
- a service consuming an obstructing cooutput;
- mixed input supply and output cleanup;
- bidirectional seams used only by a fused atomic presentation; and
- the exact `R2` boundary when it is essential.

It excludes disconnected zero components, inverse padding, an unrelated
identity loop, and matches only at column, support, `TermKey`, or gauge level.

Measure the schedule before expanding every joint cancellation vector.  Use
deterministic chunks and inclusive cursors if needed.  A cursor preserves the
unvisited schedule exactly; no cap-selected prefix may support a negative
claim or later decision.

One-shot, chunked, resumed, input-permuted, and posting-order-permuted runs
must produce the same schedule and content identity.

---

## 7. Phase 3 — Enumerate exact joint presentations

Do not normalize `G+C1` maximally and then attach `C2`.  Directly enumerate
every legal joint count assignment on exact output/input seams among
`G,C1,C2`.  Each physical port is used at most once.  Repeated equal witnesses
retain multiplicity and distinct port ordinals.

Retain three authorities:

### 7.1 Sequential presentation

A sequential presentation is a dependency DAG with a real topological order.
Enumerate all six operation orders and retain each order which is exactly
source-ready at every step.  Consume and produce literal occurrences after
each operation; check transient collisions and peak, not only the exterior.

### 7.2 Atomic-pair plus service presentation

One exact `G/C1` atomic presentation may be treated as a single operation and
composed sequentially with `C2` in either legal order.  Its complete external
sides and provenance graph are replayed; the hidden pair does not become two
free sequential operations.

### 7.3 Fully atomic three-node presentation

A fused presentation glues all declared internal ports simultaneously.  It
may contain bidirectional seams and therefore need not have a topological
order.  Every connected component with retained output must have a nonempty
external source input and derived owner set.  Reject ownerless closed cycles.

A fused positive is an exact composed gadget presentation.  It is not a
claim that its three operations execute sequentially and not automatically a
general rewrite rule.

For every presentation:

- re-expand all three operation equalities coefficientwise in 729 cells;
- verify the external required and produced sums are identical;
- keep exactly one external literal `d602`, produced by designated `G`;
- forbid a service from consuming, duplicating, recreating, or substituting
  the target;
- retain every unbound cooutput;
- keep complete port bindings, component roots, provenance, and operation
  preimages;
- prove both services essential by deleting each in turn;
- bind external inputs injectively to actual source occurrences;
- keep original protected `m` and sealed-anchor occurrences literally alive;
- distinguish lawful internal cancellation of an equal witness from
  consumption of the protected source occurrence;
- reject hidden collision columns, resource reuse, downstream self-supply,
  target-column occupation, and peak above 32; and
- record minimum sequential peak and fused exterior weight separately.

The exact joint-presentation atlas is discovery data even when its
coordinate-applicable population is empty.

---

## 8. Phase 4 — Literal occurrence materialization

Replay every externally source-ready presentation against the exact Plan-26
source with owner-coloured occurrences.

Sequential rows receive distinct execution and output-occurrence IDs in the
declared order.  Atomic-pair rows bind the pair exterior once.  Fully atomic
rows bind every external input injectively, derive each component owner union
from its actual roots, and preserve the internal port graph as provenance.

Separate these checkpoints:

1. **external readiness:** the exact external input Counter embeds in source;
2. **occurrence applicability:** the embedding respects multiplicity,
   resources, owners, and transient states;
3. **literal materialization:** the committed state contains exactly one
   target occurrence produced by `G` and exactly one occupant of column
   61,348; and
4. **collapsed-boundary readiness:** exact `R2` is also live, every required
   cooutput remains visible, and all fixed guards survive.

At the materialization checkpoint:

- bind the formal obligation exactly once to the produced target occurrence;
- do not treat that binding as a new tensor term or owner transfer;
- preserve original protected `m` occurrence ID and owner;
- preserve all sealed anchor occurrences and chart resources;
- retain every external supplier/atom cooutput;
- recompute boundary, goals, current weight, peak, columns, owners, and the
  complete 729-coordinate tensor; and
- reject a same-column, same-`TermKey`, gauge, or factor-variant decoy.

Abstract source readiness and coordinate-valid materialization are distinct
populations.  No result skips from an exterior Counter directly to `K4`.

---

## 9. Phase 5 — Unchanged collapsed `K4` and continuation

Only a valid collapsed-boundary checkpoint enters the old tail:

1. consume the exact produced `d602` occurrence and exact `R2` through the
   inherited collapsed operation `d602 + R2 -> X`;
2. verify target column 61,348 is free after the commit;
3. replay all four chart roots in all three frozen modes;
4. create the distinct `261808…@61348` repair input only at the proved chart
   stage;
5. run the fixed repair; and
6. verify tensors, owners, resources, goals, boundary, anchor, protected `m`,
   collisions, current weight, and peak after every operation.

No supplier runs after `K4`.  No expanded face is promoted.  If there is no
materialization, the tail is empty and cannot be blamed for the failure.

---

## 10. Phase 6 — Controls and ambiguity discovery

### 10.1 Plan-26 regression slice

Reproduce exactly:

- `I/E/S/M/K/Z = 9/15/0/0/0/0` for identity plus one service;
- 555,465 logical rows and their exclusion totals;
- 1,108 exact seam pairs, all 1,156 nonempty variants, and zero viable
  one-service variants;
- the 195 executed-but-still-missing sequential rows;
- expanded-versus-collapsed equality and owner no-go;
- all 12 inverse timing controls; and
- all 144 formal-hole controls with zero reclassifications.

These rows are controls.  They do not consume one of the two Plan-27 slots.

### 10.2 Parser and occurrence controls

Construct bounded synthetic fixtures which prove that the compiler:

- finds two parallel suppliers jointly closing repeated `G` demands;
- finds a chain where `C1` makes `C2` ready and `C2` makes `G` ready;
- handles one service producing several demanded occurrences with correct
  multiplicity;
- permits a repeated service class only with two real occurrence bindings;
- rejects two slots sharing one occurrence or linear resource;
- retains a successful nonmaximal cancellation when the maximal one fails;
- retains a `G`-cooutput cleanup service as essential;
- deletes a disconnected spectator;
- reconsiders a protected-consuming service after lawful internal supply
  while preserving the original protected occurrence;
- rejects a target cancellation/recreation, double-used port, ownerless
  cycle, and a directed cycle mislabeled sequential;
- separates a legal fused cyclic presentation from sequential authority; and
- rejects exact-witness decoys at gauge, `TermKey`, support, and column level.

### 10.3 Ambiguity output

Group presentations only after complete exterior boundary, owners, resources,
target provenance, and checkpoint state agree.  Two distinct parse graphs in
one group yield a literal signed presentation difference.  Replay it as an
exact zero-boundary relation and classify it as:

- inverse padding;
- provenance alias;
- order-only sequential ambiguity;
- atomic-versus-sequential comparison; or
- nontrivial critical-pair discovery.

Publish all nontrivial differences with full preimages.  Do not add them back
to the Plan-27 grammar.

---

## 11. Phase 7 — Residual atlas and scientific steering

Use these typed populations:

```text
D  unique exact Plan-26 demands                         expected 15
A  reconstructed nonempty target/service presentations expected 1,156
Q  exact target-rooted two-supplier presentations
S  externally source-ready presentations
M  literal coordinate-valid materializations
K  collapsed-K4 commits
Z  complete chart/repair routes
L  nontrivial same-boundary ambiguity relations
```

`Q/S/M` are split by sequential, atomic-pair-plus-service, and fully atomic
authority.  Counts across kinds are never silently added as though they were
the same operational fact.

Every failed scheduled row records:

```text
demand and both supplier execution slots
complete external required/produced Counters
missing source witnesses and repeated-occurrence shortfall
all internal port bindings and unbound relevant ports
target provenance/multiplicity and exact R2 state
protected-m and anchor occurrence damage
ownerless components, directed cycles, and resource reuse
collision columns and temporal stage
cooutputs, boundary, goals, current/peak weight
minimum legal-order peak and excess above 32
unfinished supplier depth and unchanged suffix
```

Retain every co-minimal tie.  Publish separate fronts for:

- source demand;
- occurrence/materialization;
- exact `R2`/collapsed-`K4` readiness;
- continuation/repair; and
- ambiguity relations.

Classify source-demand minima into steering strata:

1. **depth-three:** every missing exact port has a producer in the frozen
   service alphabet and the obstruction is one further connected supplier;
2. **alphabet hole:** at least one missing exact port has no producer in the
   frozen alphabet;
3. **peak-only:** exact composition closes except for the unchanged bound 32;
4. **interface conflict:** closure exists only by target loss, protected or
   anchor damage, ownerless/circular composition, resource reuse, or an
   unavoidable collision; and
5. **no target-rooted two-hop path:** the relevance closure itself is empty.

Measure strict improvement relative to the corresponding Plan-26 demand by
exact missing-multiset inclusion, with protected/context charges, readiness,
and peak as separate coordinates.  Missing arity alone never identifies two
interfaces.

---

## 12. Total Plan-28 decision ladder

Preserve all ties, then publish exactly one first applicable recommendation.

### P. Incomplete

A handoff, schedule, joint-presentation, replay, or checker cursor remains.

```text
plan28_resume_target_rooted_two_supplier_cursor
```

Resume only.  No negative conclusion is available.

### A. `Z > 0`

```text
plan28_integrate_complete_cominimal_two_supplier_routes
```

Freeze the full co-minimal positive family, quotient only by the actual source
stabilizer, and study its critical pairs and anchored-gadget meaning.

### B. `Z = 0` and `K > 0`

```text
plan28_solve_two_supplier_post_k4_frontier
```

Solve only the finite unchanged chart/resource/repair frontier.

### C. `K = 0` and `M > 0`

```text
plan28_solve_two_supplier_collapsed_k4_input_frontier
```

Target the measured exact `R2`, cooutput, owner, collision, or context
obstruction without adding a third supplier.

### D. `M = 0` and `S > 0`

```text
plan28_resolve_two_supplier_occurrence_materialization_frontier
```

Resolve the exact owner/resource/collision realization gap.  Nominate a fused
supplier/`K4` critical pair only if immediate target consumption is measured
as the unique temporal obstruction.

### E. `S = 0` and a nonempty strict depth-three frontier exists

```text
plan28_add_one_third_demand_indexed_supplier_layer
```

Increase only supplier depth.  Do not widen the alphabet simultaneously.

### F. `S = 0` and every co-minimal obstruction is peak-only

```text
plan28_test_one_measured_peak_ceiling_increase
```

Change only the measured peak bound and retain the same exact schedule.

### G. `S = 0` and an alphabet-hole frontier exists

```text
plan28_synthesize_one_exact_missing_interface_atom
```

Build a target-constrained provider shell only for the complete tied missing
port family.  Do not start an unrestricted second-atom search.

### H. `S = 0`, `Q > 0`, and only interface conflicts remain

```text
plan28_resolve_smallest_two_supplier_interface_conflict
```

Select the tied minimum exact conflict type—target provenance, protected or
anchor preservation, ownerless fusion, resource, or collision—from measured
counts.  Do not raise depth by reflex.

### I. `Q = 0` or no two-supplier row improves a Plan-26 demand

```text
plan28_replace_blind_depth_with_demand_targeted_atom_alphabet
```

The inherited service grammar has no useful two-hop path.  Add the smallest
exact missing-interface atom family rather than scanning depth three.

The conclusion remains bounded to 15 literal target relations, the frozen
source, at most two inherited services, exact integral witnesses, and peak
32.  It says nothing about new atoms, three services, other shells,
coefficients, fused `K4`, or rank-23 existence.

---

## 13. Records and implementation surfaces

Suggested files:

```text
plan27_fixture_data.py     frozen Plan-26 IDs, counts, scope, ceilings
plan27_records.py          immutable ports, graphs, schedules, results
plan27_environment.py      read-only Environment-A snapshot/compare
u3_plan27_handoff.py       live Plan-26 rebuild and Decision-E checks
u3_plan27_interfaces.py    15 demands, 75-to-15 lift, exact postings
u3_plan27_schedule.py      two-hop relevance and complement proof
u3_plan27_compose.py       joint counts and three presentation authorities
u3_plan27_replay.py        occurrence materialization and unchanged tail
u3_plan27_analysis.py      fronts, ambiguity atlas, Plan-28 decision
u3_plan27.py               coordinator, manifest, measured report, CLI
plan27_apoly_check.py      independent raw reconstruction and mutations
test_plan27_*.py           focused unit/integration/live tests
u3_plan27.md               measured outcome and bounded conclusion
```

The record layer includes at least:

```text
DemandInterface              SelectorStratumLift
SupplierPort                 ExactSideSignature
RootSeamPresentation         SecondSupplierCandidate
CancellationEdge             JointSupplierPresentation
SequentialOrderReplay        AtomicComponent
ExternalSourceBinding        MaterializationCheckpoint
TwoSupplierContinuation      AmbiguityDifference
SupplierResidual             SupplierCursor
TwoSupplierAtlas             Plan28Decision
```

Every record carries full witnesses, factors, multiplicities, port ordinals,
operation pointers, execution slots, owners, resources, and preimages.  Hashes
authenticate records; they never replace mathematical or occurrence content.

Reuse Plan-26 handoff, shell, exact-term helpers, occurrence replay, collapsed
tail, controls, environment snapshot, and exact checking primitives.  Do not
fork their semantics into weakened Plan-27 copies.

---

## 14. Independent checker

The checker does not import producer postings, candidate labels, success
flags, residual strata, or the final decision.  From raw inherited objects it
independently:

1. rebuilds Environment-A and Plan-26 Decision-E bindings;
2. reconstructs the 15 demands and complete 75-to-15 selector lift;
3. verifies every service and target relation coefficientwise in 729 cells;
4. rebuilds exact required/produced sides and multiplicity postings;
5. reproduces 1,108 seam pairs and all 1,156 nonempty first-stage vectors;
6. rebuilds the connected two-hop candidate set and its complement proof,
   using a distinct scan or join strategy;
7. enumerates every joint port-count vector, including nonmaximal choices;
8. verifies port injectivity, target provenance, service essentiality,
   component roots, and the sequential/atomic authority distinction;
9. binds external inputs to distinct source occurrences and replays owners,
   protected `m`, anchor, resources, collisions, boundary, goals, and peak;
10. replays collapsed `K4`, all 12 tails, repair, and all controls;
11. rebuilds ambiguity differences coefficientwise;
12. reconstructs all populations, residual fronts, improvement strata,
    cursor coverage, and the unique Plan-28 decision; and
13. proves one-shot/resumed and input/index permutation invariance.

Producer/checker hash agreement is not acceptance.  An inner mutation with
all outer IDs recomputed must still fail at the mathematical or operational
gate.

---

## 15. Hostile mutations

At minimum, tests must reach and reject:

- an omitted `G/C1` seam, service posting, candidate, port ordinal,
  cancellation vector, legal order, residual tie, or cursor row;
- a full-service-square count substituted for the target-rooted complement;
- treating the 75 selector rows as 75 independent demands;
- same-column, support, `TermKey`, or gauge matching in place of literal
  witness equality;
- one output port consumed twice or one source occurrence satisfying repeated
  demand;
- a maximal-only cancellation policy;
- sequentially pre-excluding a service whose protected/downstream requirement
  disappears lawfully in the joint exterior;
- hidden cooutputs or a collision checked only at the final exterior;
- target cancellation, target recreation by a service, wrong producer, or a
  second target-column occupant;
- protected-`m` replacement rather than survival of the original occurrence;
- sealed-anchor damage, owner transfer, resource reuse, or forged roots;
- an ownerless closed atomic cycle or a cyclic graph labeled sequential;
- an atomic presentation promoted to an executable topological sequence;
- merging two service slots by ID, or executing one slot twice without two
  occurrence/resource bindings;
- dropping an essential cooutput-cleanup or `R2` supplier;
- retaining a disconnected spectator as a discovery;
- hash-order execution in place of readiness/topological order;
- chart before `K4`, supplier after `K4`, expanded-face promotion, or a fake
  `261808` repair input;
- a new atom, support, coefficient, overlap, peak, chart, or repair hidden
  under the Plan-27 label;
- a forged success, residual class, cursor completion, or recommendation with
  recomputed IDs; and
- any write or package mutation in the neighboring environment.

Synthetic fixtures exercise the mechanisms.  Scientific counts and the final
recommendation come only from the complete live domain.

---

## 16. Acceptance and review campaign

Plan 27 is complete when the repository contains:

- the exact Plan-26 handoff regression and Environment-A before/after record;
- the 15 demand interfaces and complete 75-to-15 selector lift;
- exact service postings, target-rooted two-hop schedule, complement proof,
  and any inclusive cursor;
- every joint presentation and its authority classification;
- occurrence materializations and conditional unchanged continuations;
- Plan-26 and new hostile controls;
- ambiguity and residual atlases with all co-minimal ties;
- a total `D/A/Q/S/M/K/Z/L` result and exactly one Plan-28 recommendation;
- an independent checker, focused tests, and authoritative live run; and
- `u3_plan27.md`, separating measurements, controls, bounded negatives, and
  the next scope.

Use three independent reviewer roles:

1. **Exact composition reviewer:** full witnesses, 729 arithmetic, port
   multiplicity, joint nonmaximal cancellations, target provenance,
   component roots, owners, and sequential/fused separation.
2. **Enumeration and performance reviewer:** deletion lemma, two-hop closure,
   complement proof, repeated services, chunks/cursors, permutations,
   coverage arithmetic, and absence of the raw service square.
3. **Scientific replay reviewer:** occurrence materialization, protected and
   anchor survival, temporal collisions, `R2/K4` authority, ambiguity scope,
   residual steering, and the bounded conclusion.

Review is direct replay and adversarial inspection followed by fixes and an
explicit `ACCEPTED` or `NOT ACCEPTED`.  It does not require ceremonial witness
authorities or administrative certificate layers.

Make one final commit only after all tests and the independent checker pass,
the live environment is unchanged, all reviewers accept, and the measured
report publishes exactly one bounded next recommendation.

The intended insight is decisive even if the positive population is empty:
Plan 27 will distinguish a genuine need for supplier depth three from a hole
in the inherited alphabet, a peak-only obstruction, or an incompatibility in
the exact target/owner/interface geometry.  That is enough information to
steer Plan 28 without another blind widening.
