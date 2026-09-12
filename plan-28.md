# Plan 28 — Causal port decoders and demand-indexed bridge gadgets

> **Status:** proposed bounded successor to the paused, scientifically
> productive but acceptance-incomplete Plan 27 campaign.
>
> **Primary objective:** replace blind supplier-depth growth with a small
> algebra of recoverable boundary families.  Build and test causal scalar or
> block-pivot decoders for selected rectangular pieces and relative molecules,
> then use them to synthesize fused bridge gadgets for the exact `d602`
> demand interfaces exposed by Plan 27.
>
> **Stopping point:** stop once the pilot determines whether recoverable port
> families (a) produce an exact source-ready bridge, (b) materially compress
> and improve the measured demand frontier, or (c) expose a precise missing
> port direction or minimum interface width.  Plan 28 is not a resumed
> exhaustive Plan 27 checker and is not a general rank-23 search.
>
> **Recommended implementation goal:**
> `plan28_build_causal_port_decoder_and_bridge_pilot`.

---

## 1. Why Plan 28 changes the search representation

Plan 27 answered most of its scientific question before its independent
checker became too large for the host.  The complete producer-side databases
show that the literal target shell and its two-supplier presentations are
abundant, but none is externally source-ready.  Almost every presentation
fails because an exact prerequisite is absent; a smaller population loses
literal target provenance or multiplicity.  The surviving steering signal is
therefore not “enumerate more unrelated pairs.”  It is “construct the missing
interface as one jointly realized bridge.”

The useful import from Thomas D. Ahle and Jakob B. T. Knudsen,
*Fast Evaluation of Polynomials with Rational Preprocessing*,
<https://arxiv.org/abs/2609.06022v1>, is its decoder calculus rather than its
polynomial-evaluation gate bound.  The paper scales small arithmetic gadgets
by carrying four properties together:

1. an explicit descending decoder for hidden parameters;
2. visible coefficient windows that compose without unresolved interference;
3. one costed joint realization of all required outputs;
4. already-computed intermediate polynomials recorded as byproducts.

It also separates a merely full-rank Jacobian from an actual inverse,
everywhere-defined polynomial decoders from rational decoders with exceptional
divisors, and algebraic splittability from cheap joint realizability.  Those
distinctions fit the current gadget program unusually well.

Plan 8 already supplies the global fixed-target atlas, the anchored
corner/interface factorization, the relative molecule groupoid, small
`221/211/111` piece fibers, filtered parser idea, flexible absorption, and
exact localization discipline.  Plan 28 inserts one missing layer:

```text
fixed anchor or classified small piece
        -> gauge-fixed parameter-to-boundary map
        -> causal scalar/block-pivot decoder
        -> joint bridge realization with named side data
        -> filtered boundary parser
        -> flexible absorption or exact target replay.
```

This does not change the master object

$$
\mathfrak D_r(M_3)=\Sigma_r^{-1}(M_3).
$$

It changes how a bounded anchored subatlas is represented and searched.

---

## 2. Frozen Plan 27 partial handoff

### 2.1 Pause state

The Plan 27 goal is paused.  At the 2026-09-12 pause snapshot:

- no Plan 27 process is running;
- no additional signal is required;
- the producer-side schedule, presentation, replay, and analysis tables are
  finalized;
- the independent checker is not complete and contains zero checked rows;
- the Plan 27 implementation and partial status are frozen in commit
  `bb6def84fd6dcb9a062a76675f8f1261ae218994`;
- no final `u3_plan27.md` acceptance report exists, and that partial commit is
  not a scientific acceptance of Plan 27.

The pause is intentional.  Plan 28 must not resume the massive checker as an
implicit prerequisite, background task, reviewer request, or “quick” test.

### 2.2 Durable scientific populations

The finalized producer metadata records:

```text
D / A / Q / S / M / K / Z / L
15 / 1,156 / 30,917,399 / 0 / 0 / 0 / 0 / 0
```

where:

- `D` is the fifteen exact literal target-producing demands inherited from
  Plan 26;
- `A` is the 1,156 reconstructed nonempty target/service atomic
  presentations;
- `Q` is the exact target-rooted two-supplier presentation population;
- `S` is externally source-ready presentations;
- `M`, `K`, and `Z` are literal materializations, collapsed-`K4` commits, and
  complete continuation routes;
- `L` is nontrivial same-boundary ambiguity relations.

The frozen input cardinalities are:

| object | count |
|---|---:|
| exact target demands | 15 |
| Plan 26 co-minimal selectors | 75 |
| inherited directed services | 37,030 |
| sparse two-supplier schedules | 1,914,701 |
| exact joint presentations | 30,917,399 |

The presentation authorities are:

| authority | rows |
|---|---:|
| sequential | 23,798,982 |
| atomic pair plus service | 3,151,920 |
| fully atomic | 3,966,497 |

Every presentation reached exact replay.  The complete first-failure split is:

| replay disposition | rows |
|---|---:|
| external source prerequisite absent | 30,302,114 |
| target provenance or multiplicity failure | 615,285 |
| source-ready | 0 |

Because no prefix is source-ready, continuation through literal
materialization, collapsed `K4`, and repair was correctly not entered.

The finalized analysis tables contain:

| analysis object | rows |
|---|---:|
| residuals | 61,834,798 |
| co-minimal frontier | 61,473,092 |
| distinct semantic residual keys | 6,358,965 |
| source-demand frontier layer | 61,219,212 |
| occurrence/interface-conflict layer | 253,880 |
| `K4`/continuation layers | 0 |
| ambiguity relations | 0 |

Producer-side steering found a nonempty strict depth-three class: every
remaining missing witness in at least one strict frontier state has a producer
in the frozen service alphabet, but it requires one further connected
supplier.  This supports the **provisional** recommendation

```text
plan28_add_one_third_demand_indexed_supplier_layer.
```

The recommendation is scientifically useful but is not a completed Plan 27
acceptance decision because the independent reconstruction did not finish.
Plan 28 refines it to a bounded bridge-synthesis experiment.

### 2.3 Frozen database locations and identities

The canonical paused directory is

```text
/tmp/plan27-campaign-_re10egh/
```

with:

| database | finalized scientific tables | logical file size |
|---|---|---:|
| `schedule.sqlite3` | 1,914,701 schedules | 1.35 GB |
| `presentations.sqlite3` | 30,917,399 presentations and residual indices | 23.56 GB |
| `replay.sqlite3` | 30,917,399 prefix replays; zero continuations | 13.93 GB |
| `analysis.sqlite3` | residual, key, frontier, layer, and ambiguity tables | 54.02 GB |
| `checker.sqlite3` | incomplete; zero rows | 24 KB |

The files are sparse; the campaign directory currently occupies about 62 GB
of physical storage.  The separately retained schedule recovery copy is

```text
/tmp/plan27-finalized-resume-schedule-o07u7a73/schedule.sqlite3
```

and has the same schedule identity and row count.  It is a recovery copy, not
a second scientific population.

The metadata bindings are:

```text
schedule universe  a87bba30a098a9cac2c848c1708850b0de56cf5a88a52ffe3280df7e2ba670ab
schedule atlas     badf149d477609aba1290a1415e55307ff7ffa020009102e89de81146f3c5761
presentation      bb7cf392382628ef26f6dace6e720ffe24caa748774542990f96e5562151eebd
replay             ea91303c6dcc1a1312afc23842ca25bec67eb40a0a7258250f218949dbcd379d
analysis           1b36cdc78e49607fa89ba248ec85d5c22af8c42c82c20a67a65e21dfeb9cb0af
```

Plan 28 opens these databases read-only and never vacuums, rebuilds, migrates,
or appends to them.  It must not hash all physical database bytes.  The table
finalization records, row counts, and scientific identities are the frozen
bindings.  Because `/tmp` is operational rather than archival storage, Phase
0 emits a compact manifest and selected bounded handoff in the repository;
it does not copy the multi-gigabyte databases.

### 2.4 Work left unfinished in Plan 27

The following original acceptance work is explicitly deferred:

1. independently rebuilding all 1,914,701 schedules;
2. independently checking all 30,917,399 presentations and replays;
3. reconstructing all 61,834,798 residuals and the complete frontier;
4. completing the full Environment-A acceptance run;
5. obtaining the three final independent reviews;
6. writing the final measured `u3_plan27.md`; and
7. promoting the partial Plan 27 commit into a final accepted campaign.

Plan 28 neither declares these complete nor makes them prerequisites.  Its
own conclusions are bounded to the compact frozen handoff, explicitly selected
teacher rows, newly generated bridge families, and direct exact replay of its
own outputs.

---

## 3. Scientific question

The Plan 27 result changes the next question from

> Does another arbitrary service happen to complete one of millions of
> presentations?

to

> Can the missing port tuple of a target-rooted demand be represented by a
> small parameterized bridge whose boundary parameters are causally
> recoverable, whose useful outputs are jointly realized, and whose remaining
> exterior is either already available or flexibly absorbable?

There are three possible scientific gains.

1. **A solution route.**  A bridge makes a literal target presentation
   source-ready and permits the unchanged downstream replay.
2. **A reusable grammar.**  A unit-decoded family covers a whole declared
   interface chart and replaces many enumerated rows by one exact transducer.
3. **A precise obstruction.**  A deficient boundary map exposes a cokernel
   functional or minimum unresolved bag telling the next plan which molecule
   family or junction width is actually missing.

Any one of these is enough to steer Plan 29.  Plan 28 need not produce a new
matrix-multiplication algorithm to succeed.

---

## 4. The causal port object

### 4.1 Ambient boundary map

Fix a declared anchor, field or coefficient ring `R`, exact support/profile
class, and physical port set `P`.  A parameterized open presentation has a
gauge-fixed parameter space `Theta`, a jointly realized presentation
`J(theta)`, and exact boundary map

$$
b:\Theta\longrightarrow B_R=R^P.
\tag{4.1}
$$

The boundary retains literal physical coordinates, orientations,
multiplicity, owners when operational applicability is claimed, and the
corner/junction/margin type.  An aggregate tensor sum alone is not the port
state.

Exact-support families normally live on a torus or localization rather than
all of affine space.  Their coordinate ring and every inverted monomial are
part of the family definition.

### 4.2 Causal block decoder

Partition the free parameters into ordered blocks

$$
\theta=(\theta_0,\ldots,\theta_{s-1})
$$

and choose visible boundary functionals

$$
\ell_j:B_R\longrightarrow R^{q_j}.
$$

The family is **causally port-decodable** when it carries explicit identities

$$
\ell_j(b(\theta))
=U_j\theta_j+F_j(K,\theta_{j+1},\ldots,\theta_{s-1}),
\qquad j=s-1,\ldots,0,
\tag{4.2}
$$

where:

- `K` is side data already known at that stage;
- `U_j` is a fixed square matrix over the declared base ring;
- an explicit inverse of `U_j` is available in that ring or localization;
- every internal quantity needed to descend to block `j-1` is recovered from
  the same or higher visible blocks; and
- no lower unresolved parameter occurs in the displayed row.

Scalar pivots are the case `q_j=1`.  Junctions may require small block pivots.
The default pilot permits block size at most four; reaching that bound is a
measured result, not permission to enlarge it silently.

### 4.3 Decoder strength

Every decoder receives exactly one strength label.

| label | condition | claim |
|---|---|---|
| `unimodular` | every `det U_j = +/-1` | decoder is characteristic-independent on the declared integral chart |
| `constant-unit` | every determinant is a fixed unit in `R` | decoder is global over that field/ring |
| `localized` | a determinant or pivot is inverted on `D(h)` | decoder covers only that open chart; `V(h)` remains separate |
| `fixed-point` | identities are verified only at one supplied presentation | exact teacher, not a family |
| `diagnostic` | only rank/Jacobian evidence exists | proposal only |

When source and visible-boundary dimensions agree after a proved gauge slice,
an explicit polynomial left inverse should be promoted to a two-sided
automorphism statement in the applicable affine or localized coordinate
ring.  This is the mechanism that can turn a small piece into a saturated
grammar terminal.  A nonzero or full-rank Jacobian alone never receives that
status.

### 4.4 Joint realization and byproducts

The decoder is paired with one actual composition DAG that realizes all
declared outputs at the stated cost.  It records:

- source terms and operations;
- all shared intermediate subpresentations;
- external required and produced occurrences;
- physical cooutputs that must still be consumed;
- observational byproducts that merely name an already computed internal
  object;
- current, final, and peak weight;
- causal height and maximum live-interface width; and
- the exact endpoint reconstruction.

The distinction between the two byproduct kinds is mandatory.  Naming an
existing internal subpresentation costs nothing.  Producing an additional
rank-one tensor occurrence is a physical cooutput and remains in the exterior
counter.

Every dynamically admitted flexible closing production retains its complete
bounded attempt specification: reference presentation, support word, known
core, demanded residual, outstanding physical cooutputs, lift payload and
digest, result node, disposition, and multiplicity.  Counts alone do not make
an absorption independently replayable.

An algebraic splitting without this joint DAG is not a cost-saving gadget.

---

## 5. Composition calculus

Plan 28 proves only the closure operations it uses.

### 5.1 Disjoint additive composition

Two port-decodable families may be added when their unresolved visible blocks
are disjoint or one child's contribution to the other's visible block is
already recoverable side data.  Decode the higher block, subtract its exact
boundary contribution, and continue.

This is the direct analogue of the paper's compatible-window addition and is
the expected rule for spatially disjoint rectangular sectors.

### 5.2 Typed gluing and peeling

For a directed gluing, matched internal ports cancel with orientation and
multiplicity retained.  The parent is causal only if its visible data recovers
the child boundary needed to peel that child before encountering another
unresolved contribution in the same block.

The proof is an explicit descending reconstruction, not a graph-acyclicity
claim by itself.

### 5.3 Block, hub, and Kronecker contexts

A product-like context may translate a visible port window only when an exact
typed formula proves the address translation and a distinguished unit anchor
supplies the leading pivot.  `hub_composition.py` and block roots are positive
controls.  The univariate paper's monicity argument is not imported by
analogy.

No unrestricted Kronecker closure is part of Plan 28.  One failed context does
not invalidate the additive port calculus.

### 5.4 Flexible closing production

After the nonlinear/junction family has been decoded and its complete
residual is known, genuinely flexible terms may close under the existing
`f_p=0/1/>=2` theorem.  Absorption is the final production; it is not used to
hide an unresolved nonlinear box or physical cooutput.

### 5.5 Tree-bag extension

If no scalar ordering exists, search for a perfect-elimination order over
small interface bags.  A bag carries a constant invertible block `U_j` and
all separator data needed by its parent.  This identifies causal decoder
width with a concrete version of core/interface treewidth.

Plan 28 measures the first required bag width through four.  It does not build
an unrestricted tree-decomposition solver.

---

## 6. Phase 0 — Freeze a compact Plan 27 handoff

Create a small immutable `Plan27PausedHandoff` containing:

- the pause timestamp and confirmation that no Plan 27 process is running;
- the five database paths, sizes, schemas, finalization states, row counts,
  and scientific IDs from Section 2;
- the `D/A/Q/S/M/K/Z/L` population vector;
- authority and replay-failure totals;
- residual/frontier/key/layer totals;
- the provisional strict-depth-three observation;
- the precise checker-incomplete boundary;
- the 15 exact demands and original 75 selector records with complete
  counters; and
- hashes of this compact material only.

Extract the 15/75 records through indexed reads or inherited compact Plan 26
objects.  Do not scan the 61-million-row frontier to recreate information
already present in the paused summary.

Write a concise `u3_plan27_partial.md` handoff report.  It is explicitly a
pause report, not the missing final Plan 27 acceptance report.

**Phase-0 gate:** every listed count and identity agrees with finalized SQLite
metadata; the checker remains labelled incomplete; no large database has been
written, vacuumed, or sequentially scanned.

---

## 7. Phase 1 — Compile port families and gauge slices

Build a common adapter for:

1. fixed Plan 27 relations and services, treated as zero-parameter exact
   port presentations;
2. flexible `111` and one-flexible-axis `211/121/112` pieces;
3. the declared minimal `221/212/122` rectangular pieces;
4. selected exact `delta=1` corner-relative molecules;
5. the fixed Strassen corner and block-26 rectangular sectors as known side
   data; and
6. at most one corpus-derived leakage pattern per distinct interface type,
   used as a teacher rather than an assumed production.

For every parameterized family:

- write the literal factor-to-occurrence and occurrence-to-port maps;
- quotient only the explicit term gauges or choose a reconstructible slice;
- retain all exact-support nonzero conditions;
- compute the symbolic boundary map and Jacobian sparsity;
- distinguish continuous parameters from discrete support/sign choices; and
- retain the full endpoint factors for exact replay.

Do not attempt to parameterize the complete U3 decomposition fiber.

An open `delta=1` molecule is a nonzero boundary presentation, not an exact
bridge operation.  The executable relative alphabet is obtained only by
pairing two complete presentations of the same boundary and expanding
`P_source + V_target = P_target + V_source` literally.  Both orientations and
all derivation preimages are retained; the raw boundary defect is never
relabelled as a byproduct.

**Phase-1 gate:** every family reconstructs its literal boundary from factors,
and every gauge-fixed point lifts back to the ungauged presentation.

---

## 8. Phase 2 — Discover and prove causal pivots

Use three increasingly expensive steps.

### 8.1 Structural pivot proposal

Construct a bipartite graph between parameter blocks and boundary
coordinates/functionals.  Find scalar matchings first, then blocks of size two
through four.  Prefer orders induced by leaf elimination of the labeled
interface graph.

This step uses Jacobian support and generic rank only to propose an order.

### 8.2 Exact triangular identities

For each proposal, expand (4.2) symbolically and verify that:

- the pivot matrix is constant in unresolved parameters;
- its determinant has the declared unit/localization status;
- the correction polynomial uses only already decoded higher blocks and side
  data;
- reconstructed internal objects suffice for the next step; and
- substitution reproduces the original boundary map exactly.

Record a compact descending pivot table.  When a constant coordinate change
reveals a triangular form, serialize that change and its inverse.

### 8.3 Failure covectors

When the parameter-to-port map is rank deficient, compute an exact left
cokernel basis at the symbolic or generic point appropriate to the claim.
Use reverse-mode contraction through the gadget DAG to form sensitivity
columns without expanding an unnecessary dense 729-row matrix.

For a specific missing Plan 27 demand `r`, record whether a covector `lambda`
satisfies

$$
\lambda\,db=0,
\qquad
\lambda(r)\ne0.
\tag{8.1}
$$

This proves only that the declared parameterized family cannot locally cover
that demand direction.  It does not prove the fixed target unreachable by
another family.

**Phase-2 gate:** a family is either supplied with an explicit decoder,
retained as diagnostic only, or rejected with a precise failed-pivot/cokernel
record.  No Jacobian determinant is relabelled as an inverse.

---

## 9. Phase 3 — Positive controls

Before using Plan 27 residuals, the calculus must recover known structures.

1. **Flexible cell control.**  Recover arbitrary permitted flexible occurrence
   values and close the exact absorption table.
2. **Disjoint-sector control.**  Compose disjoint small rectangular pieces and
   verify that their decoder windows concatenate.
3. **Block-26 control.**  Rebuild the exact
   `7 + 3*4 + 3*2 + 1` block presentation, peel its sectors in the declared
   order, and replay all 729 target coordinates.
4. **Sheared block control.**  Repeat on the existing sheared rectangular
   fixture so success is not an artifact of singleton margins.
5. **Corpus teacher control.**  Parse at least one verified corner/leakage
   presentation as fixed-point pieces.  It need not receive a universal
   decoder label.
6. **Negative controls.**  Mutate one pivot, port orientation, affine offset,
   nonzero localization condition, and physical cooutput; each mutation must
   fail at its corresponding mathematical step.

These controls determine whether the imported calculus fits the gadget
semantics before it is judged by the hard `d602` front.

**Phase-3 gate:** block-26 and its endpoint replay are exact, at least one
nontrivial causal composition has a complete decoder, and the negative
controls reach their intended gates.

---

## 10. Phase 4 — Demand-indexed bridge synthesis

### 10.1 Bridge target

For each of the 15 exact target-producing relations and its five inherited
selector classes, form the complete missing interface

$$
r=(\text{required multiset},\text{cooutputs},\text{protected state},
   \text{anchor state},\text{target multiplicity},\text{resources}).
\tag{10.1}
$$

The target is the complete record, not merely its aggregate tensor vector or
missing arity.

### 10.2 Declared bridge grammar

A Plan 28 bridge may use:

- fixed source occurrences;
- fixed relations/services in the reverse incidence neighborhood of the
  selected demand;
- one causally decoded small rectangular or relative-molecule family;
- at most one known zero-boundary relation used inside the fused object; and
- flexible absorption only after every nonlinear and physical cooutput is
  exposed.

The bridge has at most three operational supplier nodes beyond the target
relation, but may treat a proved joint realization as one node.  Its exact
terms, shared subpresentations, and cost remain expanded in the record.

This changes supplier depth only through a demand-indexed fused bridge.  It
does not simultaneously admit arbitrary weight-four/native-U3 atoms, a second
new parameterized family, expanded `K4`, or a higher peak ceiling.

### 10.3 Backward causal construction

Build from the missing interface backward:

```text
select one unresolved port block
  -> query only suppliers whose output hits that block
  -> require a unit/block pivot or fixed exact match
  -> add all prerequisites and physical cooutputs
  -> mark recovered side data
  -> continue on the next unresolved block
  -> close flexible residue
  -> replay from the literal source.
```

Memoize by the complete decoded state, not merely boundary hash:

```text
(demand, exact exterior counter, unresolved bag,
 decoded side-data IDs, target/protected/anchor state,
 resource set, current weight, peak weight).
```

If two distinct DAGs reach the same complete state, subtract their expanded
presentations and replay the difference as a candidate zero-boundary
relation.

### 10.4 Boundedness

The default run is single-worker and uses indexed reads.  It has explicit
limits on:

- resident memory;
- number of live chart states;
- wall time per demand class;
- pivot block size;
- joint bridge nodes; and
- output artifact size.

Suggested defaults are one worker, a 4 GiB soft/8 GiB hard RSS boundary,
100,000 live semantic states, thirty minutes per selector class, pivot width
four, and at most 2 GiB of new artifacts.  These values are operational
defaults, not theorem scopes.  Reaching one yields `budget_exhausted`, never
`no bridge`.

No task may initiate a sequential scan of the Plan 27 presentation, replay,
or analysis database merely to fill the time budget.

**Phase-4 gate:** all 75 selector classes receive a result record—exact bridge,
strict improvement, finite declared-grammar hole, proved algebraic deficiency,
interface-width exit, or explicit budget exhaustion—and every claimed bridge
replays from its actual source.  A `grammar_hole` disposition means only that
the complete declared supplier incidence is empty at the named port; it is
neither a cokernel theorem nor an unbounded nonexistence claim.

---

## 11. Phase 5 — Filtered chart parser

Implement the smallest parser needed by the bridge pilot.  A chart item is

$$
(S,b,\tau,\delta,C,K,\mathcal D,\mathcal P),
\tag{11.1}
$$

where:

- `S` is consumed goals/demands;
- `b` is the exact sparse open boundary;
- `tau` is the anchor/junction interface type;
- `delta` is the reference-cost deficit;
- `C` is occupied columns, resources, and collision state;
- `K` is causally recovered side data;
- `D` is the remaining decoder window/bag; and
- `P` is the expanded joint presentation and provenance.

The parser combines items only through the proved operations of Section 5.
Scalar signatures, topology, Newton polytopes, and tensor-network costs may be
annotations but are not equality or pruning keys.

Maintain two views:

1. an abstract algebraic boundary chart, ignoring source applicability; and
2. a coordinate-block-applicable chart retaining the fixed anchor, literal
   source, occurrence collisions, resources, and target provenance.

The difference between the two views is an output.  It identifies whether an
attractive family is mathematically inapplicable to the current coordinate
block or merely lacks a source supplier.

Terminal ingress obeys the same complete-preimage bound as binary
composition: either every derivation preimage of a merged terminal is kept or
the chart exits explicitly at its preimage capacity.  A diagnostic
presentation shared by several symmetry selectors is one terminal when its
expanded content and selector ledger are identical.

**Phase-5 gate:** the parser reconstructs every positive control, preserves
all expanded preimages of a merged state, and explains every Plan 28 bridge
failure at the first causal/algebraic/applicability layer.

---

## 12. Phase 6 — Literal endpoint replay

For every source-ready bridge, run only the unchanged downstream Plan 27
sequence:

1. materialize the literal `d602...@61348` occurrence with its actual owner;
2. retain the protected `m` occurrence and exact multiplicities;
3. apply the collapsed signed-`K4` operation
   `d602 + R2 -> X` only when literally ready;
4. replay the frozen chart/repair continuation;
5. expand the complete rank-one presentation; and
6. check all 729 Brent equations.

Do not resume the full Plan 27 prefix checker around a hit.  The Plan 28
checker reconstructs that candidate and its bounded ancestry directly.

Here `source-ready` means executable and coordinate-applicable, not merely
that the reduced exterior counter has no missing term.  If no such bridge is
source-ready, retain the closest causal boundary state and its decoder/cokernel
data.  Do not fabricate a downstream failure population.

---

## 13. Measurements

Report at least:

```text
F  parameterized/fixed port families compiled
U  globally unit- or unimodular-decoded families
R  localized rational decoder charts
C  rank-deficient families with exact cokernel data
W  smallest proved successful or explicit failed interface bag width
B  exact fused bridge presentations
S  externally source-ready bridges
M  literal d602 materializations
Z  complete target/chart routes
L  nontrivial critical-pair ambiguity relations (order aliases are separate)
X  selector classes ending in explicit resource exhaustion
```

For each family also report:

- source and visible-boundary dimensions before and after gauge;
- decoder order and pivot-block histogram;
- determinant/unit/bad-prime data;
- exceptional divisors;
- causal height and maximum live-interface width;
- number of fixed Plan 27 rows represented or improved by the family;
- exact-versus-applicable chart counts; and
- search states generated, merged, and rejected by each gate.

Compression is descriptive.  A family representing many residual keys is
valuable even if it does not close `d602`, but no compression ratio proves
grammar completeness.

---

## 14. Plan 29 decision ladder

Exactly one recommendation is emitted.

### P. Pilot incomplete

Use when a required control, decoder, selected demand class, direct replay, or
bounded checker has not finished for a reason other than a declared resource
exit.

```text
plan29_finish_causal_port_pilot
```

### A. `Z > 0`

An exact bridge reaches a complete coordinate-valid continuation.

```text
plan29_finalize_and_generalize_causal_bridge_route
```

First reconstruct the resulting algorithm independently, then determine the
largest interface family covered by the same decoder.

### B. `S > 0` but `Z = 0`

The bridge solves Plan 27's source-prerequisite obstruction and localizes a
later materialization/`K4`/continuation failure.

```text
plan29_solve_first_post_bridge_endpoint_frontier
```

Do not widen the bridge grammar simultaneously.

### C. `S = 0`, but a unit-decoded family strictly improves every member of a
selected demand stratum, or gives useful bounded partial compression that H
would otherwise misclassify as unhelpful

```text
plan29_extend_one_causal_bridge_interface_shell
```

Choose the smallest measured missing shell or bag and keep the decoder
calculus fixed.  The report distinguishes a full-stratum improvement from the
weaker partial-compression trigger.

### D. The best family is localized and the required boundary lies on its
exceptional divisor

```text
plan29_solve_causal_decoder_exceptional_divisor
```

Treat `V(h)` as a separate chart.  Do not infer that generic coverage includes
the target.

### E. Exact cokernel data separates a demand from the whole declared bridge
alphabet

```text
plan29_add_one_cokernel_hitting_molecule_family
```

Choose a new molecule whose port sensitivity pairs nontrivially with the
smallest recurring separator.  This is an alphabet change, not another blind
depth increment.

### F. Controls succeed but the smallest unresolved junction needs a wider
bag than four

```text
plan29_build_tree_bag_parser_for_smallest_junction_core
```

Bind the exact measured separator and widen only its interface width.

### G. At least one otherwise unresolved selected class, literal replay, or
filtered-parser branch reaches an honest resource boundary before a scientific
disposition

```text
plan29_optimize_or_retarget_bounded_causal_port_search
```

Report which dimension—state count, symbolic expansion, bag width, memory, or
time—was limiting.  This is neither a negative result nor permission to resume
Plan 27.

A finite exact-incidence hole with zero suppliers is an algebraic diagnostic,
not a resource exit and not a cokernel theorem.  It is reported separately and
does not trigger G unless another still-unresolved branch actually reaches a
declared operational limit.

### H. The calculus works on controls but yields no useful compression,
improvement, separator, or bounded route on the Plan 27 teachers

```text
plan29_leave_d602_lane_and_select_another_plan8_constellation
```

This is a legitimate outcome: the imported technique improves small-piece
classification but is not the right engine for this endpoint.

---

## 15. Implementation surfaces

Keep the new code independent of the frozen Plan 27 databases except through
read-only adapters.

```text
plan28_records.py          paused handoff, port family, pivots, bridges, outcomes
u3_plan28_handoff.py       metadata-only freeze and 15/75 compact extraction
u3_plan28_ports.py         factor/occurrence/boundary maps and gauge slices
u3_plan28_decoder.py       pivot proposal, exact identities, inverse evaluation
u3_plan28_bridge.py        demand-indexed fused bridge construction
u3_plan28_parser.py        bounded filtered chart and ambiguity differences
u3_plan28_replay.py        literal source, d602, K4, continuation, 729 replay
u3_plan28_analysis.py      measurements and the unique Plan-29 decision
u3_plan28.py               bounded orchestration and resumable small checkpoints
plan28_check.py            independent checker for Plan-28-sized artifacts only
u3_plan27_partial.md       explicit pause report
u3_plan28.md               measured outcome and next recommendation
```

Use compact JSON or a small SQLite artifact under a declared repository-local
output directory.  Do not duplicate payloads already frozen in Plan 27.

---

## 16. Resource and environment contract

Use Environment A described by

```text
/home/ogi/github/poly_complex/SETUP.md
```

read-only, as in the preceding plans.  Pin and record the setup object and
interpreter actually used.  Do not install, upgrade, clean, or write inside
the neighboring repository or environment.

Before and after the bounded campaign, record the neighboring repository's
HEAD and status/diff identities.  This is an immutability check, not a reason
to duplicate the environment locally when the existing interpreter works.

Operational requirements:

- default to one worker;
- use deterministic indexed queries;
- checkpoint between selector classes;
- expose RSS, elapsed time, state count, and artifact size during a run;
- stop cleanly at declared limits;
- never start an unbounded subprocess from a test or reviewer command; and
- keep a resume cursor only for the bounded Plan 28 artifact.

---

## 17. Tests and independent review

### 17.1 Focused tests

Test:

- round-trip gauge slicing and reconstruction;
- literal factor-to-boundary maps;
- scalar and block triangular identities;
- constant-unit, localized, and failed-pivot classifications;
- side-information substitution;
- disjoint addition, directed peeling, and flexible closure;
- distinction between observational byproduct and physical cooutput;
- exact reconstruction of block-26 and the sheared control;
- preservation of every expanded preimage after chart merging;
- demand, target, protected occurrence, anchor, resource, and collision state;
- ambiguity differences coefficientwise; and
- the total Plan 29 decision function.

Mutation tests alter an inner mathematical datum after outer IDs have been
recomputed.  They should demonstrate semantic rejection rather than checksum
rejection.

### 17.2 Bounded independent checker

The checker independently rebuilds only:

1. the compact paused handoff metadata and selected 15/75 records;
2. every promoted Plan 28 boundary map and pivot identity;
3. every joint bridge's expanded terms and cost;
4. every claimed source-ready route and all 729 endpoint equations;
5. every ambiguity relation; and
6. the measurements and unique Plan 29 recommendation.

It does not independently replay all Plan 27 rows.  Its report must continue
to label the inherited Plan 27 zero as producer-complete/checker-incomplete.

The durable JSON artifact must also be consumable by this checker.  A narrow
wire loader may restore JSON rational pairs and fields that are redundant with
checked counters or identities, but it must fail closed, must not repair a
semantic mutation, and must reproduce the embedded independent-check report
exactly.  This replay reconstructs the compact local source graph; it does not
authorize a Plan-27 population-table read.

### 17.3 Review questions

Use three focused reviews after implementation fixes:

1. **Algebra:** are gauge slices, pivot identities, localization boundaries,
   and automorphism claims correct?
2. **Composition/search:** does the bounded parser retain exact preimages,
   physical cooutputs, costs, and all declared bridge skeletons without
   accidentally launching a large scan?
3. **Scientific interpretation:** does the result genuinely distinguish a
   reusable decoder, an applicable bridge, a cokernel obstruction, an
   interface-width exit, and resource exhaustion?

Review does not require completing the paused Plan 27 checker.

---

## 18. Acceptance boundary

Plan 28 is complete when:

1. Plan 27 is still paused and its partial status is recorded without being
   promoted to full acceptance;
2. the compact 15-demand/75-selector handoff is reproducible from indexed
   frozen inputs;
3. at least one nontrivial small-piece family has an explicit causal decoder,
   or the attempted family has a precise proved obstruction;
4. block-26 and the sheared control are reconstructed and replayed;
5. every selected Plan 27 demand class receives a bounded bridge outcome;
6. every positive bridge is reconstructed from the literal source and checked
   in all 729 coordinates;
7. the parser reports abstract versus coordinate-applicable results
   separately;
8. resource exits remain `unknown/budget_exhausted`;
9. the in-memory and durable-wire forms of the independent Plan 28 checker,
   plus focused reviews, accept the bounded artifacts after repairs;
10. Environment A and the neighboring repository are unchanged; and
11. exactly one Plan 29 recommendation is emitted.

The intended scientific product is a decision about mechanism:

```text
unit-decoded bridge family
  | localized exceptional chart
  | cokernel-identified alphabet hole
  | measured minimum junction bag
  | evidence that this calculus is unhelpful on d602.
```

Any of these supplies more steering information than another hardware-heavy
enumeration layer.  A rank-23 discovery would be welcome, but it is not an
acceptance condition.

---

## 19. Non-claims

Plan 28 does not claim that:

- the polynomial paper's multiplication bound transfers to matrix
  multiplication rank;
- a multiplication gate is a rank-one tensor term;
- monic coefficient windows exist canonically for tensor interfaces;
- a full-rank Jacobian proves global boundary coverage;
- an affine-space automorphism theorem applies without modification to an
  exact-support torus or gauge quotient;
- a generic rational decoder covers its exceptional divisor;
- a GF(2) decoder supplies a rational lift;
- one bounded bridge grammar is complete for the anchored fiber;
- the unfinished Plan 27 checker has been replaced by Plan 28; or
- failure on the literal `d602` lane is evidence against rank 23 generally.

Plan 28 tests one narrower and more constructive proposition: that exact
solution gadgets can be classified and composed more effectively when their
open boundaries carry explicit causal decoders and their useful outputs are
jointly realized.
