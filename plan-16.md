# Plan 16 — Demand-obligation closure and the exact interface atlas

> **Status:** first implementation scope after Plan 15's signed demand grammar
> and set-parser experiment.
>
> **Active family:** the fixed signed `c0` Strassen corner, the literal
> coordinate block-26 root, the 96 exact `221` junction demands, the complete
> Plan-15 signed-unit weight-three demand shell, the 100,000 retained
> coordinate states, and the 6,810 exact relations learned from Plan-15 parse
> ambiguity.  This frozen finite alphabet is called `G15+` below.
>
> **Purpose:** finish the precise demand-feedback experiment that Plan 15
> stopped mid-worklist, replace its margin-dominated scheduling by exact
> demand obligations, and determine whether the remaining problem has a
> small compositional interface.  The output should say whether the next
> implementation should be a demand-cone tree parser, a cut-restricted new
> gadget shell, or an interface/grammar redesign.
>
> **Expected steering boundary:** stop after every Plan-15 exact incidence has
> a recomputed demand-context disposition, the legacy feedback suffix has
> been completed or has a new exact cursor, every active `G15+` demand cone
> has a bounded closure/frontier, the proposed margin quotient has either
> passed finite application-congruence or exposed its missing guards, and
> separator/width measurements have licensed or rejected a later bag parser.
>
> **Hard stop:** no unrestricted `2^19` chart, blind continuation of the old
> global subset schedule, new ambiguity mining, full weight-four signing
> fibers, `211`/`111` widening, native-U3 kernel enumeration, generic tree
> parser, global nonlinear solve, `h>8`, rank-23 completeness, generation,
> confluence, or lower-bound claim.

---

## 1. Why this is the next experiment

Plan 15 established three facts that must be composed in the right order.

1. The signed local-section problem is solved on the declared shell: 48 local
   classes give 96 equivariant embedded lifts and 96 exact transports.
2. The direct entry experiment is complete and negative on that shell: among
   10,368 signed relations and 1,440 exact demand incidences, none applies
   directly to the coordinate block.
3. Composition is not exhausted.  The parser found 6,810 exact relations but
   stopped after 301,266 applications of demand-producing feedback rules.
   The coordinate and abstract charts also retain exact frontiers.

The remaining question is therefore not “are there more gadgets?” but:

> Which exact conjunction of live sources is missing between the coordinate
> block and each demanded junction, and is that conjunction separated from
> the root by a small typed interface?

Plan 15's application schedule was intentionally simple.  A production was
indexed under each required term, so a state containing **any** source was
visited and the literal transition then rejected it unless **all** sources
were present.  For full signed term keys, define

\[
P(t)=\{S:t\in S\}.
\tag{1.1}
\]

For a production `p`, the old candidate population and the actually
source-complete population are

\[
U(p)=\bigcup_{t\in\operatorname{Req}(p)}P(t),\qquad
I(p)=\bigcap_{t\in\operatorname{Req}(p)}P(t).
\tag{1.2}
\]

Every pair in `U(p) - I(p)` has the exact, complete disposition
`required_exact_source_absent`; only `I(p)` needs a transition replay.  This
multiway join preserves Plan 15's experiment while exposing its true size.

The same distinction organizes the incidence wall.  Plan 15 reported
`1,098 / 339 / 3 / 0` exact incidences outside its relevant alphabet,
missing at least one individually reached source, individually reached but
joint context unknown, and direct.  The `339 + 3` rows are priorities, not a
complete post-feedback gap universe.  Plan 16 begins again with all 1,440
exact incidences and recomputes the partition after adjoining `G15+`.

---

## 2. Frozen inputs, new authority, and exclusions

### 2.1 Immutable inherited inputs

Plan 16 consumes without modifying:

- the 91,125-column U3 cap-two dictionary and literal factor data;
- the fixed signed seven-term corner and coordinate block-26 presentation;
- Plan 14's 531 open molecules and 96 completed junction demands;
- Plan 15's 48-class nondestructive signing overlay, 96 transports, complete
  10,368-relation targeted signing census, and 1,440 exact incidences;
- the exact grammar of 29,682 productions and its 3,058-production base
  relevance slice;
- the 100,000 retained forward states, 104 backward states, their complete
  stored resource histories and retained derivation contexts;
- the 99,896 abstract items and their inseparable
  `(terminal multiset, derivation DAG)` provenances; and
- the 6,810 ambiguity relations with all 27,309 context witnesses.

All Plan-15 artifact digests and literal populations are replayed before a
Plan-16 producer starts.  Plan 16 adds an overlay; it does not rewrite the
Plan-15 files or silently change their ordering.

### 2.2 The `G15+` name is deliberately scoped

`G15+` means:

```text
the 29,682 deduplicated exact Plan-15 base productions
+ every novel learned demand relation in each demand-producing orientation
+ every novel strict relation in its unique decreasing orientation
+ every novel report-only relation in both orientations.
```

The four learned relations already classified as base-grammar relations add
no production.  The measured orientation populations expected from Plan 15
are 641 demand-producing, 2,727 decreasing, and 6,876 report-only directed
arrows, for 10,244 learned arrows before exact production deduplication.  The
corresponding Plan-15 relation-level counts were `642 / 2,730 / 3,438`; the
four known terminal relations are deliberately excluded from `G15+`, leaving
three fewer strict arrows and one fewer demand arrow, while every retained
report-only relation contributes both orientations.
Phase 0 recomputes these counts and groups identical oriented exact sides
under one deterministic production ID while retaining all relation and
orientation provenances.  Learned IDs bind the canonical relation ID,
orientation, and exact sides.  The 25,000-hyperarc ceiling in §5.3 applies
only to the union selected into active demand cones; it does not cap or
truncate the full inherited base registry.

It is not the native U3 relation kernel.  It is not a Markov or Graver basis.
Both Plan-15 ambiguity lanes and the abstract sequential chart have saved
frontiers, so `G15+` is a learned finite alphabet, not a complete one.

The 3,438 learned relations classified as
`report_only_no_well_founded_improvement` remain in the exact demand graph.
They may be equal-complexity or zero-deficit bridges.  For bounded closure
they may be used in both directions with visited-state deduplication; they
must not be silently discarded merely because they were unsuitable for
Plan 15's one-way feedback pass.

### 2.3 Explicit exclusions

Plan 16 does not:

- restart the capped global forward chart with a larger number;
- restart the parallel-first abstract chart;
- mine beyond the saved ambiguity pair cursors;
- enumerate all weight-four signings or infer that weight four is required;
- infer chart-mediated absence from a demand-feedback suffix;
- identify a support column with a literal signed `TermKey`;
- identify a small graph separator with small dynamic-programming state;
- identify parser width with `tw_core`, correlation width, or tensor-network
  contraction width; or
- treat a heuristic treewidth upper bound as an exact width or lower bound.

---

## 3. Exact continuation of the Plan-15 feedback lane

### 3.1 The legacy order is part of the experiment

Factor the Plan-15 feedback alphabet and worklist into a pure builder.  Its
demand-producing lane is exactly

```text
for state in forward states ordered by state_id:
    candidates = deduplicated demand-producing productions indexed by
                 any exact live required TermKey
    for production in candidates ordered by production_id:
        visit (state, production)
```

The saved checkpoint is inclusive.  Plan 15 checked its cap before applying
the next pair:

```text
processed pairs   301266
next ordinal      301266, zero based
next state        05898efc9bc6cc4750f2820fec3941f36c14c2f7a1408e79ff3fdd6968470ba1
next production   0915514150e6edcd1f56a30c88b97dbf71e84de42e2e19daff428e8e4821872b
```

Plan 16 must reconstruct the sequence, prove that ordinal 301,266 names this
pair, and actually apply it first.  Restarting after it is an off-by-one bug;
reordering by a new demand priority is a different experiment.

### 3.2 Checkpoint record

`FeedbackCheckpoint` stores:

```text
ordering schema and inclusive/exclusive convention
Plan-15 chart state-set digest
chart derivation/resource-history digest
ambiguity relation and context-set digests
feedback production-set digest
ordered-worklist and processed-prefix digests
processed logical pair count
inclusive next ordinal, state ID, and production ID
```

These fields protect ordinary program semantics, not an external authority
ritual.  A cursor is useful only when it resumes the same finite sequence.

### 3.3 Exact-source continuation

Build postings by full signed `TermKey`, including sparse tensor entries.
For every demand-producing production:

1. reconstruct `U(p)` in the legacy order;
2. classify suffix pairs outside `I(p)` without a transition as
   `required_exact_source_absent`;
3. form a second ordered transition subagenda from suffix pairs in `I(p)` and
   apply it through the literal coordinate-context transition;
4. retain rejection reason, exact result, demand hits, and the first
   unvisited pair if capped; and
5. prove that the logical prefix plus logical suffix is disjoint and gap-free.

The logical ledger is complete over the whole inherited worklist even when
the transition subagenda is capped.  The transition ledger is a dense prefix
of `I` pairs in inherited `(legacy ordinal, state ID, production ID)` order
and has its own inclusive next cursor.  It never creates sparse holes by
classifying later `U-I` rows.  The published checkpoint pair is nevertheless
literally applied once as the resume-boundary control, even if its subsequent
`U/I` classification places it outside `I`; that replay is recorded
separately from the dense `I` transition prefix.

Bulk source-absence classification is licensed only because it is exactly
the first guard of the same transition.  No later collision, anchor, goal,
resource, depth, deficit, or junction-component rejection may be predicted
without replay.

Plan 15 never began the 2,730-relation generic strict-reduction lane.  Its
zero new-state result speaks only about the tested demand-production prefix.
Plan 16 reports the two lanes separately.

### 3.4 Extended production registry

Plan-15 feedback production IDs are not members of the base production
interface registry.  Plan 16 constructs one explicit extended registry for
all `G15+` orientations and uses it to replay:

- derivation contexts;
- resource-history unions;
- junction-component signatures;
- exact source and target sides; and
- sparse 729-coordinate zero boundaries.

No constructor may skip validation merely because an ID came from learned
feedback.

---

## 4. The full demand-obligation ledger

### 4.1 Start from all 1,440 exact incidences

An `EntryObligation` binds:

```text
raw incidence ID and every signing/support provenance
exact signed demanded TermKey and transport IDs
exact oriented required and produced TermKey multisets
source posting count for every required term
joint all-source posting intersection
applicable-state and rejection histograms
base-grammar and G15+ relevance disposition
smallest exact missing-source set
first predecessor shell and demand-cone ID
```

Retain all raw rows.  A second key may deduplicate obligations with identical
demand and oriented exact sides, but it retains the complete raw membership
and stabilizer orbit.  Counts of rows, unique obligations, and orbits are
reported separately.

Recompute the partition over `G15+`; do not preserve `1,098 / 339 / 3` by
construction.  The three previously joint-context-unknown rows run first,
then the 339 previously missing-source rows, then every other exact incidence.
The 1,098 dormant rows remain in the coverage ledger and may be promoted by
learned reachability.

### 4.2 AND semantics

A production is enabled only when every required exact endpoint is present
with the declared orientation and multiplicity.  Pairwise reachability of
each source is not joint reachability.  The demand graph is therefore a
directed hypergraph, not a graph obtained by replacing each hyperarc with
independent arrows.

For each obligation, Plan 16 distinguishes:

```text
source absent structurally in G15+
sources exist only in different retained contexts
sources coexist but an anchor/goal/resource/collision guard fails
production applies but does not survive the declared bounds
coordinate-applicable demand entry
unknown at an exact cone or replay frontier.
```

### 4.3 Cheap widening calibration, not widening

Use the inherited local atom tables read-only to count support-level records
in the six declared `221` neighbours and the corresponding `211` controls.
The pre-scope audit predicts:

```text
weight-four 221 demand-incident records   11232
support-level direct-entry candidates         0
weight-three 211 demand-incident records     432
support-level direct-entry candidates         0
weight-four 211 demand-incident records    6000
support-level direct-entry candidates         0
```

These are Phase-0 calibration targets to replay, not assumptions.  Also
record the `221` one-demand/two-demand incidence split and the weight-three
`211` control.  No affine signing fiber is enumerated.  This experiment asks
only whether a proposed widening could be direct or must operate through a
measured interface cut.

---

## 5. Demand cones over `G15+`

### 5.1 Exact endpoint hypergraph

For each exact demand `D`, build `H_end(D)`.

- Vertices are literal signed `TermKey`s `(column, sparse entries)`.
- A production is one directed typed hyperarc
  `Req(p) -> Prod(p)` retaining kind, factor witnesses, boundary, cost pair,
  deficit, goal pair, resources, provenance, and allowed orientation.
- The cone is the intersection of coordinate-root forward relevance and
  reverse relevance from `D`, with AND-hyperarc semantics.
- Exact demand IDs remain distinct.  Stabilizer orbits are annotations and
  transport devices, not equality keys.

Build records for all 96 demands.  Reproduce the original 30 base-reachable
and 66 base-unreachable demands, then recompute reachability over `G15+`.
Any control demand promoted by a learned relation becomes a named scientific
result and enters the active agenda.

### 5.2 Context applicability graph

For every active demand, build `H_ctx(D)` from literal replayed application
occurrences, not from globally identified terms:

```text
state nodes        exact coordinate application-state occurrences
factor nodes       replayed (source state, production, result state) occurrences
term-port nodes    occurrence-scoped required/produced/live ports, TermKey-labeled
goal-token nodes   occurrence-scoped residual goals and pairing constraints
resource nodes     occurrence-scoped typed historical/frozen, required,
                   produced, or legally-shared column roles
gluing nodes       only literal equalities realized by a recorded transition.
```

Equal `TermKey` labels in incompatible coordinate states do not identify
nodes.  Explicit gluing incidences connect only source/live/result port
occurrences equated by one replayed transition.  The signed anchor is a fixed
typed annotation.  The sparse boundary is an exact additive label; it is not
expanded into 729 artificial graph vertices.  The primal constraint graph
cliquifies each complete occurrence-factor scope.  Both the bipartite
incidence graph and the primal graph are retained.

Add an uncuttable root superterminal joined to the literal root state and an
uncuttable demand superterminal joined only to states literally containing
`D`.  For the unit vertex-cut record, every internal state, factor, term-port,
goal-token, resource-token, and gluing node has capacity one; superterminals
have capacity larger than the sum of all finite capacities.  Also compute
restricted cuts in which only one declared node-type set is cuttable.  Every
cut serializes node IDs and the typed profile
`(#states, #factors, #term ports, #junction ports, #resource tokens,
#goal tokens, #gluing nodes)`.  Directed root-to-demand cuts follow transition
direction; an undirected connectivity cut is reported separately and never
substituted for it.

### 5.3 Bounded demand-sliced fixed point

Plan-15 states are seeds and caches, not a complete universe.  Run a fresh
demand-prioritized state agenda over `G15+`:

1. select productions in the reverse cone of an active demand;
2. intersect exact source postings before literal application;
3. prioritize productions that close an `EntryObligation` missing-source
   set, then demand-producing relations, then strict reductions;
4. admit equal-complexity/report-only orientations only inside an active
   cone and deduplicate exact application states to prevent cycles;
5. after every new state, retest affected obligations and demand rules; and
6. keep per-demand and global exact first-unvisited frontiers.

This is a bounded least-fixed-point experiment, not one nonrecursive pass.
It may share exact states across demands through a provenance-preserving
index, while every demand retains its own agenda and completion status.

The state family remains exactly Plan 15's declared bounded family:

```text
derivation depth <= 4
positive-deficit open-molecule leaves <= 3
consumed residual goals <= 6
total coordinate deficit <= 3
live exact junction terms <= 4
connected junction-transport components <= 1.
```

The deterministic schedule is round-based.  Demand IDs are visited in
literal `TermKey` order.  Within a demand, newly pending states are ordered by
`(depth, deficit, state_id)`.  Candidate arrows are ordered by priority class
`(closes current missing-source obligation, produces the demand, strict
decrease, equal-complexity bridge)`, then production ID.  A result is inserted
once into the global pool by exact application key; all derivation contexts
are merged inseparably as in Plan 15, and the state is enqueued in each
reverse cone containing one of its exact terms at the next round.  Ties in
shared insertion are broken by `(round, demand ID, source state ID,
production ID)` while retaining every provenance.  If a newly merged
provenance lowers the state's minimum derivation depth, update and re-enqueue
that key in the next round because its remaining-depth allowance has changed;
an equal or longer provenance merge does not re-enqueue it.  This depth-lower
event is part of the deterministic cursor/replay ledger.  A cone cursor stores
`(round, demand ID, state ordinal/ID, priority class, production ordinal/ID)`.
“Closed in-scope” means this exact schedule reached an empty agenda under all
six bounds with no cursor or global-cap frontier.

Suggested frozen ceilings, to be confirmed in the manifest before the
producer starts, are:

```text
legacy logical worklist enumeration                    complete
full literal transition replays after the old cursor   2,000,000
demand-cone fixed-point transition replays             2,000,000
new exact coordinate states across cone overlays         250,000
active endpoint hyperarcs                                 25,000
typed context-graph vertices per campaign                 75,000
serialized output                                          1 GiB.
```

The implementation may choose smaller measured subcaps per demand, but their
sum cannot exceed the global bounds and every cap must retain its next exact
item.  Logical `U-I` source absences do not consume the literal replay cap.

---

## 6. A two-level relative margin quotient

### 6.1 Equality bucket and compositional class are different objects

The coarse diagnostic bucket is

\[
Q_{eq}=(\text{cone/demand binding},\text{direction},\text{anchor},
        \text{goal mask},\text{literal boundary},
        \text{exact exposed junction in/out}).
\tag{6.1}
\]

It groups alternative presentations for ambiguity and compression
measurement.  It is not an application key and never licenses a transition.

The candidate compositional signature `Q_app` additionally contains:

```text
all exposed nonmargin exact TermKeys and orientation
goal-pair partition, not only the flattened mask
source/target cost and deficit
junction-component count
current depth and remaining depth/leaf/goal/deficit/junction allowances
directional resource contract:
  historical/frozen internal columns
  exposed required/produced columns
  legally shared interface columns.
```

Only a closed margin interior may disappear.  A junction term or a term that
some future `G15+` production may consume remains exposed.

### 6.2 Members are inseparable witnesses

Every candidate class retains complete `ContextMember` rows:

```text
exact input and output live multisets
literal sparse boundary and anchor binding
full resource history
exact goal-pair partition
signed factor witnesses
paired terminal-multiset / derivation-DAG provenance.
```

Fields from different members may not be independently unioned or combined.
Concrete member pairs compose first and replay literally; the result is only
then rebucketed.

### 6.3 Future-congruence refinement

Two members may share `Q_app` only if they are indistinguishable by every
indexed observable operation in the declared bounded family:

1. each unary `G15+` production has the same guard disposition and, when
   applicable, both results land in the same refined class;
2. every indexed parallel partner and backward-meet partner has the same
   legality/result-class signature, including legal interface overlap,
   multiplicity, goal, and resource guards;
3. demand and `EntryObligation` tests agree; and
4. typed absorption eligibility and literal final-reconstruction disposition
   agree, whether positive, negative for one fixed core, or not typed.

Use exact term/resource/operation postings and partition refinement rather
than blind Cartesian loops.  Every tested operation is stored in a complete
coverage ledger with member, partner/production, guard, and result-class
indices.  On a discrepancy, split by the smallest guard that distinguishes
the members and record that guard as a scientific result.  Iterate until
stable or capped.  If any operation family is capped, `Q_app` is only a
candidate annotation: it cannot authorize quotient-level composition or a
Plan-17 parser license.

A stable partition is an application congruence only for the declared
`G15+` states, productions, and frontiers.  If refinement approaches
singletons, report that context is the irreducible state rather than claiming
the quotient failed mathematically.  An incomplete refinement remains an
annotation and cannot prune the search.

---

## 7. Separator and parser-width atlas

### 7.1 What is measured

For every active demand cone and its stable quotient, report:

- connected and biconnected components;
- articulation points and exact root-to-demand minimum vertex separators;
- typed separator profile
  `(#states, #factors, #term ports, #junction ports, #resource tokens,
  #goal tokens, #gluing nodes)`;
- bipartite incidence-graph treewidth lower/upper bounds;
- primal/context parser-width lower/upper bounds;
- maximum exposed exact-term interface on a retained derivation;
- the number of distinct exact projected interface signatures per candidate
  bag; and
- constructive decomposition bags with validation status.

The interface-signature count is load-bearing.  A separator with three graph
vertices but millions of literal boundary states is not a small parser state.

### 7.2 Width namespace

Keep these coordinates separate:

```text
s_D                 root-to-demand separator cardinality/profile
tw_inc(D)           incidence-graph width
w_parse(D)          primal/context bag width
sigma_bag(D)        observed exact interface-signature population
tw_core             nonlinear occurrence-core width after flexible elimination
w_corr               parity/correlation relaxation order
cw_TN                tensor-network contraction width.
```

Deficit, derivation depth, goal count, resource-history size, and maximum
factor arity are additional coordinates, not synonyms for width.  No
comparison between these quantities is inferred without a theorem.

### 7.3 Straightforward width certificates

- Exact minimum vertex cuts use node-splitting/max-flow on the declared
  finite graph and retain the cut vertices.
- Deterministic min-fill and min-degree runs provide constructive upper
  bounds; every bag and elimination step is retained.
- Clique, degeneracy, and minor-based computations provide stated lower
  bounds.
- Exact branch-and-bound width is attempted only on quotient components with
  at most 64 vertices and at most 1,000,000 search nodes.  A frontier yields
  bounds, not an invented exact value.
- Every decomposition is checked for vertex coverage, factor-scope/edge
  coverage, and the running-intersection property.

A large heuristic upper bound does not prove inherent width.  A small valid
constructive upper bound is sufficient to license a bounded parser design.

### 7.4 Conditional parser license probe

Plan 16 does not implement a generic tree-decomposition parser.  For a cone
to be recommended to Plan 17, require all of:

```text
validated constructive primal width <= 11
exact exposed junction/interface terms <= 4
at most 50,000 observed exact signatures in every bag
projected estimate <= 500,000 total DP rows
projected estimate <= 2,000,000 exact joins for that demand.
```

For the smallest cone satisfying these gates **and complete compositional
congruence**, perform one dry-run projection:
map retained exact derivations and obligations into introduce/forget/join
bags, count actual signatures, and replay a bounded sample of join guards.
This validates the cost model; it is not a completeness search.  If no cone
passes, retain the smallest typed wide interface instead.

---

## 8. Entry handling and absorption

Any coordinate demand hit must replay from the literal signed block-26 root,
including every derivation context, resource/collision guard, goal partition,
and exact demanded `TermKey`.  Then:

1. compose only its finite junction transport component;
2. derive the resulting live core and actual deficit;
3. invoke the existing flexible-fringe closure only if the core has the
   required three disjoint goal pairs and genuinely flexible profiles;
4. reconstruct literal rank-one factors; and
5. check all 729 Brent equations.

A demand hit is not itself a 23-term algorithm.  An abstract endpoint hit is
not a coordinate hit.  A closure failure applies only to its exact fixed
core and boundary.

If there is no hit, produce the minimum observed missing interface cut:
literal endpoints, overlap profiles, goal/resource guards, and the exact
demands it blocks.  Candidate widening is sized against this cut only.

---

## 9. Finite widening controls

At the end of the campaign, query the read-only support tables to compare
which minimum missing cuts are covered by:

1. target-restricted weight-four `221` supports;
2. target-restricted weight-three `211` supports;
3. the separate weight-four `211` sizing control; or
4. none of these declared local shells.

Report cut coverage, unique supports, stabilizer orbits, relation weight, and
the estimated affine-variable/class workload, but enumerate no signing
fiber.  Select the smallest measured shell that supplies the complete exact
typed cut.  There is no preset weight-four-first order: the expected
11,232 weight-four `221` records must be compared fairly with the expected
432 weight-three `211` records.  Weight-four `211` remains a separate control,
not a conflation of the two one-axis widenings.

The calibration of §4.3 is a negative control: if both broad shells have no
support-level direct entry, the selected Plan-17 shell must be justified as
an interface completion, not advertised as a direct-entry search.

---

## 10. Implementation phases

### Phase 0 — Replay and freeze

Replay all Plan-15 digests and populations, reconstruct the inclusive
feedback cursor, freeze `G15+`, snapshot the shared environment, and replay
the bounded weight-four/`211` support calibration without enumerating signs.

### Phase 1 — Resume the legacy demand lane

Build signed-term postings, reproduce the first 301,266 logical pairs, apply
the saved pair, complete the logical suffix with exact `U/I` classification,
and complete or advance the dense `I` transition agenda with literal replay.

### Phase 2 — Rebuild obligations and demand cones

Materialize all 1,440 raw `EntryObligation` rows, deduplicate without losing
provenance, build all 96 exact AND-hypergraph cones, and recompute base versus
`G15+` demand reachability.

### Phase 3 — Run demand-sliced closure

Resolve the three old joint-context priorities, the 339 old missing-source
priorities, learned promotions, and remaining obligations through the bounded
per-demand exact state agenda.  Preserve one frontier per incomplete cone.

### Phase 4 — Discover the lawful margin interface

Build `Q_eq`, propose `Q_app`, run indexed unary/parallel/meet/obligation/
absorption congruence refinement, and report operation coverage, compression,
split guards, member populations, and any exact unstable pair.

### Phase 5 — Measure separators and parser cost

Build `H_end` and occurrence-scoped `H_ctx`, compute and validate typed cuts
and decomposition bounds, and run the one-cone signature projection only if
the parser-license and complete-congruence gates pass.

### Phase 6 — Handle hits or size the missing cut

For each real coordinate entry, compose its transport component and invoke
typed absorption.  Otherwise bind the smallest missing interface and measure
weight-four `221` and weight-three `211` cut coverage and signing workload;
retain weight-four `211` as a separately labeled control.

### Phase 7 — Report and steer

Write `u3_plan16.md`, deterministic compact reports, exact frontiers, and
exactly one Plan-17 recommendation under §13.  Obtain three independent
reviews and fix every actionable correctness or scope finding.

---

## 11. Suggested module boundary

```text
plan16_records.py       strict checkpoint, obligation, cone, quotient, width records
u3_plan16_resume.py     G15+ registry, legacy worklist, postings, exact continuation
u3_plan16_cones.py      all-incidence ledger and demand-sliced AND closure
u3_plan16_quotient.py   margin signatures and future-congruence refinement
u3_plan16_width.py      context graphs, cuts, bounds, decomposition validation
u3_plan16.py            coordinator, hit handling, report, and steering
plan16_apoly_check.py   independent SymPy/NetworkX reconstructions
plan16_environment.py  read-only environment/repository snapshots
test_plan16_*.py        focused replay, mutation, graph, and scope tests
u3_plan16.md            measured result and exactly one next recommendation.
```

The split is advisory.  Reuse Plan-15 producers directly and keep new code
small when a shared invariant makes that clearer.

---

## 12. Shared `apoly` environment and independent checking

Use `/home/ogi/github/poly_complex/SETUP.md` exactly as in Plans 9--15.  The
neighboring repository and all its environments are shared read-only
resources.  The principal command is

```text
/home/ogi/miniforge3/bin/conda run --no-capture-output -n apoly \
  python -B -m unittest -v test_plan16_apoly.py
```

The independent checker should use SymPy and NetworkX to:

- rebuild the signed feedback sides and a spread sample of exact transitions;
- reconstruct the legacy prefix/cursor without importing the Plan-16 result;
- independently compute `U/I` posting populations and gap-free accounting;
- rebuild all demand hyperarcs with AND semantics and the obligation ledger;
- independently rebuild the complete indexed operation-signature ledger for
  every class claimed stable, recompute each refinement split and final class
  assignment, and replay every recorded distinguishing guard; samples are
  sufficient only for expensive factor expansion, never for congruence;
- verify cuts and decomposition coverage/running intersection;
- reconstruct width and interface-signature histograms; and
- compare `apoly` package and neighboring-repository snapshots before/after.

Do not install, upgrade, fetch, edit `/home/ogi/github/poly_complex`, or write
cache data into it.  Concurrent neighboring changes remain separately
reported and are never attributed to Plan 16.

---

## 13. Terminal steering rules

Choose exactly one principal Plan-17 scope from live evidence.

### A. A coordinate demand entry closes to a candidate

Stop broad exploration, independently replay the smallest entry/transport
component and its absorption result.  If it yields 23 terms, Plan 17 is
independent validation, orbit placement, and rigidity analysis.  Otherwise
Plan 17 studies the smallest exact core/fringe obstruction.

### B. A `G15+` cone is narrow and passes the license probe

Plan 17 implements a bounded nice-tree parser only on the named demand cones,
using exact `Q_app` states and the measured row/join budgets.  It does not
become a generic parser over every support word.

### C. A closed in-scope cone names a smallest new local shell

If all relevant Plan-16 lanes for the cone are complete, compare cut coverage
and estimated signing work for target-restricted weight-four `221` and
weight-three `211`.  Plan 17 enumerates affine signings only on the smallest
cut-incident shell that supplies the full typed interface.

### D. Neither one-axis shell supplies the cut

Use the uncovered literal ports to redesign the interface grammar or name a
separately justified compound widening.  Do not silently fall through to the
weight-four `211` control.

### E. A learned relation promotes a control demand

Explore the newly opened finite component on the same alphabet before any
widening.

### F. The quotient does not compress or a typed separator stays wide

Use the recorded distinguishing guard or smallest wide interface to redesign
the grammar/interface representation.  Do not respond by raising a global
chart cap or by building an unlicensed tree parser.

### G. A finite frontier remains

The affected cone or operation stays `unknown`.  Plan 17 resumes that exact
frontier or improves its exact index.  No same-alphabet absence, rank-23
absence, generation, or confluence follows.

---

## 14. Acceptance checks

Plan 16 is complete only when:

1. all inherited Plan-15 digests and exact populations replay unchanged;
2. worklist ordinal 301,266 resolves to the published inclusive pair and the
   pair is actually applied first;
3. the reconstructed logical prefix and complete logical suffix are disjoint
   and gap-free, and the `I` transition agenda is a dense ordered prefix with
   its own inclusive next cursor;
4. every `U-I` bulk rejection agrees with the literal transition's first
   exact-source guard, and every `I` pair strictly preceding the inclusive
   first-unvisited transition cursor receives a full replay; the published
   Plan-15 boundary pair remains the separate one-time control replay;
5. learned production IDs use an extended interface registry, with exact
   resources, components, factors, and zero boundaries replayed;
6. all 1,440 exact incidences have raw records and exactly one recomputed
   disposition, while deduplication retains all provenance;
7. all 96 demands have base and `G15+` cone records, with the original
   30/66 split reproduced and learned promotions explicit;
8. every reachability and application test enforces all-required-source AND
   semantics on full signed `TermKey`s;
9. each incomplete demand cone retains its own exact first-unvisited cursor;
10. `Q_eq` never authorizes application, every `Q_app` member remains an
    inseparable witness, and any claimed compositional quotient passes finite
    future-congruence for unary, parallel, meet, obligation, and absorption
    observations on the declared domain;
11. a boundary, sign, orientation, goal-pair, anchor, exposed-port, resource,
    multiplicity, or provenance mutation either splits the quotient class or
    reaches the intended rejection gate;
12. every separator and decomposition is independently validated, and every
    exact/heuristic width label states the correct authority;
13. parser width, interface-domain size, `tw_core`, `w_corr`, and `cw_TN`
    remain separate recorded coordinates;
14. every coordinate hit reconstructs the signed block root and demand before
    transport/absorption, and any final candidate checks all 729 equations;
15. the weight-four `221`, weight-three `211`, and weight-four `211` controls
    enumerate no affine signs and license only the smallest cut-scoped next
    experiment supported by coverage and estimated workload;
16. focused Plan-16 tests, relevant inherited Plan-15/14 tests, and the
    read-only `apoly` checks pass without a neighboring-project write; and
17. three independent reviewers accept the resume/cone layer, the
    quotient/width layer, and the scientific claims/steering respectively.

Required mutations include cursor off-by-one, reordered feedback production,
signed-demand flip, column-only posting collision, missing AND prerequisite,
forged bulk rejection, omitted learned-registry row, cross-member provenance
mixing, hidden exposed term, goal-pair flattening, resource-history deletion,
missed re-enqueue after a depth-lowering provenance merge, bad separator
membership, uncovered factor scope, broken running intersection, and false
exact-width labeling.

---

## 15. Research meaning

Plan 16 turns Plan 15's broad finite frontier into a typed explanation:

```text
authenticate the old cursor
    -> finish logical demand feedback by exact multiway joins
    -> rebuild every exact entry obligation over G15+
    -> close states demand by demand rather than margin first
    -> learn which margin data can truly be hidden
    -> measure the literal root-to-demand interface
    -> choose one justified next mechanism.
```

The most valuable negative result is not “no hit under another cap.”  It is a
small exact missing cut together with the reason it cannot yet be filled.  The
most valuable structural result is not “treewidth looks low.”  It is a
validated decomposition whose exact interface-state population makes a
bounded parser credible.  Either outcome is enough to steer Plan 17 without
confusing more enumeration with better architecture.
