# Plan 21 — Owner-preserving boundary-fiber constructors for the named repair port

> **Status:** first implementation scope after Plan 20 completed the exact
> support-effect census around all 288 weight-25 economy endpoints and chose
> Decision H: one registered repair direction is missing one exact signed
> source occurrence in a named state.
>
> **Active locus:** source future
> `00073c6b5abf48f49c978f01c16454c8e873d2a84ece326856a335e271f4d29a`
> in component
> `7a83d0bc23ef910d58966ffd9a0f542d67fc4d320f4bf00b02ce88a4b9a28684`;
> target transport
> `0b3324256e5481cc2f822f7cdbbd6b9a9e159d26a8a6c233f6a7853aaeafb79a`;
> registered zero-boundary repair direction
> `86ec7b1ff8f653df2469c934acd82017a4b176b6e5540526a40e7105fb51a704`;
> the inherited Plan-15 boundary fiber and Plan-15/16 exact zero relations;
> and the exact order-six action of `H_root` only after one literal
> representative succeeds.
>
> **Purpose:** decide whether the missing full factor witness can arise from
> a small, exact, owner-compatible relative presentation that is genuinely
> new after internal cancellation.  The useful object is not the dictionary
> column by itself.  It is a closed external equality that can be applied in
> the named source and then composed with the registered repair direction.
>
> **Expected steering boundary:** stop after the existing constructor cycle
> and all of its normal forms are classified, the inherited exact
> zero-relation cone is closed, the complete target boundary fiber is parsed
> through the first signed three-leaf layer with bounded unary closure, and
> either one novel source-applicable constructor has entered Plan 20's
> critical-pair machinery or the smallest remaining literal cut and next
> local shell are named.  This is enough evidence to choose Plan 22.
>
> **Hard stop:** no repeat of Plan 20's 614,304-row effect census; no search
> over all 288 endpoints; no ambient relation BFS; no unrestricted `2^19`
> parser; no raw nonzero-boundary arrow applied as a coordinate operation; no
> column-only or support-only source match; no second new generator orbit; no
> simultaneous widening of overlap type, weight, and coefficient domain; no
> coefficient solve unless `V` is empty; and no rank-23 absence, global
> generation, or confluence claim.

---

## 1. The correction to Plan 20's handoff

Plan 20 correctly localized a one-source hole, but the shortest apparent
constructor is algebraically circular.  Give names to the three exact
rank-one tensors involved:

\[
\begin{aligned}
A&=T_{61213}
  =(e_3+e_4)\otimes(e_0-e_2)\otimes(e_0+e_5),\\
m&=T_{61933}
  =(e_3+e_4)\otimes(e_2+e_5)\otimes(e_0+e_5),\\
T&=T_{61348}
  =(e_3+e_4)\otimes(e_0+e_5)\otimes(e_0+e_5).
\end{aligned}
\tag{1.1}
\]

The factor-line identity is

\[
                     A+m=T.
\tag{1.2}
\]

The named source contains the full positive witness `m`, with literal owner
`seed:0:61933`.  It contains neither `A` nor `T`.  The required witness `T`
has digest

```text
2618081b881117eb4b9cf87c6d7a6ba9728977a71888cd8bee6adfb361e73206
```

and the missing witness `A` has digest

```text
1bdda8ff349c5223b8afc4a289cf0b3c124c0356cc47e360e696962323cfb1e2
```

The `TermKey` of `T` is the Plan-20 row

```text
(61348, ((243,+1),(248,+1),(288,+1),(293,+1),
         (324,+1),(329,+1),(369,+1),(374,+1)))
```

but every Plan-21 comparison binds the factor-action class and its resolved
literal `TermWitness`, not merely these eight entries.

### 1.1 The target open presentation

Let `E266` and `E374` denote the two residual goal singletons, at dictionary
columns `6170` and `8330`.  The target transport is the exact relative
presentation

\[
                 E_{266}+E_{374}+A \rightsquigarrow T
\tag{1.3}
\]

with nonzero boundary

\[
b=((261,1),(288,1),(293,1),(342,1),(347,1),(369,1)).
\tag{1.4}
\]

It is not an equality of decompositions and cannot be applied by itself.
The primitive open molecule on the same goal pair is

\[
                 E_{266}+E_{374}\rightsquigarrow m,
\tag{1.5}
\]

with exactly the same boundary `b`.  Subtracting (1.5) from (1.3) gives the
zero-boundary factor-line equality (1.2).  This identifies the missing
source as a junction summand refining an already-live deficit-one seed, not
as an arbitrary column-synthesis problem.

### 1.2 Why constructing `T` is not enough

The chosen repair direction is

\[
T\longrightarrow
T_{37855}+T_{39880}+A+T_{61843}+T_{62171}.
\tag{1.6}
\]

The frozen 516-row registry contains exactly three producers of `T`.  Phase
1 must rebuild and normalize their composites with (1.6):

| producer followed by (1.6) | normalized external equality |
|---|---|
| `289508ca...` | identity |
| `54b49a5c...` | existing `2 -> 2` relation `0a9dbacd3219d9f9a581ae3d1c5e970a441c90bd9aacc14feebeb78bbfda42d3` |
| `9b012428...` | existing `1 -> 4` relation `37baabcc507228eaf2f8c62d12b0ae9116a19fc9e6c510ed9dfaa3f62ac9e832` |

The last row is exactly

\[
m\longrightarrow
T_{37855}+T_{39880}+T_{61843}+T_{62171},
\tag{1.7}
\]

also represented by forward macro `734e745a...`.  Plan 20 already replayed
these nontrivial external effects and found them defect-inert.  A constructor
is therefore useful only if its **normalized external equality** is new in
the source context, retains the resources needed by the repair, or couples
nontrivially to the economy edge.  A derivation that merely materializes an
internal `T` and then cancels back to (1.7) is not a discovery.

---

## 2. Exact objects and three separate notions of reachability

### 2.1 Witness identity

Use three deliberately distinct keys:

1. `TermKey = (column, signed sparse entries)` for exact tensor equality;
2. `WitnessClass`, the rank-one factor gauge class determined by all three
   literal factors; and
3. `LiveOccurrence = (resolved TermWitness, owners, origin)` for coordinate
   application.

Term posting and conservative hypergraph closure may use `TermKey`, but every
candidate operation must resolve every endpoint to a full `WitnessClass` and
then to the registry's literal representative before it can be applied.
Different raw factor gauges in inherited Plan-14/15 objects are resolved,
not hashed into fictitious new terms.  An unresolved or inconsistent gauge
stops that candidate.

### 2.2 Three reachability labels

Every result says which of the following it establishes:

- **endpoint-reachable:** an all-prerequisite AND closure derives the exact
  endpoint in a context-free over-approximation;
- **abstract-presentable:** a closed relative parse supplies a replayable
  zero-boundary external equality; or
- **coordinate-applicable:** the equality's complete sources, owners, anchor,
  goal, support-column, and collision context exist in the named state.

An SCC in a projected term graph establishes none of these by itself.  A
preliminary **lossy** diagnostic that erased signs to columns and symmetrized
equalities put 1,232 columns in the component containing `A`.  Rebuilding the
correct directed graph on exact signed `TermKey`s reduces the relevant SCC to
38 terms, only one of them initially live.  The frozen 516+138
all-prerequisite closure has layers `32,4,5,0` and a 66-term fixed point; it
reaches 16 terms of that SCC, but still supplies no grounded producer of `A`
or `T`.  Plan 21 binds all three counts to expose the projection error;
neither connectivity number is a constructor.

### 2.3 External normal form

A composed presentation is reduced by:

1. expanding every literal factor tensor;
2. putting every endpoint in the resolved witness gauge;
3. canceling identical internal occurrences with multiplicity;
4. separating external required and produced multisets;
5. rejecting an empty side unless the result is the identity control;
6. checking the complete coefficientwise equality in 729 coordinates; and
7. indexing the resulting oriented side pair against all inherited exact
   operations and already measured Plan-20 effects.

The normal form retains the parse DAG, owners, and resource history as
provenance.  Those fields can distinguish applicability but cannot turn an
old external equality into a new mathematical operation.

---

## 3. Phase-1 constructor absorption quotient

Build the complete backward producer AND/OR slice for `A` and `T` in the
frozen Plan-20 alphabet:

```text
516 directed exact relations
138 exact terminal macros (99 active + 39 inactive)
96 open transports as boundary-bearing records only
```

The quotient records:

- every producer of `A` and `T` by full witness;
- its exact prerequisite set and which prerequisites are live;
- all hypergraph SCC memberships, with groundedness kept separate;
- each producer followed by direction `86ec...`;
- its reduced external equality and inherited-operation aliases; and
- its exact source-context effect when that external equality is already
  executable.

Expected regression populations from preliminary replay are:

```text
T producers in 516                         3
A producers in 516                         3
exact directed A/T SCC terms              38 (1 live)
exact SCC terms in the AND fixed point     16
frozen 516+138 AND fixed point             66 (layers 32,4,5,0)
best T producer missing sources             1 (A; m is live)
grounded producer for A                     0
novel producer->repair normal forms         0
```

These numbers are checked, not substituted for live reconstruction.

### 3.1 Protected owner/resource ledger

For every old `V` cell, reconstruct which literal source occurrences and
owners contribute to its current multiplicity.  In particular, bind the
three target-shadow cells `(288,293,369)` and the occurrence `m` owned by
`seed:0:61933`.

For a candidate constructor record:

- protected live occurrences consumed;
- identical occurrences restored with the same owners;
- owner unions transferred to genuinely new terms;
- the complete before/delta/after incidence vector; and
- whether the apparent repair survives after the constructor and (1.6) are
  normalized together.

Consuming `m` and then counting the footprint of its replacement as if `m`
had remained is the known absorption error.  Such a row may still be an
exact operation, but it is classified as an absorbed or context-changing
constructor unless the full replay demonstrates a different strict repair.

---

## 4. Close the inherited zero-relation cone before parsing open pieces

### 4.1 Tier Z1: complete Plan-15 zero alphabet

Use all 20,736 orientations of Plan 15's targeted zero relations.  Starting
from the 25 exact terms of the named source, compute the complete monotone
all-prerequisite endpoint closure.  This is an over-approximation: it ignores
owners and collisions, so failure to reach `A` is a valid structural stop
for this alphabet, while reachability still requires coordinate replay.

Preliminary profiling gives the new-term layers

```text
9, 78, 97, 200, 185, 108, 18, 5, 1, 0
```

and a 726-term fixed point excluding both `A` and `T`.  It also finds no
reachable complete prerequisite set among the 15 Plan-15 producers of `A`.
Exactly five Z1 operations are initially source-ready: four replay
coordinatewise (one `25 -> 24` and three `25 -> 26`, all at peak 28) while
one is blocked by a repeated support column; none repairs or damages an old
`V` cell.  The implementation must reproduce or correct these values and
replay all initially source-ready operations directly.  No chart enumeration
begins until this fixed point and its complete producer cut are stored.

### 4.2 Tier Z2: learned `G15+` zero relations

Plan 16 added 10,244 learned exact zero relations.  Index them separately
from Z1, preserve their paired ambiguity derivations, and repeat the same
demand-sliced AND closure with

```text
Z2 = Z1 + the 10,244 learned rows.
```

This tier is existing project mathematics, not a newly mined generator
shell.  If it grounds `A`, `T`, or a complete producer prerequisite set,
coordinate-replay the shortest complete rank tier before using any open
presentation.  If it does not, retain the exact Z2 cut.  Do not rerun the
old 100,000-state Plan-15 coordinate chart or mine a second ambiguity pass.

Preliminary target-sliced profiling found that the complete 30,980-row Z2
zero alphabet has exactly the same 726-term fixed point and layer counts as
Z1: the learned rows add no producer of `A` or `T` and no new reached term in
this source.  Phase 2 must reproduce or correct this cheap registry/closure
control, but it must not restart Plan 16's global cones merely to confirm it.

### 4.3 Level order and completeness

The closure is deterministic and level-synchronous.  Rank derivations by

```text
(new-alphabet tier, maximum prerequisite depth, operation count,
 missing demand count, operation ID sequence).
```

All ties in a completed rank are retained.  A term reached only through an
ungrounded projected cycle remains unreached.  The producer cut for `A`
lists every exact producer, every missing prerequisite, and whether that
prerequisite lies outside the fixed point or only fails coordinate context.

---

## 5. The target boundary fiber

### 5.1 Freeze the complete one-boundary slice

The 8,946 inherited open Plan-15 presentations occupy 531 exact nonzero
boundary classes.  The class at `b` in (1.4) has exactly 35 presentations:

| kind | rows |
|---|---:|
| primitive open molecule | 1 |
| Plan-14 open variants | 32 |
| signed junction transports | 2 |
| **total** | **35** |

The raw target transport is grammar row `14319a4d...`; the primitive `m`
presentation is `05a782bc...`.  Rebuild every row from factors and retain its
goal pair, exact sides, boundary, overlap type, resources, and provenance.

Subtract every unordered pair in the fiber, giving all 595 same-boundary
ambiguity comparisons and both useful orientations of each nonidentity
external equality.  The 34 comparisons incident to the target transport are
the first demand tier.  Preliminary replay says the primitive comparison is
the unique one-source hole and reduces to `A+m -> T`.  It is represented both
by the directed transport identity `9b012428...` and by the Plan-15 exact-side
comparison `ec8cbf62...`; these are aliases of one mathematical equality, not
two constructors.  Every other target-relative row has at least two absent
sources.  This is a regression to verify, not a reason to omit the other 33
rows.

### 5.2 Signed three-leaf boundary skeleton

The first parse layer not represented by a pairwise boundary-fiber
difference has one target presentation and at most two other open
presentations.  Enumerate the exact signed boundary equations

\[
             b+s_1b_1+s_2b_2=0,
             \qquad s_1,s_2\in\{-1,+1\},
\tag{5.1}
\]

over all 531 boundary classes before expanding presentation variants.  This
includes `b=b1+b2` and `b+b1=b2`, not only a sum of positive arrows.  Trivial
pair cancellation padded by an inverse copy is excluded as coherence.

Preliminary indexing exhausted 564,984 signed class equations, found no
nontrivial solution to (5.1), and found no two positive correction boundaries
summing to `-b`.  Plan 21 independently replays this complete class-level
calculation.  If it remains empty, the three-open-leaf layer closes before
variant expansion and the absence is a precise boundary-syntax result, not a
global parser failure.

### 5.3 Bounded zero-relation unary closure

Pairwise fiber differences can still become applicable after exact
zero-boundary substitutions.  For each target-relative normal form, run
forward and backward demand-indexed unary closure using Z1 and then Z2:

```text
at most 2 zero-relation substitutions total
at most 3 open-presentation leaves
at most 8 external junction witnesses
at most 32 terms at the coordinate peak
target witness multiplicity exactly 1
fixed anchor untouched
```

The zero relations preserve the relative boundary; they never authorize an
open row as a coordinate operation.  The chart searches for a **closed
external equality** whose source is present in the named coordinate state
and whose produced side contains the full positive witness `T` after normal
form.

---

## 6. Two chart layers, one small kernel

### 6.1 Abstract item

An abstract constructor item stores

\[
I=(b,R^-,R^+,J,\ell,z,\pi),
\tag{6.1}
\]

where:

- `b` is the exact 729-coordinate boundary (zero for an executable
  constructor, `b` of (1.4) for a relative presentation);
- `R-` and `R+` are full external witness multisets after internal
  cancellation;
- `J` is the exact typed junction interface;
- `ell` is the signed open-leaf multiset;
- `z` is the ordered zero-relation substitution list; and
- `pi` is the complete parse DAG and provenance.

The equality key is `(b,R-,R+)` after witness-gauge resolution.  The
application key additionally retains resources, goal partitions, occupied
columns, and orientation.  Distinct derivations of one equality are kept as
ambiguity evidence without multiplying the mathematical operation.

### 6.2 Coordinate item

A coordinate item additionally stores:

```text
source future and exact live multiset
source owners and origins for every consumed occurrence
sealed-anchor binding
goal-pair and historical collision resources
protected-owner consumption/restoration
pre-normalization and normalized peak/final weight
full 729-cell source and result profiles.
```

It is admitted only when every external required witness is literally live,
the factor representative agrees, source owners are nonempty and exact,
produced columns do not collide after cancellation, the anchor is unchanged,
and the closed equality replays coefficientwise.

### 6.3 Novelty gate

Before a coordinate item can be selected:

1. compare its external normal form with every 516 relation, all 138 terminal
   macros, and every Z1/Z2 side pair;
2. if it is an alias, compare its source-context result with the already
   measured Plan-20 effect;
3. classify identity, known exact effect, known algebra with a new
   application context, or genuinely new external equality; and
4. require a strict repaired-old-`V` cell after the complete
   constructor-plus-(1.6) replay before calling it a repair gadget.

An old equality with a different parse history is scientifically useful as a
coherence witness, but it is not a new constructor family.

### 6.4 Deterministic budgets and cursors

Freeze the following ceilings before running the producer:

```text
open boundary classes                              531
target-boundary presentations                       35
same-boundary unordered comparisons                595
open leaves per item                                 3
zero-relation substitutions per item                 2
external junction witnesses                          8
coordinate peak weight                              32
retained abstract items                         100,000
retained coordinate items                        50,000
generated indexed joins/replays                  500,000
exact normal-form replays                         25,000
```

The last budget counts literal normal-form evaluations.  Parse-ambiguity
derivation multiplicity is reported separately and does not consume a second,
misnamed replay budget.

The fixed 35/595 populations are completeness obligations, not caps.  If a
runtime ceiling is reached, serialize the exact first unvisited agenda item,
the processed-prefix digest, and all rank-tied retained items.  Split/resume
must reproduce one-shot execution.  A capped lane is `unknown`.

---

## 7. Immediate replay of at most one constructor

Rank source-applicable, nonidentity, nonalias constructor candidates by

```text
(result |V|, repaired old V descending, damaged V,
 result |U0|, result |U1|, final weight, peak weight,
 open-leaf count, zero-step count, external normal-form ID).
```

Retain every mathematical tie but select at most one external family.  For
the first representative:

1. apply its closed external equality atomically to the named source;
2. require the full positive `T` occurrence to survive normalization;
3. apply registered direction `86ec...` with the actual inherited owners;
4. recompute incidence, flexible multiplicity, nonlinear residual, `V`,
   `U0`, and `U1` in all 729 cells;
5. report repaired old cells and new damage separately; and
6. compare the combined normal form and state result once more with the
   complete inherited effect atlas.

If no old `V` cell is repaired, the result is an exact but ineligible
constructor.  If `V` is empty, route the exact state through the existing
absorption/nonlinear service.  Only an actual zero-boundary reconstruction
of `M3` reaches all 729 Brent equations and becomes a rank upper bound.

### 7.1 Symmetry only after a literal success

After one representative passes, act on its complete factors, owners,
boundary presentation, parse DAG, source, and result by the six elements of
`H_root`.  Resolve every transformed factor gauge to a literal registry
representative and replay each corresponding source application.  Deduce the
orbit and stabilizer; do not assume size six.

The resulting decorated constructor-plus-repair is then handed directly to
Plan 20's existing critical-pair and one-family microclosure services:

```text
new repair family use                 exactly 1
causally linked inherited closers     at most 2
coordinate peak weight                at most 32
retained microclosure states          at most 50,000
transition attempts                   at most 250,000
```

Do not rebuild those services.  The critical question is whether the repair
cost can be paid by the known `4 -> 1` three-slot economy without losing the
support gain.

---

## 8. Implementation phases

### Phase 0 — Freeze the named source and environment

- replay the compact source recipe, not the complete Plan-19/20 campaigns;
- bind `A`, `m`, `T`, `b`, the target transport, repair direction, component,
  old defect, owners, and all inherited shelf digests;
- snapshot the shared `apoly` environment and neighboring checkout before
  producer work; and
- keep `manifest` and `status` producer-free.

### Phase 1 — Reduce the frozen constructor cycle

- build the complete `A/T` producer hypergraph in the 516+138 shelf;
- separate projected SCC membership from AND-grounded derivation;
- normalize all three producer-to-repair composites;
- bind identity and the two inherited relation aliases; and
- build the protected-owner/old-`V` ledger.

### Phase 2 — Close Z1 and Z2

- complete the 20,736-row Z1 endpoint closure and exact producer cut;
- replay every initially source-ready Z1 operation with coordinate guards;
- add the 10,244 learned Z2 rows as a separate tier and repeat the
  demand-sliced closure; and
- stop this phase with a grounded path or a complete literal cut.

### Phase 3 — Compile the exact boundary fiber

- rebuild all 8,946 open rows and 531 boundary classes;
- bind all 35 rows at `b` and replay the 595 pair differences;
- classify the 34 target-relative normal forms and the unique one-hole
  control; and
- enumerate the complete signed three-leaf boundary skeleton (5.1).

### Phase 4 — Run the bounded constructor chart

- keep abstract and coordinate items separate;
- apply at most two demand-indexed Z1/Z2 unary substitutions;
- retain exact factor gauges, owners, resources, cancellations, and parse
  DAGs;
- reject open, ungrounded, colliding, anchor-changing, and known-alias rows;
  and
- finish the declared box or retain one inclusive cursor.

### Phase 5 — Replay one useful family

- select no more than one pre-ranked nonalias constructor family;
- replay constructor then `86ec...` in the literal source;
- recompute the complete support and nonlinear trace;
- saturate under `H_root` only after the representative passes; and
- call the inherited critical-pair/microclosure services only for a genuine
  support repair.

### Phase 6 — Report, decide, and review

- publish `u3_plan21.md` with the absorption quotient, closure layers,
  boundary-fiber atlas, chart result/cursor, exact effects, and one Plan-22
  recommendation;
- run focused and inherited tests plus an independent read-only `apoly`
  replay; and
- obtain exact-algebra, finite-search/cursor, and scientific-scope reviews,
  fixing every actionable finding.

---

## 9. Suggested module boundary

```text
plan21_fixture_data.py      compact named-source and target-boundary payload
plan21_records.py           witness, cut, normal-form, chart, effect and cursor rows
u3_plan21_grammar.py        producer indices, AND closure, SCC and alias quotient
u3_plan21_boundary.py       531-class/35-row fiber and signed leaf compositions
u3_plan21_search.py         abstract/applicable chart and deterministic resume
u3_plan21_context.py        owner-safe atomic application and 729-cell replay
u3_plan21_orbits.py         post-hit H_root transport and Plan-20 handoff
u3_plan21.py                producer-free manifest/status, report, checks and decision
plan21_apoly_check.py       independent algebra, graph, schedule and effect replay
plan21_environment.py       read-only shared-environment and neighbor snapshots
test_plan21_*.py            focused grammar, boundary, context, cursor and coordinator tests
u3_plan21.md                measured outcome and exactly one Plan-22 recommendation
```

Reuse the Plan-14/15 presentation compilers, Plan-16 learned registry,
Plan-20 `LiteralOperation` normalization/effect code, exact `H_root` factor
action, and critical-pair services.  Add small adapters where schemas differ;
do not fork their mathematics.

---

## 10. Shared `apoly` environment

Use `/home/ogi/github/poly_complex/SETUP.md` as in Plans 9–20.  Environment A
already contains the exact Python/Sage, SymPy, and NetworkX stack needed for
the factor, hypergraph, SCC, and replay checks.  Treat the neighboring
repository and environment as shared read-only resources.

Bind the immutable `SETUP.md` object at commit
`eb2d93be4b5a2fbcdcb3268913307048b7aba5e5`, whose expected SHA-256 is

```text
477ec49d8a6576f75c4df70f4a80d4d5c2bf3f3993cc575c13d390d6d07eb956
```

and record the live worktree copy separately.  Concurrent neighboring work
is expected and is not attributed to Plan 21; any Plan-21-attributable write
fails the check.  Do not install, upgrade, fetch, or write caches there.

The principal independent command is

```text
/home/ogi/miniforge3/bin/conda run --no-capture-output -n apoly \
  python -B -m unittest -v test_plan21_apoly.py
```

`python -B u3_plan21.py manifest` and `status` must not start a producer.
`report` and definitive `check` run inside `apoly`; a wrong-environment call
fails before producer imports and prints the command above.

---

## 11. Acceptance checks

Plan 21 is complete only when:

1. the named source replays from its compact recipe with all 25 factors,
   owners, boundary, old defect cells, exact state/future IDs, and sealed
   anchor unchanged;
2. `A`, `m`, and `T` expand from their literal factors and satisfy `A+m=T`
   coefficientwise;
3. the target and primitive open presentations both replay boundary `b`, and
   neither is promoted to a coordinate equality;
4. the complete 516+138 producer slice reproduces every `A/T` producer and
   distinguishes AND-grounding from projected SCC membership;
5. all three producer-to-`86ec` composites reduce independently to identity,
   `0a9dbacd...`, or `37baabcc...`, with no false novel family;
6. the protected-owner ledger binds every consumed/restored source occurrence
   and prevents loss of `m` from masquerading as support repair;
7. Z1 accounts for all 20,736 oriented zero relations and reaches its exact
   fixed point without a missing hyperarc; Z2 separately accounts for all
   10,244 learned rows;
8. every claimed endpoint reach uses all-prerequisite AND semantics, while
   every claimed coordinate application additionally replays factors,
   owners, collisions, goals, resources, and the anchor;
9. the open alphabet has 8,946 rows in 531 exact boundary classes and the
   target class has exactly `1/32/2` primitive/variant/transport rows;
10. all 595 target-class unordered comparisons replay to zero after
    subtraction, and all 34 target-relative rows receive a complete source
    gap and alias disposition;
11. the signed class-level three-leaf equation (5.1) is exhausted without
    expanding irrelevant variants, or every exact solution is expanded and
    replayed;
12. every chart item replays its boundary and external normal form from
    literal factors, and internal cancellation preserves multiplicity;
13. abstract presentability never implies coordinate applicability, and a
    raw open row never reaches the coordinate application function;
14. the novelty gate compares complete oriented sides and source-context
    effects, not hashes or support sets alone;
15. every in-bound agenda item is visited or one inclusive first-unvisited
    cursor survives split/resume and equals one-shot execution;
16. if a new family is selected, at most one is selected, and it repairs at
    least one old `V` cell after the complete constructor-plus-repair replay;
17. post-hit `H_root` action transforms factors, owners, sources, boundaries,
    and results exactly and is not run speculatively;
18. only a genuine repaired family enters Plan 20's existing critical-pair
    machinery, and only `V=empty` enters absorption/nonlinear solving;
19. focused Plan-21 tests, relevant Plan-20/16/15 seams, and the independent
    read-only `apoly` checks pass without a neighboring-project write; and
20. exact-algebra, search/cursor, and scientific-scope reviewers accept the
    measured claims and the Plan-22 decision.

Required hostile tests include: flip one factor sign while retaining the
`TermKey`; merge two raw factor gauges without resolving them; treat one live
cofactor in an ungrounded SCC as a proof; omit one AND prerequisite; apply a
raw open transport; mutate one boundary cell; cancel only one copy of a
repeated endpoint; forget a protected owner; count a known alias as novel;
compare only columns; collide a produced term with the anchor or an untouched
column; flatten distinct goal partitions; admit a fourth open leaf or third
zero rewrite; discard a rank tie; corrupt the inclusive cursor; and label an
open `M3+B_C` state as `M3`.

---

## 12. Exactly one Plan-22 decision

Choose the first applicable branch.

### A. Closed `M3` at weight at most 23

Independently replay all 729 Brent equations, then run the existing orbit,
rigidity, and finalization program.

### B. Relevant chart or microclosure cursor remains

Resume that exact cursor.  Do not widen the alphabet while its completion
can change the scientific branch.

### C. Novel owner-preserving repair at final weight at most 25

Classify its complete `H_root` orbit and critical-pair law, then target the
remaining defect-cell orbits with this constructor as a grammar terminal.

### D. Novel repair exists only at weight at least 26

Seek the smallest measured economy or cancellation edge that pays its exact
price.  Do not lower weight by an unrelated global search.

### E. Abstract constructor exists but coordinate context blocks it

Lift exactly the named missing owner, collision, goal, or anchor context.
Do not add more abstract presentations first.

### F. A constructor applies but the repair is inert or absorbed

Record the complete normal form/effect alias and select the next reduced
registered direction from Plan 20's frozen disposition order.

### G. Z2 is the first layer that grounds the cut

Develop that shortest learned-relation component and its application context
before adding a new local shell.

### H. The declared boundary fiber closes with no reduced constructor

Use the exact residual `A` producer cut to enumerate one target-restricted
corner-relative `S2` shell.  Follow the overlap order

```text
222 -> 221 -> 211 -> 111
```

and add only the first shell whose typed endpoints cover the cut.  Do not
widen weight and overlap type together.

### I. Only a parser cap remains

Keep the result `unknown`, preserve the inclusive cursor, and improve that
exact index or schedule.  No absence claim follows.

---

## 13. Research meaning

Plan 21 turns the missing-source note into a small gadget-classification
experiment:

```text
relative boundary presentation
    -> same-boundary ambiguity / exact zero relation
    -> owner-preserving constructor normal form
    -> registered repair direction
    -> H_root family
    -> critical pair with the 4->1 economy
    -> reusable grammar terminal or exact missing shell.
```

The central lesson is compositional.  A syntactically visible intermediate
term is not the mechanism; internal terms disappear when gadget spans are
composed.  The mechanism lives in the external equality together with its
boundary, owners, and support effect.  Pairwise ambiguity in one exact
boundary fiber is therefore the smallest honest place where the chart parser
can discover a new rule, while the constructor-absorption quotient prevents
it from celebrating an old rule under a longer derivation.

The positive payoff is the first exact repair gadget whose three-slot price
can be tested against the known three-slot economy.  The negative payoff is
equally concrete: a complete inherited zero cone and boundary fiber reduce
the next search to one typed local relation shell around `A`, rather than
returning the project to support-word enumeration.
