# Plan 15 — Symmetry-complete signing fibers and demand-driven set parsing

> **Status:** first implementation scope after the completed Plan 14 exact
> one-step corner-relative grammar.
>
> **Active family:** the fixed signed Strassen corner `c0`, the coordinate
> block-26 source, the 531 exact open residual-seed molecules, the order-six
> exact signed-anchor stabilizer, the 96 symmetry-completed `221`
> junction transports exposed by Plan 14, and the complete unit-signing
> fibers of exactly those weight-three `221` support atoms incident to the
> 96 demanded junction-source endpoints.
>
> **Purpose:** decide whether the Plan-14 junction transport layer has a
> bounded exact entry grammar once its signing section is repaired, and test
> that grammar with a typed commutative chart parser that can discover new
> zero-boundary relations from parse ambiguity.
>
> **Expected steering boundary:** stop once the symmetry-complete signing
> overlay, the endpoint-complete signed-unit weight-three entry census, the
> bounded forward/backward charts, one ambiguity-feedback pass, and every
> resulting flexible-fringe closure have been exhausted or have an exact
> first-unvisited frontier.  The result must locate the remaining wall in
> signing, relation weight, overlap type, context applicability, or flexible
> closure.  That is enough information to choose Plan 16.
>
> **Hard stop:** no blind triples from Plan 14's 840-node all-margin graph,
> unrestricted `2^19` subset chart, full 3,000-atom signing census,
> weight-four/`211`/`111` or native-U3 relation enumeration, `h>8`, corpus
> dependency, tree-decomposition engine, global nonlinear solve, rank-23
> completeness, Markov-generation, confluence, or lower-bound claim.

---

## 1. Why this is the next experiment

Plan 14 separated three operations that support-level search had conflated:

```text
placement   many all-margin open molecules coexist
transport   an exact rule moves one already-present junction tensor
entry       a rule creates the required junction tensor from live terms
```

It found 24 exact abstract transport presentations and no entry from the
coordinate block.  Acting by the exact signed-anchor stabilizer enlarges the
transport demand to 96 exact presentations, but 72 are absent from the
inherited one-lift-per-support atom table.  The final Plan-14 diagnostic
proved that this is not a support gap: the transported relations form a
coherent exact section on 96 embedded supports.  They project to 48 local
lift classes over 42 U2 atom indices, while the inherited deterministic
section supplies only 12 of those classes.

This yields two distinct questions, in the required order.

1. What is the actual exact junction grammar after the coherent signed
   section is materialized without changing the inherited certificate?
2. Does any exact unit signing of a weight-three support atom incident to a
   demanded junction source connect it to the live coordinate context, either
   directly or through at most three open deficit pieces?

The second question is larger than replaying the coherent 96-section and much
smaller than enumerating all signings of all 3,000 local atoms.  A support
preindex measured 792 declared-shell atom records and 864 atom-endpoint
incidences against the 96 junction-source supports.  The inherited section
has only 72 exact signed incidences there.  Phase 0 must independently replay
these numbers before treating them as the finite census boundary.

The parser is therefore not literal CYK on an ordered word.  It is a
**typed, commutative, demand-driven set parser over exact relative
presentations**.  Its job is both constructive and diagnostic:

```text
live coordinate terms                  demanded junction sources
          |                                      |
          v                                      v
      forward chart       <exact meet>       backward chart
          |                                      |
          +---- alternative presentations -------+
                              |
                  same boundary, different terms
                              |
                    exact zero-relation candidate
```

The chart must be able to stop before binary or ternary enumeration when a
literal endpoint invariant proves that no retained production can create a
demanded junction tensor.  Conversely, when two parses reach one exact
relative boundary by genuinely different presentations, their difference is
a new replayable relation candidate.  This is the discovery mechanism Plan
15 is intended to test.

---

## 2. Frozen inherited objects and authority

### 2.1 Immutable Plan-14 inputs

Plan 15 consumes, but does not reinterpret or rewrite:

- the 91,125-column U3 cap-two dictionary and its exact factor/support data;
- the fixed seven-term rational Strassen corner and coordinate block-26;
- all 531 open molecules `E_u + E_v -> T_s` with nonzero sparse boundaries;
- the complete 21,000-source Plan-14 weight-three shell;
- the 24 exact junction-bearing Plan-14 presentations;
- the exact order-six signed-anchor stabilizer;
- the Plan-14 signing diagnostic: 96 coherent embedded supports, 16 free
  stabilizer orbits, 42 local atom indices, 48 local lift classes, and 36
  nondestructive class additions; and
- the existing flexible-lift and exact parity-completion adapters.

The pinned `transition_presentation.signed_lift_certificate` and the default
`u3_moves.embedded_move` section remain unchanged.  They are valid global
deterministic choices even though that choice is not equivariant on the
corner-relative demand.  Plan 15 adds a local overlay; it does not silently
replace a hash-bound inherited artifact.

### 2.2 Four different finite populations

The implementation must name these separately.

| population | role | completeness licensed |
|---|---|---|
| 96 coherent embedded lifts | one equivariant selected section | exact on the stabilizer saturation only |
| 48 local lift classes on 42 U2 indices | quotient of that selected section | modulo whole-relation reversal only |
| demand-incident support atoms | supports containing one of the 96 demanded J-source columns | complete in the declared seven-corner weight-three shell |
| all affine unit signings of those incident atoms | endpoint entry candidates | complete signed-unit census only on those supports |

The coherent section is not the complete affine signing fiber.  The affine
census is not a rational coefficient census.  Neither is a native-U3 kernel
catalog.

### 2.3 Three signs that must never be merged

Every record and checker keeps separate:

1. signs inside a factor after choosing a factor gauge;
2. the external coefficient of a summand in a zero relation; and
3. the source/target side of that summand in an oriented open presentation.

Whole-relation reversal identifies a local zero-relation class for counting,
but it does not identify oriented substitutions in the live chart.  A support
column, an unsigned rank-one tensor, and an oriented signed summand remain
three different objects.

---

## 3. The corner-relative signed-lift overlay

### 3.1 Records

Materialize three strict record types.

```text
LocalLiftClass
  local U2 atom index and its three support columns
  canonical local signed occurrences
  affine sign-system shape
  class ID modulo whole-relation reversal
  whether the inherited deterministic section selects this class

EmbeddedLift
  source corner and embedded three-column support
  local atom index and local class ID
  orientation relative to the canonical local class
  three literal U3 signed rank-one tensors
  exact zero-relation digest and inherited-agreement status
  every stabilizer-action provenance

JunctionTransport
  embedded-lift ID and transformed primitive-molecule binding
  two exact margin singleton sources
  exact junction source and junction target
  complete signed presentation and literal open boundary
  cost pair, goal pair, interface tags, and provenance
```

Hashes authenticate serialized data; all equality and replay gates use the
literal factors and sparse tensors.

### 3.2 Construction

Start from the 24 Plan-14 junction presentations and act by all six exact
signed-anchor stabilizer elements.  Perform exactly 144 literal actions on
factor/tensor data, not only on support columns.  Group equal images by
embedded support while retaining every action preimage.

The overlay is accepted only if live replay gives:

```text
96 embedded lifts
16 free stabilizer orbits of size 6
144 action provenances
42 local U2 atom indices
48 local lift classes
local-class multiplicity histogram {1:36, 2:6}
24 embedded agreements with the inherited lift
72 embedded disagreements
36 nondestructive additional local classes
576 equivariance squares, all exact
96 integer zero-relation replays.
```

An implementation keyed only by local atom index must fail at the six
two-class indices.  The minimum usable key includes the local atom, corner
embedding, lift class, and live orientation.

### 3.3 Regeneration of all 96 transports

Do not accept a transported Plan-14 presentation merely because its image
has the expected digest.  For each embedded lift:

1. bind the transformed primitive molecule by its exact goals and boundary;
2. join the exact signed relation at the seed endpoint, testing both
   orientations;
3. perform the literal substitution and exact cancellation;
4. replay the resulting sparse 729-coordinate boundary; and
5. compare the regenerated presentation with the independently acted seed
   presentation.

The live Phase-2 expectation to test is 96 distinct exact `3 -> 1`
transports, each of type

```text
two 111 margin singletons + one 222 junction source
    -> one 222 junction target,
```

with 96 distinct exact sources, 96 distinct exact targets, disjoint source
and target sets, and 12 residual goal pairs.  Plan 14 did not publish these
endpoint multiplicities as inherited facts: Phase 2 must derive them from
the regenerated presentations.  They remain provisional regression
expectations until that live replay succeeds, and they do not assume that
any source is live in the coordinate block.

---

## 4. Complete demand-incident unit-signing census

### 4.1 Support inversion first

Let `D_J` be the 96 exact oriented junction-source tensors and let
`supp(D_J)` be their support columns.  Invert the complete declared
seven-corner weight-three shell at `supp(D_J)` before solving a sign system.
Retain every atom/source-corner record and every incident endpoint.  Repeated
incidences and atoms touching two demanded columns are not deduplicated out
of the coverage ledger.

Phase 0 expects the measured calibration

```text
792 incident embedded atom records
864 support incidences
720 atoms incident once
72 atoms incident twice.
```

If literal replay disagrees, freeze the live counts and update the downstream
caps before starting the census; do not force the old numbers through an
assertion.

### 4.2 Enumerate the whole affine unit fiber on each incident support

For every distinct incident `(corner, local atom)` support:

1. rebuild its affine GF(2) sign equations from local factor occurrences;
2. compute a particular solution and a nullspace basis;
3. enumerate every solution deterministically;
4. quotient by whole-relation reversal only in the class view;
5. embed both live orientations when an oriented endpoint query requires
   them;
6. expand every candidate relation and require exact zero over `Z`; and
7. query a literal signed endpoint index for all 96 demands.

The expected envelope is at most 16 classes modulo reversal per incident
support, hence at most 12,672 support-bound classes before exact
deduplication.  The implementation records the actual rank/nullity histogram
and derives the exact population.  It must not extend the census to every
local atom just because the same solver can do so.

### 4.3 Entry classification

Orient each exact demanded-endpoint incidence as a zero relation and classify
its other terms:

```text
direct entry
  every other source term is literally live in coordinate block-26 and the
  demanded junction tensor is created without collision

chart-mediated entry
  every other endpoint belongs to the retained exact terminal alphabet but
  is not simultaneously live at the root

abstract-only incidence
  exact relation exists, but its context cannot be assembled in this chart

support-only incidence
  support matches a demand but no exact signed endpoint does
```

Every direct entry receives an independent root reconstruction.  A complete
signing-census negative licenses only the direct-entry statement:

> No exact unit-signed weight-three atom in the declared `c0 + six 221`
> demand-incident support shell directly enters any of the 96 specified
> junction sources from the coordinate root.

It does not exclude rational coefficients, weight four, other junction
sources, `211` overlap, transformed anchors, or native-U3 relations.
Chart-mediated absence is a separate result and requires exhaustion of the
complete bounded cone in §§5--7.  If that traversal reaches a cap, the
chart-mediated result is `unknown` even when the direct census is complete.

---

## 5. Exact grammar before chart enumeration

### 5.1 Terminal alphabet

The grammar begins with derived exact objects, not raw dictionary columns:

- the 531 primitive open molecules, admitted only when they lie in the
  exact forward/backward relevance cone;
- the 96 regenerated junction transports;
- every demand-incident signed relation from §4;
- Plan-14 one-step presentations only when their literal terms place them in
  that same cone; and
- exact singleton-to-flexible choices only in the terminal absorption stage.

The 840 coordinate-applicable all-margin nodes and their 283,433 pair edges
remain a negative calibration.  They are not bulk-loaded as parser terminals.

### 5.2 Exact term hypergraph and relevance cone

Build a finite hypergraph whose vertices are exact oriented rank-one tensors
and whose typed hyperedges are zero relations, open molecule presentations,
or junction transports.  Compute two monotone bounded reachability sets:

```text
forward:  exact terms literally available from coordinate block-26
backward: exact terms required by the 96 junction sources
```

The relevance cone is the least conservative fixed point obtained by
applying every production permitted by §7.2 in both directions while
retaining all states that satisfy the §7.3 goal, deficit, depth, junction,
and resource bounds.  The backward construction begins from every demand
identity of §6.5; the forward construction begins from the literal coordinate
root.  When the single ambiguity-feedback pass adds a relation, recompute the
same bounded fixed point before drawing a negative conclusion.  A production
may be discarded only when this closed operator proves that it cannot occur
in any in-bound derivation.  Support equality may propose a lookup bucket but
cannot create a hyperedge.

This phase is allowed to prove a structural early stop.  If no retained state
in the complete bounded fixed point can create a backward-demanded exact
junction term, and every permitted production preserves that endpoint-
noncreation invariant, no binary or ternary union inside the declared grammar
can do so.  Report that closed-operator invariant instead of enumerating an
irrelevant dense chart.  Raw terminal incidence alone does not license this
early stop.

### 5.3 Parallel and sequential laws

Keep two composition laws explicit.

1. **Parallel union** combines disjoint residual goal sets, adds literal
   boundaries, unions resource changes, and adds cost/deficit.
2. **Sequential substitution** consumes a term created by the first item
   using an exact oriented endpoint of the second relation, then cancels that
   interface literally.

Sequential interfaces match by equality of signed tensors in the required
orientation.  They do not match merely because supports agree, and they are
not anti-matched by analogy with summing two independent boundaries.

---

## 6. The two chart layers

### 6.1 A chart item

An exact item represents one presentation of the sum of a finite set of open
molecule boundaries.  Its replayable data are

\[
I=(G,b,J^-,J^+,R^-,R^+,\delta,A,\pi),
\tag{6.1}
\]

where:

- `G` is the sorted set of residual goals consumed by positive-deficit
  molecule leaves; the leaf pairing partition is retained separately for
  applicability but is not part of relative-boundary equality;
- `b` is the literal sparse 729-coordinate boundary;
- `J-` and `J+` are exact oriented junction-term multisets consumed and
  created;
- `R-` and `R+` are the complete exact term multisets consumed and created;
- `delta` is the source/target slot difference;
- `A` is the fixed anchor/context token plus the complete historical resource
  columns needed by collision checks; and
- `pi` is one or more paired witnesses `(terminal multiset, derivation DAG)`.
  Multiplicity belongs to the terminal multiset, and the two halves of a
  witness may never be deduplicated independently.

The junction fields are derived views of `R-/R+` but are serialized because
they are the demand index.  Every item re-expands its presentation and checks

\[
b=\sum_{t\in R^+}t-\sum_{t\in R^-}t.
\tag{6.2}
\]

### 6.2 Boundary buckets, application keys, and ambiguity

One key cannot serve both mathematical purposes.

- The **boundary bucket** `(set(G),b,anchor_binding)` collects alternative
  exact presentations of the same relative object.  It deliberately forgets
  how the same consumed goals were paired into molecule leaves.
- The **application key** additionally contains `J-/J+`, `R-/R+`, occupied
  and historical resource columns, the goal-pair partition, and orientation.
  It decides whether a presentation can compose in a concrete context.

Items with the same application key but only a different parenthesization or
commutative child order are coherence duplicates.  Items in the same
boundary bucket with genuinely different canonical term multisets yield a
candidate zero relation by subtraction.  This separation is essential: if
`R-/R+` were erased, the parser would report unusable combinations; if they
were put into the only equality bucket, all nontrivial ambiguity would be
canonicalized away.

### 6.3 Abstract chart

The abstract chart retains every in-scope exact presentation independent of
the coordinate root.  It answers:

- which boundaries have multiple presentations;
- which junction states are connected by the declared grammar;
- which exact relation ambiguities are new; and
- which attractive presentations fail only at context applicability.

An abstract hit is never promoted to an algorithm or coordinate move.

### 6.4 Coordinate-block-applicable chart

The applicable chart begins from the literal 26-term coordinate block.  Its
persistent context records:

```text
the fixed seven anchor terms
the currently live residual terms
terms removed by this presentation
terms created by this presentation
untouched singleton columns
all exact factor/sign bindings and support collisions.
```

Every retained item must reconstruct the resulting live multiset, reject an
absent oriented source, reject anchor consumption, reject a collision with an
untouched term, and replay its boundary.  The abstract and applicable charts
have separate populations and completion statuses.

### 6.5 Backward-item invariant and identity roots

A backward item is not a bare demanded tensor.  Fix one exact demanded
junction multiset `D`.  A backward item represents an exact relative arrow

\[
F\longrightarrow D,
\qquad b_{\rm back}=\sum D-\sum F,
\tag{6.3}
\]

where `F` is the current exact oriented frontier multiset.  Seed the chart by
the explicit identity `D -> D`, with zero boundary.  This raw identity retains
both interface copies in the backward-root record; it is permitted only as a
root, is excluded from ambiguity discovery, and cancels to the empty
canonical presentation everywhere else.  Reverse substitution replaces an
exact term of `F` by the other oriented endpoints of a zero relation and
replays (6.3).

Let a forward item transform a live multiset `S` to `T`.  It meets the
backward item only when `T` contains `F` with exact signed multiplicity and
all remaining context guards agree.  Cancel that copy of `F`, retain the
uncanceled live terms, and replay

\[
b_{\rm composed}=b_{\rm forward}+b_{\rm back}
\tag{6.4}
\]

from the composed exact presentation.  The meet must reconstruct the
coordinate-root context when it is claimed applicable.  No identity root,
internal matched interface, or canceled copy of `F` survives in a canonical
presentation or creates a parse ambiguity.

---

## 7. Demand-driven set-CYK productions

### 7.1 Forward and backward charts

The forward chart starts at the coordinate block and grows only exact
applicable presentations.  The backward chart starts from the 96 explicit
identity arrows `D -> D` of §6.5 and regresses their exact frontiers through
signed relations and transports.

A meet requires, in addition to the frontier containment and boundary replay
of (6.4):

- identical exact junction/interface tensors with compatible orientation;
- compatible literal boundaries;
- the same signed anchor binding;
- disjoint residual goal use for parallel pieces;
- exact source availability after sequential cancellation; and
- all column/collision guards.

Digests index candidates, but the meet compares literal data and replays the
composed presentation.

### 7.2 Productions

The bounded kernel supports:

```text
terminal(P)
  insert one retained exact open presentation or zero relation

transport_g(P)
  act by one exact signed-anchor stabilizer element with literal replay

substitute(P,r,t)
  replace exact oriented term t using zero relation r

parallel(P,Q)
  combine disjoint goal pieces and exact context-compatible resources

meet(P,Q)
  cancel one complete forward/backward interface literally

absorb(P)
  after the nonlinear core is fixed, solve and reconstruct the flexible fringe
```

`absorb` is a terminal closure, not an equality key and not a generic rewrite
that may consume a nonlinear or junction column.

### 7.3 Frozen finite bounds

The initial chart is complete only inside the tuple

```text
at most 3 positive-deficit open-molecule leaves
at most 6 consumed residual goals
total deficit at most 3
derivation depth at most 4
at most 4 live exact junction tensors per item
at most 1 connected junction-transport component per item
baseline pass plus at most 1 ambiguity-feedback pass.
```

Use deterministic terminal IDs, goal subsets, child order, production order,
and first-unvisited cursors.  Freeze these resource ceilings before the
campaign begins:

```text
maximum signed classes before exact deduplication       12,672
maximum chart application keys per direction          100,000
maximum retained application keys across all chart layers 200,000
maximum generated production joins                   1,000,000
maximum candidate ambiguity pairs                       25,000
maximum exact ambiguity zero replays                     10,000
maximum flexible-closure core queries                    10,000
maximum serialized Plan-15 output                         1 GiB.
```

Partition the ambiguity budget deterministically between the two equality
layers: at most 12,500 candidate pairs and 5,000 exact zero replays for the
coordinate layer, and the same for the abstract-parallel layer.  The global
25,000/10,000 ceilings remain authoritative; the split prevents either layer
from starving the other before its exact frontier is recorded.

If a live Phase-0 signing count invalidates the first ceiling, stop before
enumeration and revise the manifest.  If any runtime ceiling is reached,
retain the first exact unvisited item/join/query and mark only that lane
`unknown`.  A resource stop never becomes an absence result.

### 7.4 Why this is set-CYK rather than ordinary CYK

There is no canonical order on the three residual goal pairs.  The binary
law is therefore

\[
\mathsf{Chart}[G_1,b_1]\otimes\mathsf{Chart}[G_2,b_2]
\longrightarrow
\mathsf{Chart}[G_1\sqcup G_2,b_1+b_2],
\tag{7.1}
\]

subject to exact interface and context checks.  The parser canonicalizes
unordered child pairs, not intervals in a string.  It never allocates an
unrestricted table over all `2^19` residual-goal subsets.

---

## 8. Ambiguity as a relation-discovery operator

For two items `P,Q` in one boundary bucket with different canonical signed
term multisets, construct

\[
\rho(P,Q)=P-Q.
\tag{8.1}
\]

Cancel literal opposite summands, require a nonempty reduced relation, and
expand all terms in 729 coordinates.  Retain the result only if it sums to
zero exactly.  Its record includes both derivation DAGs, the reduced exact
terms, cost/interface effect, support/profile/spatial inventory, and every
context in which either side is applicable.

Classify outcomes as:

```text
coherence duplicate
  identical canonical presentation; only parse order/provenance differs

known relation
  reduced exact relation already exists in the declared alphabet

novel in-scope relation
  nonempty exact zero relation with every endpoint in the declared alphabet

sound but out-of-alphabet relation
  exact zero, but using an endpoint outside the frozen chart alphabet
```

Only a novel in-scope relation may enter the one permitted feedback pass.
Require a well-founded novelty witness such as a newly reachable demanded
endpoint or a strict reduction in `(relation weight, source cost, junction
interface size)`.  Merely generating a second symmetry provenance or a
different association tree is not a new syzygy.

Plan 15 asks whether this single feedback pass creates a junction entry.  It
does not claim termination, confluence, or generation of the ambient
relation groupoid.

---

## 9. Flexible-fringe closure

When an applicable parse fixes a complete nonlinear core, derive its literal
live multiset, source/target costs, net deficit, consumed residual goals, and
remaining flexible goals.  Only a core with three disjoint open-molecule goal
pairs has the familiar thirteen-goal flexible pool.  Compile the exact GF(2)
parity problem against that parsed core boundary using the existing typed
dynamic solver.  For each unique parsed core:

1. replay the fixed anchor and every exact nonlinear/junction term;
2. solve the thirteen typed flexible domains for the required literal
   syndrome, retaining a first witness or a complete negative;
3. apply the exact rational `f_p=0,1,>=2` absorption table only to columns
   with profile `111`, `112`, `121`, or `211`;
4. reconstruct every factor with the flexible-lift adapter; and
5. verify all 729 Brent equations and exact support nonvanishing.

A positive reports its measured final weight and cost.  It is a rational
23-term presentation, and ends the campaign as such, only when the literal
start has 26 terms, the net deficit is exactly three, all distinct-support
and context gates pass, and the reconstructed live multiset contains exactly
23 terms.  Three molecule leaves alone do not imply this: transport and
ambiguity relations may alter costs.  A negative applies only to that fixed
core, boundary, and flexible pool.  It is not evidence against another
coefficient point or a non-flexible fringe.

If a chart meet does not yet define three disjoint residual goal pairs and a
complete fixed core, record `closure_not_typed` rather than inventing missing
terms.

---

## 10. Diagnostics that annotate but do not identify chart states

Every retained item may carry:

- curvature `kappa` and junction count;
- overlap/correlation order `iota`;
- the labeled nonlinear-core occurrence hypergraph and `tw_core`;
- parser interface/bag width; and
- tensor-network contraction width of the corresponding factor graph.

These are separate quantities.  None is an equality key or pruning invariant
in Plan 15.  In particular, core treewidth, correlation-hierarchy width, and
tensor-network contraction width must not be merged into one generic
"width."  If the finite subset chart reaches a frontier whose live interfaces
remain narrow but goal subsets proliferate, the report may recommend a later
tree-decomposition parser.  Plan 15 does not implement it.

Scalar signatures, topology, Newt polytopes, occurrence Cayley polytopes, and
moment polytopes remain annotations outside this parser scope.  They forget
too much exact signed endpoint data to license a chart merge.

---

## 11. Implementation phases

### Phase 0 — Freeze and replay the finite contract

1. replay the Plan-14 block, molecule, atom, compatibility, and signing
   digests from live data;
2. bind the 96 exact demands and replay their support/incidence census;
3. freeze strict records, deterministic orders, all caps, and frontier
   semantics; and
4. prove that no producer starts during manifest/status inspection.

### Phase 1 — Materialize the coherent overlay

Implement the 48 local classes, 96 embedded lifts, 144 provenances, exact
orbit action, and 576 equivariance checks.  Add a reusable explicit-lift
embedding adapter without changing the inherited default certificate.

### Phase 2 — Regenerate the transport grammar

Independently endpoint-join and replay all 96 transports, compare regeneration
with stabilizer action, and freeze their exact source/target demand index.

### Phase 3 — Complete targeted signing fibers

Enumerate all affine unit signings modulo reversal on every demand-incident
weight-three support.  Replay every relation, join exact endpoints, classify
direct/chart-mediated/abstract/support-only entry, and retain the complete
coverage ledger.

### Phase 4 — Compile the relevant exact grammar

Build the exact term hypergraph, forward live set, backward demand set, and
their relevance cone.  Run the structural terminal-incidence gate before
any binary enumeration.

### Phase 5 — Run both bounded charts

Populate the abstract and coordinate-applicable charts through the productions
of §7.  Stream deterministic counts and retain exact first-unvisited frontiers
when capped.  Reconstruct every accepted coordinate context literally.

### Phase 6 — Mine ambiguity and feed back once

Classify every in-cap same-boundary ambiguity, replay nontrivial differences,
add only novel sound in-alphabet relations, and run one controlled feedback
pass.

### Phase 7 — Close typed cores and steer

Attempt flexible absorption for every exact typed core meet.  Write
`u3_plan15.md` and a machine-readable report containing populations,
frontiers, exact discoveries, negative scope, and exactly one next-scope
recommendation from §14.

---

## 12. Suggested module boundary

```text
plan15_records.py          strict signing, transport, chart, and frontier records
u3_plan15_signing.py       coherent overlay and complete targeted sign fibers
u3_plan15_grammar.py       exact endpoints, transport regeneration, relevance cone
u3_plan15_chart.py         abstract/applicable forward-backward set parser
u3_plan15_ambiguity.py     exact difference relations and one feedback pass
u3_plan15_absorption.py    typed flexible-fringe closure
u3_plan15.py               deterministic coordinator and steering report
plan15_apoly_check.py      independent read-only SymPy/NetworkX reconstruction
plan15_environment.py     neighboring-repository/environment snapshots
test_plan15_*.py           focused records, mutation, algebra, parser, and scope tests
u3_plan15.md               measured scientific outcome and next recommendation.
```

The module split is advisory.  Prefer a smaller implementation when two
layers share one clear invariant; do not put all scientific decisions into a
monolithic coordinator.

---

## 13. Shared `apoly` environment and independent checking

Use `/home/ogi/github/poly_complex/SETUP.md` exactly as in Plans 9--14.  The
neighboring project and its environments are shared read-only resources.
Run explicit commands such as

```text
/home/ogi/miniforge3/bin/conda run --no-capture-output -n apoly \
  python -B -m unittest -v test_plan15_apoly.py
```

The independent check should:

- use SymPy to expand serialized local/U3 signed factors and independently
  check zero relations, transport boundaries, selected affine sign systems,
  and stabilizer images;
- use NetworkX to rebuild the exact terminal hypergraph and retained
  derivation/ambiguity component statistics;
- replay chart meets and ambiguity differences from literal factors rather
  than importing a production summary; and
- snapshot both the explicit `apoly` package digest and the neighboring
  repository status before and after the run.

Do not install, upgrade, fetch, edit `/home/ogi/github/poly_complex`, write
cache files into it, or attribute unrelated concurrent changes to this plan.
An environment check that imports the producer's final Boolean is not
independent.

---

## 14. Terminal steering rules

Choose exactly one principal next scope from live evidence.

### A. A coordinate-applicable entry reaches flexible closure

If a direct or parser-discovered entry connects the coordinate root to a
finite junction transport component, compose only that component with up to
three open deficit pieces.  If absorption returns a rational 23-term
presentation, Plan 16 independently validates and classifies the hit.  If
the fixed fringe fails, Plan 16 studies the smallest alternate core/fringe
interface named by the failure.

### B. Entry exists abstractly but fails coordinate context

Record the exact absent live term, collision, or anchor-binding obstruction.
Plan 16 targets that minimal context gap; it does not enumerate the unrelated
all-margin pair graph.

### C. The complete signed-unit weight-three demand shell has no direct entry

If demanded supports exist but every affine unit signing fails direct exact
entry, and the bounded chart-mediated lane is also complete with no entry,
the wall is signing/coefficient or relation weight.  Widen first to
**target-restricted weight-four `221` atoms incident to the measured 96
demands**.  Do not widen overlap type simultaneously.

If the direct census is complete but the bounded chart is capped, retain the
direct negative and report chart-mediated entry as `unknown`; do not widen on
the strength of an incomplete parser.

### D. The backward frontier names a missing overlap rather than weight

If the exact required support/interface is absent from the `221` shell but
is realized only by a named `211` pattern, choose a target-restricted `211`
lane.  The report must show the concrete missing interface that overrides
the default weight-four-first order.

### E. Ambiguity yields a new exact relation but no entry

After the one permitted feedback pass, scope Plan 16 around the new
relation's smallest missing endpoint shell.  Do not call one new relation a
generation theorem.

### F. A finite resource frontier remains

The affected lane is `unknown`.  Plan 16 completes it by a tighter exact
index, larger explicit bound, or tree-decomposition parsing only if measured
interface width justifies that architecture.

### G. No terminal can enter the demand cone

When the complete bounded fixed-point operator of §5.2 proves the closure
structurally empty, accept the early stop.  Binary union cannot synthesize a
new rank-one endpoint.  Use the first missing demanded endpoint to select
weight-four `221` or `211`; do not spend the budget proving the same fact by
triple enumeration.

---

## 15. Acceptance checks

Plan 15 is complete only when:

1. Plan-14's inherited finite results replay unchanged;
2. the 96-object coherent overlay, 48/42 local quotient, 16 free orbits, 144
   provenances, 36 additions, and all 576 equivariance squares replay;
3. all 96 transports are regenerated by endpoint substitution and agree
   with the independent stabilizer-action route;
4. the demand-incident support population is completely enumerated, every
   affine unit signing is visited modulo declared reversal, and all retained
   relations replay to zero over `Z`;
5. exact signed equality, not support or hash equality, licenses every
   endpoint incidence and chart composition;
6. abstract and coordinate-applicable charts remain distinct, every
   coordinate item reconstructs its live root context and complete resource
   history, and every abstract provenance keeps its flattened terminal
   multiset paired with the derivation DAG that realizes it;
7. parallel union and sequential substitution have separate mutation-tested
   semantics;
8. every chart item replays its literal boundary and every meet replays its
   composed presentation;
9. coherence duplicates are separated from nontrivial same-boundary
   ambiguities, and every accepted difference relation expands to zero in
   729 coordinates;
10. at most one bounded ambiguity-feedback pass occurs;
11. every typed closure uses only genuinely flexible profiles, reconstructs
    factors, and checks all 729 Brent equations; failures retain their fixed
    core/boundary scope;
12. every cap carries a deterministic first-unvisited frontier and no capped
    lane is reported as empty;
13. core treewidth, correlation order, parser-interface width, and
    contraction width remain separate annotations and never become unsound
    equality/pruning keys;
14. focused Plan-15 tests, relevant inherited Plan 14 checks, and the
    read-only `apoly` checker pass without a neighboring-project write; and
15. three independent reviewers accept, respectively, the signing/algebra
    layer, the parser/context/ambiguity layer, and the scientific scope,
    closure, and steering claims.

Required mutations include a factor-sign flip, relation-coefficient flip,
wrong reversal orientation, missing second local class, wrong corner/support
binding, boundary coefficient change, absent source, goal overlap, target
collision, corrupted resource history, mismatched flattened provenance/DAG,
false support-only endpoint, duplicate parse association, and a cap/frontier
resume mismatch.  Each mutation must reach the intended gate.

---

## 16. Deliverable and research meaning

The Plan-15 deliverable is not a generic parser and not a rank-23 claim.  It
is a measured exact answer to the first compositional question created by
Plan 14:

```text
repair the finite signed section
    -> enumerate every demanded weight-three unit signing
    -> intersect live and demanded exact endpoint cones
    -> compose at most three open pieces in two typed charts
    -> turn genuine parse ambiguity into exact relations once
    -> close every fully typed core by flexible absorption
    -> name the smallest remaining wall.
```

This is the right stopping point for insight.  A positive exposes an actual
solution-gadget combination and the exact context in which it works.  A
negative distinguishes a signing wall from a weight or overlap wall.  A new
ambiguity relation demonstrates that chart parsing can grow the local
grammar.  A resource frontier measures whether subset parsing should give
way to interface-bag parsing.  Every outcome gives Plan 16 a concrete scope
rather than another undirected search parameter.
