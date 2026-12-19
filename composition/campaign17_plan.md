# Campaign XVII assessment · Which labels recover an optimal computation?

19 December 2026 · [Campaign XVI](campaign16.md#next-experiments) · [Pilot](schedule_pilot.py) · [Evidence](../artifacts/campaign17/schedule_pilot.json) · [Tests](../test_schedule_pilot.py)

**I recommend adopting the four-line proposal as a recurring experiment in Campaign XVII.** Two tasks have certified optima. On the Jones graph we choose an order for fourteen tests. On a fixed Hadamard placement we choose which legal changes to share. Use labelled inclusion–exclusion, Walsh characters and marked Pascal coefficients as alternative ways to tell instances apart. The first transfer experiment should price one signed forest and its rebuilt circuit on the same ordered outputs.

Ognian Milanov's handoff *From phylogenetic parsimony to arithmetic composition* supplies the organizing question, the four-test example and the proposed comparisons. The two batches of actual Jones tuples, the projection by consumer set and the common-tree tests below are additional pilot results. The full XVII experiments are proposed in [section 5](#5-proposed-campaign-xvii).

| What the planner already knows | What survives | What else the pilot needs |
|---|---|---|
| Batch size, failure histogram and all labelled singles and pairs | Same number of unit tests at optimum on the two Jones batches | One bit from a particular triple to select an optimal order |
| All unweighted failure masks | Every survivor count | A price comparison can still reverse with operand width |
| Tree shape, ordered distances and labelled first-step incidences | Exact price on all 11,040 archived placements | Two fixed parity bits for a common decoder, or three fixed individual bits |

## 1. What the four descriptions preserve

Use the [object-per-dimension record](../poly_complex_atg.md#object-per-dimension) to distinguish the carrier, support, ordered factor count, exposed labels and execution state. Record chain and coherence degrees only when they have a defined role. A degree-three term can involve two distinct tests, one odd multiplicity and one stored value used twice.

For a supplied tuple let $b_i$ indicate failure of signed residual $Q_i$, and $f$ be its failure set. Set $F(z)=\prod_i(1-z_i b_i)$. A batch sum of $F(\mathbf1_S)$ counts the survivors after testing $S$. The same count comes from labelled inclusion–exclusion or from averaging the batch sums of $F(2\mathbf1_T)=(-1)^{|T\cap f|}$ over $T\subseteq S$. For $|T|=d$, the coefficient of $\prod_{i\in T}y_i$ in the batch sum of $(\sum_i y_i b_i)^d$ is $d!$ times the labelled intersection. Each ordering contributes once. Perform the division over the integers. Reducing the coefficient modulo two first would erase it for $d\ge2$.

Forgetting the $y_i$ first retains the moments of $|f|$. On a fixed support of size $j$ the ordered coefficient counts onto maps from $d$ slots, giving $j!S(d,j)$. This agrees with the [ordered Pascal construction](pascal_routes.md#1-three-ways-to-multiply-a-sum-by-a-copy) and differs from selecting an unordered subset once. The multinomial norm identity for the signed residuals gives $(\sum_i Q_i^2)^d$. The zero set detects positivity of $(k+2)(1-\sum_i Q_i^2)$ on nonnegative integer tuples. Exact polynomial evaluation still needs magnitude information. Rejecting a tuple says nothing about the existence of another witness for the same $k$.

**Earlier results set the baseline.** [V](campaign5_primes.md#1-ownership-and-the-cost-of-order) already proved that labelled intersections through order $m-1$ suffice for arbitrary unit-test ordering and $m-2$ can fail. The final union is never a prefix needed to charge another test. [VII](campaign7_walsh.md#labelled-first-steps) already compared first moves on all eight-leaf shapes. [VIII](campaign8.md#5-execution-on-new-inputs) and [IX](campaign9.md) already checked the weighted survivor formulas against direct planning. The new question concerns the least additional data required to return an executable optimum, including ties.

### A criterion for a common decision

For a fixed family of instances $B$ with identical summaries let $c_b(p)$ be the charge for plan $p$ on instance $b$, taking infinity for an illegal plan. For a finite plan set with finite individual optima, the best excess cost when sending no further information is
$$
 L(B)=\min_p\sum_{b\in B} c_b(p)-\sum_{b\in B}\min_p c_b(p).
$$
Every summand of the excess is nonnegative. Thus $L(B)=0$ exactly when one plan is optimal for the entire class. For one order on the same Jones graph, concatenating the batches computes the first minimum directly. For several classes split by extra measurements, test every remaining class. Pairwise agreement alone need not give a common plan for three or more instances. For arbitrary messages, cover each class by the fewest sets of instances served optimally by one plan, as in the [earlier compiler pilot](campaign13_labels.md). A fixed measurement family imposes further constraints.

## 2. A one-bit distinction on actual Jones tuples

**Control from the handoff.** Among all four-bit rows take odd parity on positions $123$ for one population and $124$ for the other. The pilot enumerates all 24 orders per population, all 16 restrictions and the ordered slots of each square-free coefficient. Each population admits six orders of cost 14 and eighteen of cost 15. The optimal first triples are disjoint. At $123$ the intersection counts are 2 and 1, the Walsh sums are $-8$ and 0, and the marked cubic coefficients are 12 and 6. A single bit works when the planner knows the two-case family.

The same construction strengthens V's lower bound even if all unlabelled moments are supplied. Choose odd parity on all but one of $m\ge 3$ positions and leave the omitted bit free. Change which bit is free between populations. The rows are related by a coordinate permutation, so their weight histograms agree. Every restriction to at most $m-2$ bits is uniform. Just before the last test there are zero survivors if the free bit is last and one otherwise. Thus the optimal last tests differ.

**Test on the actual graph.** Use seven distinct nonnegative 26-tuples per batch. Only four of the fourteen equations ever fail. Numbers below refer to [the repository's residual order](residuals.py). Each set lists the failed tests of one tuple. Repeated failure sets can come from distinct tuples.

| Batch | Four varying rows | Three common rows |
|---|---|---|
| A | $\{5\},\{8,11\},\{4,11\},\{4,5,8\}$ | $\{4\},\{5,8\},\{8,11\}$ |
| B | $\{11\},\{5,8\},\{4,5\},\{4,8,11\}$ | $\{4\},\{5,8\},\{8,11\}$ |

To construct the rows start with [V's small near solution](campaign5_primes.md#4-compiling-fourteen-simultaneous-constraints). Set $e=32+u'$ and add $v'$ to the coordinate $v$. Use $u',v'\in\{0,1\}$ for the varying rows. To switch failure 5 to failure 11 repeat V's large construction with the new $e$. In detail, compute
$$
 o+Y\sqrt{e(e+2)}=(e+1+\sqrt{e(e+2)})^e,
 \quad a=m=Y/e-1,\quad y=2a,\quad v=y-3+v',\quad x=2a^2-1,\quad s=1.
$$
The first odd term of $Y$ has factor $e$ and every higher odd term contains $e(e+2)$. The extra failure 4 is controlled by $u'$ and failure 8 by $v'$. For the common rows use the small solution with $e=0,o=1$ for failure 4 alone and $u'=0,v'=2$ on the two branches for the other two rows. All fourteen signed residuals are checked directly.

Both batches have two single failures, four double failures and one triple failure. They agree on the full union, every unlabelled moment and all labelled intersections through degree two, including the ten inactive labels. The difference at $T=\{4,5,8\}$ survives in all three labelled descriptions.

| Batch | Intersection at $T$ | Walsh sum | Marked cubic coefficient | Optimal live prefix | Unit checks | Shared nodes including tests |
|---|---:|---:|---:|---|---:|---:|
| A | 1 | $-5$ | 6 | $8,4,5$ | 11 | 103 |
| B | 0 | 3 | 0 | $8,4,11$ | 11 | 113 |
| Best single order on both, summed | | | | $8,4,5,11$ for nodes | 23 | 228 |

The prefix $8,4$ leaves just one tuple in each batch. The remaining failure differs. The full fourteen-test dynamic program and independent replay of all 24 active orders agree. An always-passing test moved behind the last rejection saves its own check and can only defer the first use of shared nodes. The two optimal live prefixes are unique for both cost models. Suffixes after the last rejection are free. Node prices count loads, arithmetic operations and zero checks with memoization per tuple.

**One bit saves 12 node charges or one unit check across the two batches.** Without that bit the best common node cost is $228$ against $103+113=216$. The bit $[|A_4\cap A_5\cap A_8|>0]$, with $A_i$ the failure set of test $i$, selects a winner. This is a communication result on two known batches. Generating the bit from previously unexamined tuples may cost more than it saves.

### When even complete failure labels lose the decision

Take the small near solution and change only $g$. Either input fails exactly $Q_2,Q_5$. All Boolean intersection data coincide. The [width model](six/transfer.py) and [IX's frozen calibration](../artifacts/campaign9/calibration.json) both reverse the winner.

| $g$ | Width charge for $Q_2$ | Width charge for $Q_5$ | Calibrated charge for $Q_2$ | Calibrated charge for $Q_5$ |
|---|---:|---:|---:|---:|
| 1 | 46 | 353 | 3,072 | 3,404 |
| $1+2^{1024}$ | 13,356 | 353 | 4,933 | 3,404 |

On a single rejected tuple picking either failing test first pays for just its dependencies and check. Earlier passing tests can only add work. These are model charges. The calibration is a fixed table from a previous run.

## 3. A smaller exact representation for weighted planning

Fix one arithmetic graph, a fixed order shared by the batch, a fresh memo table per tuple, and an evaluation that uses all dependencies of each reached test. Let $U$ be the nonempty set of tests consuming a node. Let $h_U(f)$ total the charges of all such nodes over tuples with failure mask $f$, including singleton groups for the checks.

**Forget the failures in $U$ when pricing this group.** Store
$$
 H_U(a)=\sum_{f\setminus U=a}h_U(f),\qquad a\subseteq [m]\setminus U.
$$
After prefix $S$ a surviving tuple has paid for the group if $S\cap U\ne\varnothing$. Otherwise $f\cap S=(f\setminus U)\cap S$. The next test $i$ therefore has exact incremental cost
$$
 \Delta(i\mid S)=\sum_{U\ni i,\ U\cap S=\varnothing}
                 \sum_{a\cap S=\varnothing} H_U(a).
$$
A subset zeta transform on each smaller cube supplies every requested sum. All transition prices and hence every tie are preserved. The proof also gives a degree bound. If at most $s_U$ failures outside $U$ occur on any contributing tuple, use weighted labelled intersections on the complement through order $\min(s_U,m-|U|)$, including degree zero. All higher terms vanish. This strengthens the handoff's global sparsity bound for shared nodes.

On the Jones graph the 35 groups need $\sum_U 2^{14-|U|}=159{,}400$ dense entries, down from $35\cdot2^{14}=573{,}440$. This saves **72.2% of the table entries** before considering sparsity. The pilot compared every one of those 159,400 sums against explicit survivors using the operand charges on the concatenated batches. This count excludes indexing and planning overhead. A fixed per-node price permits still simpler sharing of the unweighted survivor counts. Changes of graph, branching inside tests or eviction of stored values require a fresh analysis of what has been paid for.

## 4. Equal prices and incompatible Hadamard trees

A saved clade sum can flip its signs in one operation only at a uniform clade. The first occupied degree of the inverted split polynomial gives distance from the centre. Connecting several outputs permits common prefixes and calls for the [legal graph](campaign7_plan.md#1-two-trees-with-different-jobs). The pilot independently solved and replayed the balanced controls at centres 5 and 17. Both have sorted distance profile $(2,2,2,2,3,3,3,3)$. The minima are 12 and 14 changes, giving 20 and 22 core operations including setup and halving. Restoring all eight scales gives 28 and 30.

### The decoder and its side information

Use the [VII census](../artifacts/campaign7/trees.json) with its 480 canonical placements on each of 23 shapes. Give the planner the labelled shape and, for each ordered output, its distance from zero and the exact set of neighbours of zero that begin a shortest path to it. Require the planner to return **one optimal tree of relative state changes**. The executor plugs in the placement's signed input wiring and reads the requested outputs for free. It may not redesign the changes, permute the leaf positions of the tree or prune a larger program according to hidden labels. If the planner receives the full input order and centre it can already reconstruct the placement.

The full first-step summary leaves 206 classes of size two and 12 of size four. All 278 pairs within these classes agree on the minimum number of changes, recovering VII. **None of the 278 pairs admits a common optimal move tree.**

For two target sets with common optimum $k$, one legal tree works for both exactly when their union and zero lie in a connected set of at most $k+1$ vertices. Necessity follows by counting vertices. A spanning tree of such a set suffices, and optimality on either target forces the budget to be tight. Starting with the required vertices, take any connected component if the current induced graph is disconnected. Every connected extension must include a neighbour of that component outside the set. Branch over all such vertices, using the smallest frontier first. Exhaustion at the vertex budget proves failure. We used the archived individual prices and ran this new test on every matched pair.

For example, shape 14 at placements 37 and 53 has centre 5 and the following ordered targets, with indices starting at zero.
$$
 (5,48,86,99,10,63,89,108),\qquad
 (5,48,105,92,10,63,102,83).
$$
The pilot recomputes each optimum as 14 changes, verifies input and output signs, checks liveness and restores the scales. Their union with zero already has 13 vertices. The tests independently exhaust all $\binom{115}{2}=6{,}555$ possible pairs of extra vertices. None connects the required vertices, even allowing an unused extra vertex.

### How many extra bits?

Pack the eight ordered normalized target masks as 56 bits $x_{7i+j}$, with output index $0\le i<8$ and leaf index $0\le j<7$. Global sign fixes the eighth bit of each mask to zero. A fixed pair of measurements works for every ambiguous class in this census,
$$
 (x_{10}\oplus x_{25}\oplus x_{28},\quad x_{21}\oplus x_{46}).
$$
The two bits separate every conflicting pair, so the augmented summary identifies a placement in the census and permits exact synthesis or lookup. A class of four pairwise incompatible placements forces at least four messages. Thus **two bits are optimal in the worst case**. If the measurements must be fixed individual coordinates, three suffice, for example $x_{11},x_{18},x_{39}$. All $\binom{56}{2}$ pairs fail. The archive stores the 20 distinct XOR differences and the matching placement indices for replay.

This is an in-sample result on the canonical representatives. The parity measurements read five coordinates and cost three binary XORs if computed from scratch. Two output bits measure communication. They do not measure preparation time, circuit savings or an ATG wire dimension. For an ATG comparison supply sites, coefficient ring, allowed maps and the resource separately, as in [XVI's direction-record calculation](campaign16_math.md#g-direction-records).

## 5. Proposed Campaign XVII

Keep [all of XVI's recommendations](campaign16.md#next-experiments). Add **J · Recovering optimal plans from retained labels** with shared experiments in A, D, E and I. The central hypothesis to test is whether a small fixed set of labelled measurements transfers to new instances of the same decision problem. Across different decision problems transfer the test for common optimality, then learn the labels appropriate to each carrier.

| Priority | Extension | Evidence to require |
|---|---|---|
| 1 · E and J | Build matched Jones families from both near solutions, independent perturbations and fresh early and late failures. Preserve signed residuals, failure masks, node consumers and operand widths as reference data. | Compare unit, shared-node, width and calibrated charges. For each degree report ambiguous classes, the best common excess cost and minimum additional measurements. Keep synthetic passes separate. |
| 1 · I and J | Compare the projected table with full zeta, Walsh, sparse failure masks, explicit survivors and greedy ordering. Use marked Pascal coefficients for exact cross-checks at small degrees. | Verify every charge and recover an optimal order under ties. Count construction, storage, measurement reads, planning time, replay, peak width and reuse needed to break even. Include the same costs in the one-panel union experiment. |
| 2 · D and J | Freeze the two parities above. Test new labelled placements and [VIII's extra sums and second centres](campaign8_walsh.md), rebuilding their legal graphs. | Check price ambiguity first, then common-tree feasibility. Compare fixed bits, parity measurements and adaptive choices at equal information budgets. Report any counterexample with replay. |
| 2 · A and J | Start with the signed forest on Smirnov walk 2. Compare its live sums with a joint rebuild for the same forms and the same product list. Then permit the planned output resynthesis. | Identify the first loss of a usable sum. Charge shared gates once, restore signs and scale, and replay every ordered matrix-unit pair. Restrict optimality claims to the solver's stated alphabet. |

**Evaluation protocol.** Treat the 23 old shapes and the pilot batches as development data. Reserve genuinely new configurations or unseen larger shapes for transfer, using a certified optimum where available. For labelled permutations of an old shape report robustness to relabelling separately. Freeze the measurement rule before opening new cases. Compare direct lookup, exact planning and fitted policies with all acquisition costs charged. Count a negative transfer result as evidence if the distinguishing instances and their schedules are reproducible.

Continue the matrix extension tests, larger overlap deletions, second early mixed Walsh gate, validation delays and independent forward prime-yield checks. Keep paired digit bases, the remaining finite direction-record bounds and mixed partitions, base-58 RDIC identities and the unrestricted rational Fox H question in scope. This pilot supplies no new primality test and establishes no universal equivalence between a tree, a Boolean survivor table and a two-parent circuit.

## Reproduction

Run at repository root with Python 3.11 or later. The pilot reads the checked-in VII prices and IX calibration. It writes deterministic JSON to standard output.

```sh
python -B -m composition.schedule_pilot > /tmp/checked-schedule-pilot.json
cmp /tmp/checked-schedule-pilot.json artifacts/campaign17/schedule_pilot.json
python -B -m unittest -v test_schedule_pilot test_parsimony test_composition7 test_composition8 test_composition16
```

All seven new tests and 46 related regression tests passed.
