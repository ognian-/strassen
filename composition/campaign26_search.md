# What must a search remember?

20 December 2026 · [XXV results](campaign25.md) · [XXVI proposal](campaign26_plan.md) · [Knot and planar proofs](campaign26_knots.md) · [Search pilot](retention_pilot.py) · [Evidence](../artifacts/campaign26/retention_pilot.json) · [Tests](../test_retention_pilot.py)

**Include both proposals as permanent lines.** Restore `knots` for braid representations, closure measurements and integral planar geometry. Give `search` a cross-cutting mandate, with a specific obligation to transfer a method and check it on an independent domain each campaign. Keep `fold` responsible for actual compatible states and updates. All 39 earlier assignments continue. This assessment adds two assignments to the proposal and runs a focused pilot. Campaign XXVI itself remains to be run.

Three results make the case for this expansion.

* **Probes.** All four submitted knot readings are necessary within that menu. Allowing other braid suffixes reduces the exact minimum to three, even allowing adaptation. [The proof and error-correcting extension](campaign26_knots.md) exhibit the role of the measurement alphabet.
* **Arithmetic.** The centered Temperley–Lieb derivative has [Smith factors determined by Dyck height](campaign26_knots.md#5-the-integral-closure-derivative-at-every-size). At 132 states the normalized binary map loses ten dimensions and still identifies every change of two vertices. The input class matters as much as the rank.
* **Decisions.** A single retained bit repairs each of six failed groups from [XXV](campaign25_prices.md), when the decoder knows which group it gets. A wrong bit costs more than an erased bit. The same test of uncertainty applies to the knot readings, with different consequences because a common action may serve several distinct histories.

## What to recover from the historical work

The following sources are local. The long corpus is under `/home/ogi-agent/poly_complex/poly_complex`. The Work2 links use the separate `/home/ogi-agent/github/poly_complex` checkout. Both were consulted read-only.

| Sources | Retained distinction and experiment |
|---|---|
| [Work 45](/home/ogi-agent/poly_complex/poly_complex/work-45.md), [Work 65](/home/ogi-agent/poly_complex/poly_complex/work-65.md), [Theory 263 §4](/home/ogi-agent/poly_complex/poly_complex/theory263-corpus-review.md) | Compare a typed colored word, its fixed-arity normal form, the integral monodromy and the projective action. Test central twists explicitly. Replay a closure in the required coefficient ring and retain the Alexander unit convention. The rejected scalar factorization is a useful negative control. |
| [Works 56](/home/ogi-agent/poly_complex/poly_complex/work-56.md) [and 57](/home/ogi-agent/poly_complex/poly_complex/work-57.md), [Theory 62](/home/ogi-agent/poly_complex/poly_complex/braided-associahedral-descent-campaign.md) | Ask which of the twelve gauge orbits a restricted menu of modular, tube and surgery data separates. Change the parenthesization and conjugate all comparison maps before reusing readings. |
| [Work 2-10](/home/ogi-agent/github/poly_complex/work2-10.md), [Work 2-18](/home/ogi-agent/github/poly_complex/work2-18.md), [Theory 134](/home/ogi-agent/poly_complex/poly_complex/theory134-link-fold-relative-residual.md) | Keep meridians, boundary classes and the branch locus. A semantic identification and an actual noninjective realization have different witnesses. Before calling a marked commutator a higher linking measurement, check basing and the appropriate indeterminacy on a real link complement. |
| [153.70](/home/ogi-agent/poly_complex/poly_complex/theory153-full-twist-residual.md), [154](/home/ogi-agent/poly_complex/poly_complex/theory-154.md), [156](/home/ogi-agent/poly_complex/poly_complex/theory-156.md), [157](/home/ogi-agent/poly_complex/poly_complex/theory-157.md) | Follow the full twist through a parameter jet, then test naturality and hexagon equations on the stated objects. A finite matrix current does not establish a Beilinson–Drinfeld factorization structure. |
| [Theory 201 §3](/home/ogi-agent/poly_complex/poly_complex/theory-201.md), [202 §§4–6](/home/ogi-agent/poly_complex/poly_complex/theory-202.md), [comparison implementation](/home/ogi-agent/poly_complex/poly_complex/apoly/theory201_math.py) | Preserve the tree-to-Dyck bijection and both sides of diagram multiplication. Connectivity concerns paths. Cycle boundaries, integral forms and multiplication carry additional data. The all-size derivative calculation extends the small Gram examples. |
| [228](/home/ogi-agent/poly_complex/poly_complex/theory-228.md), [234](/home/ogi-agent/poly_complex/poly_complex/theory-234.md), [237](/home/ogi-agent/poly_complex/poly_complex/theory-237.md), [238](/home/ogi-agent/poly_complex/poly_complex/theory-238.md) | Preserve the observer, cost, typed residual obligations and final verifier. Theory 237 recovered 50 of 53 clients against 51 for the flat approach at equal check budget despite improving mean recovered cost. Keep misses and checker work alongside speed. |

## A search specification that can be checked

Start with the proposed $(H,\mathcal C,\mathcal A,F,L,O)$. Make four pieces explicit. Write $T$ for the partial update or typed multi-input rule, $Y$ for the required answer, $O$ for accessible observations, and $\mathcal I$ for the information actually disclosed at each decision. Keep the horizon, resource accounts and legality in this specification. A legal continuation may depend on the state. If legality must be recognized, include a distinguished invalid output. If legal inputs are promised, only compatible histories remain possible after each disclosure. This distinction already changes [target-code](campaign25_geometry.md).

### Exact outputs and shortest separators

For deterministic updates define the residual response of $h$ by $c\mapsto Y(T_c h)$, including the empty continuation. Equal responses with equal legal domains give the largest safe equivalence for exact future answers. Appending a common letter preserves equality by prefixing the future test with that letter. Any correct deterministic representation of histories must distinguish two different responses. This is the [Myhill–Nerode argument](https://theory.stanford.edu/~trevisan/cs103-14/lecture15.pdf) for a specified response. If the task is to predict an observation itself, take $Y=O$. Optimizing a decision from a partial observation generally has a different target.

On finite pairs use breadth-first search in unweighted steps, or shortest paths for nonnegative costs. Return a separating word together with all earlier layers or feasible distance potentials. An exhaustive closed set of agreeing reachable pairs certifies equality. A depth cutoff by itself gives only a bounded result. The braid proof bypasses an infinite graph by giving a complete panel for equality.

### Decisions, errors and the price of forgetting

For a fixed disclosed continuation and finite menus with nonempty feasible sets assign infinite regret to infeasible actions. For a feasible action put $r(h,c,a)=L(h,c,a)-\min_{b\in F(h,c)}L(h,c,b)$. Let $A_\epsilon(h,c)=\{a\in F(h,c) : r(h,c,a)\le\epsilon\}$. If feasibility itself fails, report that event separately to avoid subtracting two infinities. For a common disclosure domain,
\[
 R_{\rm after}(B)=\sup_c\min_a\max_{h\in B}r(h,c,a)
 \ \le\
 R_{\rm before}(B)=\min_a\sup_c\max_{h\in B}r(h,c,a).
\]
With promised legality restrict each maximum to still possible histories. If the first choice affects later outcomes, the object minimized over is a policy with an action at each permitted information set. A two-continuation example with disjoint unique zero-cost actions and unit cost for the wrong choice gives zero after disclosure and one before it. Arithmetic operations, elapsed time, memory, retained bits and wire dimensions need their own price conventions or a Pareto comparison.

**Minimal obstruction criterion.** In a finite block after public side information, collect every inclusion-minimal $E$ for which some disclosed continuation leaves no common acceptable action. For a given panel let $B_h$ be the set of possible received transcripts on history $h$. A common decoder exists exactly when
\[
 \bigcap_{h\in E} B_h=\varnothing\quad\text{for every such }E.
\]
Indeed a shared transcript for an obstruction makes its witnessing query impossible. Conversely the candidate histories for any transcript contain no obstruction and admit a common choice for each disclosed query by finiteness. Take the uncertainty sets from the actual disclosure process. If observations themselves depend on the continuation, apply the test separately to each relevant information set.

* With deterministic noiseless readings a probe covers $E$ when it varies on $E$. Minimize the sum of probe prices subject to covering all obligations. For $e$ known erasures every obligation must be covered at least $e+1$ times. Single-history infeasibility cannot be repaired this way.
* With $t$ wrong values, intersect the radius-$t$ Hamming balls. For exact distinctions this gives the familiar distance test on pairs. For bigger obstructions even pairwise intersection of those balls need not give a common transcript. The radius-one balls about $000,011,101,110$ meet pairwise but have empty total intersection.
* With shared setup costs use the actual joint cost. With adaptive readings use a tree. For a fixed finite pool of obligations, coverage is the cardinality of a union of probe supports. Inclusion/exclusion or the [conditional union tables](campaign25_digits.md) can price overlaps. They must count the same labelled obligations in every term.

### A one-time cover may fail to update

For a finite deterministic controller with hidden history, common observable edit letters, arbitrary initialization from the history and no hidden resource beyond its state, use a **closed cover**. Each block must have a common answer at every current query. Each public letter sends its entire possible successor set into one block. Under promised inputs omit impossible successors, otherwise include rejection. A solution implements a controller by picking an initial containing block and one successor block for each state and edit. In reverse, histories that can reach each controller state form such a cover. This proves equality of minimum counts under those assumptions. If the state is required to be a function of the current object alone, use a partition or prove that overlapping block assignments can be made consistent. Compare [closed covers in machine minimization](https://web.cecs.pdx.edu/~mperkows/temp/025.Berkeley-fsm-minimization.pdf#page=28).

For example let four histories be cyclically permuted by one edit. Give history $i$ acceptable answers $\{i,i+1\}$ modulo four. Adjacent pairs share an answer after every number of edits. Two blocks cover them statically. A two-state updating controller would have to cover with two disjoint adjacent pairs. The edit sends either pair across that partition. In fact using any pair forces all four adjacent pairs under repeated updates, and singletons also require four states. This is a strict two-versus-four gap. Nontransitivity of pair compatibility and failure of a whole intersection despite pairwise compatibility are logically distinct.

For multi-input rules test **jointly reachable** tuples, retaining shared occurrences, ownership, deadlines, signs and the witness checker. Taking the Cartesian product of marginal possibilities can introduce impossible tuples. Dropping correlations can also silently combine incompatible witnesses. Linear representations permit kernel and Smith tests only for the specified coefficient ring, input class and allowed maps. Any learned relaxation must replay the original typed problem.

## Three transfers tested before scheduling XXVI

### From the braid panel to the actual XXV decision failures

Take the six failed maximal groups at [one edit](../artifacts/campaign25/fold.json) as six separate, **publicly identified** blocks. Retain the same chosen coordinates of the original nine-bit mask on every block. The query discloses a no-op or one insertion, then one of the [25 price cells](../artifacts/campaign24/dispatch.json). A decoder must supply one common optimal action for every possible true history. No additional history is available.

Across all 250 query contexts the six groups contain **ten distinct minimal bad triples**. Eight fail on 68 contexts each and two on 153 each. All their pairs are compatible. The pilot enumerates subset intersections and then replays received cells directly.

| Channel | Exact minimum retained coordinates | Certificate |
|---|---|---|
| Exact | 1 | Either bit 0 or bit 5, numbering from the least significant bit. |
| One disclosed erasure | 2 | Only the pair 0 and 5 works at this size. |
| One unknown wrong bit | 4 | Thirteen panels attain the bound, including 0,1,2,5. |
| Two unknown wrong bits | Impossible | Even the full received word 507 is within two bit flips of each of the masks 219, 443 and 504. At no insertion and cell 8 the three optimal sets have empty intersection. |

The messages here are raw coordinate subsets with no repetitions. This local repair result leaves the global public-horizon bounds 273 and 482 intact. Removing the block address, changing when it arrives, or requiring the full set of tied actions changes the problem.

### From the derivative to identifiable changes

Enumerate the 132 seven-leaf trees with left subtree size increasing and recursively ordered children. Encode a node by `(left)right` and a leaf by the empty word. Use tree zero as the reference. Reconstruct the two undirected graphs independently by rotations and by reconnecting adjacent endpoints on either bank of a diagram, discarding loops and stationary moves. This reproduces the 330 and 476 edges of Theory 201.

For each vertex $i$ let $s_i$ be column $i$ of the centered derivative divided by two and reduced modulo two, with $s_0=0$. Division occurs over the integers before reduction. In particular these readings require precision modulo four in the original centered table. For each undirected edge take $s_i+s_j$. The rank before observation is the binary incidence rank, the number of vertices minus the number of components including isolates.

| Edge family | Edges | Components | Incidence rank | Observed rank | Distinct edge changes |
|---|---|---|---|---|---|
| Common | 210 | 1 | 131 | 121 | 210 |
| Rotation only | 120 | 32 | 100 | 100 | 120 |
| Temperley–Lieb only | 266 | 1 | 131 | 121 | 266 |

The rotation-only span survives injectively. Either connected family spans the full augmentation lattice already over the integers by summing along paths, so each encounters all ten binary losses. Every individual vertex and every one of the 8,646 unordered vertex pairs nevertheless give distinct signatures within their respective classes.

**The first possible collision has support 20.** Append a parity coordinate and compute the kernel of the 132 columns $(1,s_i)$. Exhausting its $2^{10}$ elements gives 12 words of minimum positive weight 20. The [archive](../artifacts/campaign26/retention_pilot.json) contains the entire weight distribution and one support. With parity known, every subset of at most nine vertices is identifiable by its binary sum, since the symmetric difference of two candidates has size at most 18. Splitting a weight-20 support gives two indistinguishable ten-subsets. This is a sharp sparse recovery threshold. It makes no claim that the two halves are reachable by particular physical edits.

### From the proof-fibre heuristic to legal Catalan paths

The historical [proof-fibre guide](/home/ogi-agent/poly_complex/poly_complex/proof-fibre-metric-search-guide.md) reports 2,504 to 2,146 expansions on 346 tasks. We tested the principle on new graphs. On each family set $L_j$ to the maximum absolute change of loop count against matching $j$ along a legal edge. Use
\[
 h(v,g)=\max_{j:L_j>0}\left\lceil |\ell(v,j)-\ell(g,j)|/L_j\right\rceil .
\]
An empty maximum is zero. Each coordinate changes by at most one after scaling and rounding, hence the maximum is consistent and admissible. For shared and TL-only moves each reading changes by one. For the 120 rotation-only moves the largest changes per edge are 2,3,4,5 with frequencies 56,30,20,14. A universal step bound of one would be unsafe there.

For every ordered reachable pair of distinct vertices compare A* with zero, the first reading alone and all readings. Use priority $(d+h,d,\mathrm{vertex})$ with $d$ the cost so far. Count nonstale pops including the goal. Compare every distance to independent breadth-first search.

| Family | Tasks | Zero | First | All |
|---|---|---|---|---|
| Common | 17,292 | 1,158,564 | 1,115,134 | 846,936 |
| Rotation only | 2,218 | 41,222 | 37,609 | 30,315 |
| TL only | 17,292 | 1,158,564 | 1,093,383 | 591,764 |
| Total | 36,802 | 2,358,350 | 2,246,126 | 1,469,015 |

All distances agree. Expansions fall by **37.71%**. The all-reading implementation shares 17,424 loop counts, checks 78,672 edge-coordinate differences to build the bounds and evaluates 6,899,904 coordinate displacements across the three all-goal tables. A first-coordinate implementation alone needs 52,272 displacements. The pilot measures expansions and arithmetic counts. A wall-time advantage is open.

## Where the framework applies across the register

The rows below group the **39 inherited** assignments by the controller or certificate they require. The [plan](campaign26_plan.md) retains their individual questions and controls. A measurement is an input to a search. The decision and its proof must still make sense in the original domain.

| Lines | Histories and legal futures | Required decision, cost and certificate |
|---|---|---|
| `faces`, `digits`, `incidence` | Labelled charts with the actual insertions, deletions and signed intermediate restrictions | Select pivots or supports minimizing extra cost. Replay both orders, all ties and failed proper subsets. |
| `harmonics`, `witness` | Conditional observations or endpoint coefficients under further readings and precisions | Separate the requested signs, prices or actual edits. Charge degrees or probes and certify a cover of the right ambiguity sets. |
| `paths`, `exchange`, `transport` | Based placements and legal signed paths with inverse and address constraints | Give the first separating word or cheapest common replacement. Lower-bound cost on the product graph and replay the physical path. |
| `rdic`, `packing`, `marks` | Damaged structures, successive losses and questions with reset and disclosure deadlines | Minimize the price or depth of an attainable restoration policy. Include impossible repairs, whole intersections and replay of actions. |
| `union`, `fold`, `target-code` | Hidden source masks and pending labelled updates with public or hidden horizon | Minimize states. Give a closed cover or quotient with explicit successors and a matching obstruction bound. |
| `lifts`, `jets` | Partial arithmetic records and lawful next digits or endpoint edits | Track the first incompatible coefficient and minimum continuing correction cost. Verify a child or prove persistence over the specified ring. |
| `wires`, `wire-recovery` | Joint supports or local maps with delayed assistance and specified site partitions | Minimize scalar allowance or dimension. Keep exact maps, cut witnesses and a separate fused comparison. |
| `fox`, `clocks` | Parameter collisions or marked product spaces followed by one physical reading | Restore uniqueness at minimum acquisition price. Check signs, boundary strata, kernels and an admissible inverse. |
| `phase`, `dispatch` | Hidden scenarios with time, price or threshold disclosure | Minimize regret or question depth. Certify the order of decisions, worst scenarios and complete tie sets. |
| `variations`, `representations` | Partial coefficient tables followed by square completions or common edits | Minimize exponent or prefix length. Verify both laws, before and after the edit, in exact arithmetic. |
| `pascal`, `chiral` | Ordered multiplicities, marked currents, changing positions and resets | Minimize labels or epochs. Replay interpolation, commutators and the alternating obstruction under each operation. |
| `comparisons`, `rotations`, `angles` | Parenthesizations, edited supports and legal attachment or rotation moves | Select a valid edge, path or program. Charge travel and rebuilds, retain all path ties and check failures on held-out shapes. |
| `walsh`, `boxes`, `compiler`, `stock`, `eml` | Shared live values, signed operations, service ownership and future requests | Optimize arithmetic and peak storage separately on the joint dependency graph. Replay every prefix, last use and rebuild. |
| `matrix`, `rank-nine` | A residual and active spans on one host, followed by additional rank-one terms | Verify common lifts or exclusions. Count effort and unresolved addresses separately for the two populations. |
| `steering`, `execution`, `primes` | Budgeted searches, unfinished work and warm states at future stopping points | Choose a schedule. Report check costs, actual misses and regret on frozen held-out workloads alongside exact witnesses. |

## Reproduction and follow-through

Run from the repository root. The optional Sage check performs the larger exact determinants.

```sh
python -B -m composition.retention_pilot
python -B -m unittest test_retention_pilot test_frontier
sage "$PWD/composition/check_planar_sage.py"
python -B -m composition.frontier
```

The [XXVI additions](campaign26_plan.md) prioritize pricing a robust braid panel, testing legitimate descent of an ordered reading, and a costed search transfer to independent tasks. Treat the all-size proof as a target for independent reconstruction. Preserve the limited alphabet, disconnected graph and hidden-address cases as controls.
