# Plan 29 — turn equal-state ambiguity into one tested grammar extension

> **Campaign scope.**  Compress the exact Plan-28 chart into its canonical
> finite relation basis, determine which generators are genuine local gadget
> rewrites rather than presentation aliases, query the smallest already
> certified signing shells against the 12 missing target ports in the eight
> grammar-hole demand fibers, and test one
> minimal justified addition at the two informative causal frontiers.
>
> **Scientific stopping point.**  Stop when the campaign has answered, by an
> exact witness or a complete bounded census, (i) whether the relation basis
> contains an operational rewrite, (ii) whether the `c0/221` shell supplies a
> missing port, and (iii) whether the smallest admissible addition changes a
> frontier guard.  That is enough evidence to choose Plan 30 without another
> broad search.
>
> **Hard exclusions.**  Do not resume Plan 27, scan its population tables,
> rerun the Plan-28 timed search with a larger global budget, admit a fourth
> supplier away from the one named frontier, enumerate `211`, `111`,
> weight-four, or native-U3 relations, or infer rank 23 from an abstract
> equality.

---

## 1. Why this is the next experiment

Plan 28 established an exact causal port calculus but measured a mismatch
between its live alphabet and the selected `d602` interfaces.  Its frozen
artifact has SHA-256

```text
b52fa4ce51389d073e5c4aaab21cb01eda0e321554ce183e925d4711f1e0923c
```

and contains:

```text
15 demands / 75 selectors
3,342 distinct chart terminals
236 exact-state fibers
3,106 redundant preimages beyond one root per fiber
45,739 possible same-fiber pairs
20,000 checked pair differences before the quadratic ambiguity cap
40 grammar-hole selectors over eight demand fibers and 12 exact missing ports
35 resource-limited selectors
0 coordinate-applicable chart states.
```

The quadratic pair list is the wrong object.  In a fiber with `n`
presentations, any spanning tree has `n-1` edges and generates every pair
difference by a unique signed path.  Across the chart this requires exactly
3,106 generators.  The open question is not whether those abstract
differences exist; it is whether cancellation leaves a typed local operation
that can be used in a coordinate context.

Plan 28 also identified two much better tests than a longer global scan:

1. frontier
   `976b9d732d5251b69fe076d2d7b3e67ef65361c96fcffbe272d13cb95a87d395`
   is exterior-closed but fails execution order, collisions at columns
   `24763` and `61348`, and `R2`; its next port has one exact consumer; and
2. demand
   `8fb29701dd331a0ecb887676384a042ff528a2184b4fb39495ae38b61c315af7`
   has a collision-free, `R2`-ready three-supplier frontier whose sole open
   witness has eight selector-admissible producers and 1,165 queued states.

The first tests one justified fourth node.  The second tests search order at
unchanged depth.  Neither licenses a global depth increase.

---

## 2. Frozen inputs and noninterference

Bind, before doing new work:

- repository commit
  `655ac6e725b74ccd5aaa3eaa8e18c56cf6c45c61`;
- the Plan-28 artifact and its independent report;
- the compact 15-demand/75-selector handoff;
- paused Plan-27 commit
  `bb6def84fd6dcb9a062a76675f8f1261ae218994`;
- the complete 240-row Plan-26 minimum-overlap signing shell;
- only as a fallback, the 3,000 exact signed weight-three atoms at `c0` and
  18,000 at its six ordered `221` neighbors; and
- Environment A described by
  `/home/ogi/github/poly_complex/SETUP.md`.

Plan 27 remains producer-complete/checker-incomplete.  Plan 29 may rebuild the
finite repository object graph and use immutable metadata queries, but it may
not start a schedule, producer, replay, analysis, or checker campaign, read a
Plan-27 population table, or invoke a legacy bulk loader.  Record the
neighboring repository's HEAD, status, diff, setup hashes, interpreter, and
package inventory before and after the run.  The neighbor is read-only.

All new outputs live under `artifacts/plan29` or in Plan-29 source, tests, and
reports in this repository.

**Phase-0 gate:** Plan 28 replays, all frozen counts and named frontier guard
vectors match, no Plan-27 campaign process is live, and Environment A is
cleanly bound.

---

## 3. Canonical exact relation basis

### 3.1 Fibers and edge weights

Reconstruct all 3,342 terminals and 236 exact-state fibers directly from the
frozen artifact.  Evaluate all 45,739 same-fiber edges, but retain only a
deterministic minimum spanning tree in each non-singleton fiber.  Use an
intrinsic symmetric edge key, in order:

1. number of noncommon operation nodes after cancelling identical node IDs;
2. literal required/produced symmetric-difference size after common-term
   cancellation;
3. union support-column and interface footprint;
4. absolute cost and peak-weight difference; and
5. the ordered endpoint IDs.

The endpoint-ID component makes the result unique without asserting that the
ID order has mathematical meaning.  Kruskal's algorithm is sufficient at
this size.

### 3.2 Literal reduction and typing

For each of the 3,106 tree edges, cancel the common target operation and every
identical supplier operation.  Expand the residual operations into literal
rank-one sides.  If left and right residual operation multisets are `L` and
`R`, the candidate network equality is

```text
L.required + R.produced = L.produced + R.required.
```

Cancel identical literal terms again and replay the remainder in all 729
coordinates.  Keep the residual node multisets even when their net literal
boundary cancels completely: this can be a genuine network exchange or a
removable closed loop.  Classify the result as exactly one of:

- `presentation_alias`: the residual node multisets have identical complete
  operation semantics and differ only in identity or provenance;
- `target_scoped_relation`: a target operation remains, so the equality is
  not a reusable supplier rule;
- `typed_local_relative_relation`: distinct target-free residual networks
  with complete literal interfaces in both directions; or
- `context_blocked_relation`: exact and target-free, but its ownership,
  resources, cooutputs, or interface cannot be transported into either named
  context.

This classification is intentionally stricter than Plan 28's
`nontrivial_critical_pair`, which distinguished presentation semantics but
did not claim a reduced local gadget relation.

### 3.3 Spanning proof and orientation

Check that every old Plan-28 ambiguity joins vertices in one reconstructed
fiber and decomposes along the unique tree path.  For every possible pair,
verify path connectivity and the telescoping endpoint identity without
serializing all pair relations.

The forest is stored undirected.  Equal-state fibers fix external boundary,
deficit, missing-source counter, decoder bag, and `R2`; those coordinates
cannot honestly orient an edge before it is placed in a host.  A tree path is
an algebraic telescoping device, not an executable sequence: intermediate
vertices may be inapplicable even when the synthesized direct endpoint
replacement is applicable.

Provide an on-demand operation

```text
synthesize_relation(item, source_preimage, target_preimage)
```

which follows the unique tree path, telescopes signed node effects, cancels
exactly, and returns the direct endpoint network relation.  It never adds
that relation as a free supplier.

Operational orientation happens only after direct substitution into a
concrete host.  Use Pareto dominance, not a scalar heuristic.  The host defect
vector is

```text
(missing source multiplicity,
 blocked execution dependencies/SCCs,
 collision columns,
 R2 absent,
 supplier count,
 peak weight).
```

Orient a host-bound trial only when one resulting host weakly improves every
coordinate and strictly improves at least one.  Preserve both directions when
the results are incomparable.  Scores may order work; they may not delete an
incomparable state.  Record `strict_dominance`,
`guard_priority_tradeoff`, `cost_only`, or `canonical_tie` separately from
the undirected basis edge.

Also enumerate support-minimal supplier-node submultisets with zero complete
effect.  Such a loop is a deletion/normalization rule only when the entire
node multiset is already present in a host; it must never become an
`empty -> loop` production.

**Phase-1 gate:** exactly 45,739 edges were evaluated, exactly 3,106 basis
edges were retained and replayed, all old ambiguities factor through the
basis, and every edge has an explicit reduction class and orientation state.

---

## 4. Complete incidence census at the missing ports

### 4.1 Demand set

Extract the complete missing multisets, not only the first unresolved witness
reported by each frontier.  The eight `grammar_hole` demand fibers contain 12
distinct exact witnesses: eight `222`, two `221`, and two `122`; ten are
junction terms and two are margin terms.  Full `TermWitness`
equality—column, coefficient entries, factors, spatial class, profile, and
digest—is the join key.  A support or column coincidence is counted
separately and rejected.

First query both sides of the 3,106 relation-basis generators.  This measures
whether Plan 28's own ambiguity can change the live port alphabet.

### 4.2 Smallest certified shell ladder

If the basis supplies no admissible local production, inspect the complete
240-row Plan-26 minimum-overlap signing shell that originally generated the
15 target-facing relations.  Its support-only complement was excluded from
the Plan-28 target grammar, but it is already exact signed mathematics.

Define `H` as the 12 witnesses above and retain a row exactly when:

```text
d602 is absent as a literal witness,
endpoint_disposition == support_only,
and the produced side intersects H.
```

Compile both orientations and group reversal pairs without identifying
distinct full witnesses at a shared column.  Then pair two primitives only
across one exact private seam.  In particular, the two private witnesses
`p` and `q` at column `61348` remain distinct from each other and from
`d602`.

This is shell level `L1_plan26`.  Only if it fails to cover the demanded
ports may the campaign query the broader inherited atom ladder:

```text
L2_c0:   3,000 exact signed weight-three atoms at c0
L3_221: 18,000 exact signed atoms at the six ordered 221 neighbors.
```

Every primitive and composite is replayed as an integral zero relation.  For
each exact demanded term on either side, orient the relation to produce it and
retain every other literal term as a physical prerequisite or cooutput.
Preserve schedule ordinal, local atom/signing provenance, direction, private
seam, expanded primitive cost, columns, spatial/profile types, and exact
operation digest.  A two-primitive macro has causal height two and scientific
cost two even when stored compactly.

The production catalog and a target-inclusive joint realization are separate.
If two primitives have a transient collision but their complete composition
with the designated target relation cancels it exactly, admit the fused object
only after replaying all primitive and target equations together.  Never
pretend the colliding sequential path executed.

Run `L2_c0` or `L3_221` only if the preceding level produces no
context-useful coverage.  A hit is context-useful only if the complete
oriented operation can enter at least one affected selector or named
frontier; a bare target-term occurrence is still reported as
`exact_port_hit_no_improvement`.

At most one production family enters the live grammar.  Choose it by:

1. lowest shell level;
2. most distinct missing ports supplied;
3. smallest literal side, support footprint, and interface width; and
4. stable identity.

Do not infer an orbit family.  Unless transport is replayed on every admitted
member, add only the literal atom orientations actually checked.

**Phase-2 gate:** all 240 Plan-26 rows are classified; every primitive,
reversal pair, private-seam composite, and admitted target-inclusive joint
replays coefficientwise; later shell levels are either complete or skipped
for a recorded positive reason; every exact and support-only incidence is
counted; and no `211`, `111`, weight-four, or native U3 row was visited.

---

## 5. Focused operational experiment

### 5.1 Relation applications

Before search, try every typed basis generator and selected shell production
directly at the two named frontiers.  Application requires:

- exact required occurrence multiplicities;
- a causal execution schedule, not merely net tensor equality;
- owner and protected-anchor preservation;
- selector membership and resource uniqueness;
- no collision with untouched columns;
- physical cooutputs present as produced occurrences;
- peak ceiling and `R2`; and
- literal reconstruction of the resulting state.

Allow at most two relation applications in one state.  A failed contextual
lift records its first failed guard.

### 5.2 Strongest new-shell activation

Among complete private-seam covers, select the smallest demand-facing joint
by the ordering in §4.2.  The campaign-design probe identifies demand
`b4789152d1d0ca3f1c5d41788e9d9cd039dd4bf1e6f7c5bba5ef1f24c77c8994`
as the first bounded test: its two primitives share one private `p` seam and
formally cover its two missing ports, but their standalone composite has a
transient same-column collision.  Rebuild and verify the target-inclusive
atomic joint rather than accepting that sequence.

Query the frozen fixed-service posting only for the joint's remaining source
port.  Visit every selector-admissible exact producer—expected count two—and
recompute the complete guard vector.  If the joint replaces the original two
ports by one downstream port but increases supplier cost or leaves `R2`,
record the exact causal deficit reduction as a `guard_priority_tradeoff`; call
it a strict operational improvement only if the complete Pareto vector in
§3.3 dominates.  In neither case call it a bridge.

### 5.3 Clean-shell completion

For demand `8fb297...`, exhaust a deterministic best-first schedule at the
original three-supplier bound.  Begin with the eight exact admissible
producers of witness `7f8b17...`; retain the Plan-28 Pareto frontier rather
than regenerating unrelated states.  The schedule ends by queue exhaustion or
an explicit deterministic state/application cap, not by an unqualified
wall-clock prefix.

### 5.4 One fourth-node test

For frontier `976b9d...`, append only its unique exact consumer of witness
`1afaf1...`.  Recompute execution SCCs, both collision columns, source state,
`R2`, owners, resources, peak, and full literal effect.  If that node exposes
one of the selected shell productions, permit the selected production as the
same campaign's second relation application; never add a fifth operational
supplier.

### 5.5 Impact-partitioned 75-selector disposition

Do not rerun 75 timed searches.  Compute exactly which selector classes gain
a new posting or contextual rewrite.  Rerun only those affected classes.
Carry an unaffected Plan-28 disposition forward only with an equality proof
that its admissible producer/consumer postings and reachable declared states
are unchanged.  The output still accounts for all 75 selectors, separating
fresh outcomes from proven-unaffected inherited outcomes.

### 5.6 Endpoint replay

Only an execution-ready candidate enters source, `d602`, collapsed signed-K4,
and 729-coordinate endpoint replay.  A complete route requires all four.  An
abstract relation, exact port hit, improved guard vector, or source-ready
prefix is reported at that actual level.

**Phase-3 gate:** both named frontiers have complete bounded dispositions,
all affected selector classes were rerun, all unaffected classes have a
checked impact proof, and every positive level has its required literal
replay.

---

## 6. Boundedness and controls

Use one worker and Environment A's pinned Python.  Hard limits are:

| quantity | limit |
|---|---:|
| whole campaign safety time | 90 minutes |
| named-frontier work | 10 minutes each |
| soft / hard RSS | 4 GiB / 8 GiB |
| terminals / fibers | 3,342 / 236 |
| evaluated / retained basis edges | 45,739 / 3,106 |
| Plan-26 signing rows | 240 |
| fallback shell atoms | 21,000 |
| incidence rows per demanded witness | 4,096 |
| relation applications | 50,000 |
| live states per named frontier | 50,000 |
| relation applications per state | 2 |
| suppliers | 3, except exactly 4 at `976b9d...` |
| artifact bytes | 512 MiB |

Deterministic queue exhaustion, not elapsed time, supports a scoped miss.
Crossing a time, state, incidence, application, memory, or artifact limit is
`budget_exhausted/unknown` and preserves the first unvisited cursor.

Required controls are compact and mathematical:

1. reproduce the Plan-28 IDs, counts, two frontier guard vectors, candidate
   counts, and queued counts;
2. replay every tree edge and factor the old ambiguity set through tree paths;
3. verify that basis edges remain network 2-cells and are never admitted as
   free supplier nodes;
4. reproduce the Plan-26 design-census oracles: 12 demand-facing directed
   rows, eight reversal classes, 16 orientations, one producer per missing
   witness, then 26 directed / 13 undirected private-seam composites, of
   which 24 produce a hole and 22 pass the isolated exterior column check;
5. retain incomparable Pareto states and apply one known relation in both
   directions at its true endpoint;
6. reject mutations of sign, multiplicity, direction, private seam, owner,
   selector,
   resource, collision, target provenance, cooutput, cost, field, and
   interface;
7. if reached, reproduce the Plan-14 `3,000 + 18,000` source split and its
   24 abstract / 0
   coordinate-applicable junction control;
8. reject every support-only port match;
9. replay the block-26, sheared-block, corpus, and flexible 729-coordinate
   controls without promoting them to productions; and
10. force each resource exit in a small test and require `unknown`.

---

## 7. Records, checker, and report

The artifact records:

- the frozen-input and environment snapshots;
- all fiber vertices and 3,106 basis edges, including reduced literal sides,
  class, Pareto orientation, and path-parent data;
- the 12 demanded witnesses in eight fibers and complete
  basis/Plan-26/fallback-shell incidence summaries;
- every retained literal shell production;
- the two named-frontier application/search traces and closest states;
- the 75-selector impact partition and dispositions;
- positive endpoint replays, if any;
- resource cursors and measurements; and
- exactly one Plan-30 recommendation.

The independent checker rebuilds these objects from inner rows, recomputes
all digests and exact sums, checks the spanning property and incidence
completeness, replays each operational application, and compares the sole
decision.  It may use frozen repository compilers but not Plan-27 population
tables.  The serialized artifact must have a fail-closed artifact-plus-
repository replay command.

Write `u3_plan29.md` around what was learned, including negative scope and
the exact next cursor.  Hashes bind records but never replace the literal
checks above.

---

## 8. Outcome vocabulary

Record orthogonal statuses:

```text
basis_incidence  = none | abstract_hit | typed_local_hit
context_lift     = not_attempted | applicable | blocked
extension_level = none | L1_plan26 | L2_c0 | L3_221
search_status    = complete | budget_exhausted | invalid
```

The final scientific disposition is exactly one of:

```text
complete_route
applicable_bridge_endpoint_open
strict_operational_improvement
exact_port_hit_no_improvement
context_blocked_relation
finite_incidence_hole
scoped_exhaustive_miss
budget_exhausted
incomplete_error
```

`finite_incidence_hole` describes a completed declared alphabet only.
`scoped_exhaustive_miss` requires complete deterministic traversal.
`budget_exhausted` is unknown.  None is an algebraic deficiency without a
separate proved separator.

---

## 9. Exactly one Plan-30 recommendation

Choose the first applicable branch after all required controls and checks:

1. incomplete campaign:
   `plan30_finish_relation_operationalization_pilot`;
2. complete route:
   `plan30_finalize_and_generalize_relation_guided_route`;
3. applicable bridge with open endpoint:
   `plan30_solve_post_relation_endpoint_frontier`;
4. strict operational improvement:
   `plan30_complete_oriented_relation_grammar`;
5. exact shell port hit without improvement:
   `plan30_classify_minimal_port_hitting_production`;
6. resource exit and no stronger positive:
   `plan30_optimize_bounded_relation_search`;
7. complete context failure concentrated at one guard:
   `plan30_build_context_lift_for_dominant_guard`;
8. complete Plan-26 and fallback-shell incidence exclusion:
   `plan30_advance_relative_shell_to_211`; or
9. complete scope with no useful relation signal:
   `plan30_leave_d602_relation_basis_lane`.

The recommendation is a consequence of the measured result, not selected in
advance.

---

## 10. Acceptance boundary

Plan 29 succeeds when:

- all phases and controls are complete or carry explicit resource cursors;
- the 3,106-edge basis and its interpretation are independently reproduced;
- all 12 missing ports in the eight demand fibers have a complete declared
  incidence disposition;
- the two named frontiers and all 75 selector classes are accounted for by
  fresh search or checked nonimpact;
- every claimed positive object replays at its stated level;
- Plan 27 and Environment A remain unchanged;
- algebra, composition/search, and scientific-interpretation reviewers accept
  the artifact and report; and
- the committed report emits exactly one justified Plan-30 recommendation.

Success does not require a bridge.  A complete proof that the Plan-28
ambiguities reduce to context-only aliases together with a complete declared
shell port exclusion would be equally valuable: it would show exactly which next
interface shell is needed, rather than hiding the absence behind another
large timed search.
