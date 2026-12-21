# Larch3 and Strassen · Continuations, counts and actions

[Campaign XXXII](campaign32.md) · [Joint proposal at the tested revision](https://github.com/ognian-/ogi-phylo/blob/360f9a98cb1b62ea9716de5ceb2a6390d524c96a/publication/strassen-collaboration.md) · [Local replay and input locations](thirtytwo/protocol.md)

The experiment uses the Larch3 inputs at `360f9a98cb1b62ea9716de5ceb2a6390d524c96a` and the named A13–A15 and B15 result sets. All new code and outputs live here. The proofs below take the archive's admissible regional families, filters and site scores as premises. They make no claim about unrestricted optimal phylogenies.

## Which questions can we settle without building the full chart?

Let $T$ range over legal interiors of a fixed cut. The exterior class $i$ has score $p_i(T)=c_i+\sum_s [X_s(T)\cap Y_{is}=\varnothing]$ after a common interior offset. An unknown class is fixed for the duration of a probe experiment. One question names an interior and returns this integer score. The budget counts questions along one path. Finding the interior, validating it, installing every query in a policy and summing an entire language have separate costs.

### Price equality from two-site counts

After absorbing constants, write $\Delta(T)=p_i(T)-p_j(T)=d+\sum_s g_s(X_s(T))$. Use the actual positive weights of the legal trees. Write $N$ for total weight and $H_s,H_{st}$ for the weighted marginal and joint histograms. Then

\[
 \sum_T w_T\Delta(T)^2=N d^2+
 \sum_{s,x} H_s(x)(2d g_s(x)+g_s(x)^2)
 +2\sum_{s<t,x,y} H_{st}(x,y)g_s(x)g_t(y).
\]

Zero proves equality on the entire domain. A nonzero first moment already proves a difference. Equal means alone lose the signed cancellations shown below. The joint histogram counts two sites on **one** tree. Multiplying marginals would also count pairs of trees and can invent impossible states.

[The d6 implementation](thirtytwo/stems.py) projects the retained regions and solves the remaining required junction with its forbidden unions. It checks every marginal's mass against the archive and both projections of every two-site histogram against the single-site ones. These are counts of retained interiors. The total tree counts never have to fit in a machine word. [Archived histograms and scores](../artifacts/campaign32/stems.json) allow a replay with no sibling files.

| Box | Required children | Signed inequalities, reroot / palette | Equal pairs among 153 | Price functions | Fixed / adaptive probes |
|---|---:|---:|---:|---:|---:|
| 3 | 43 | 438 / 416 | 4 | 14 | 3 / 2 |
| 6 | 43 | 438 / 416 | 4 | 14 | 3 / 2 |
| 125 | 18 | 324 / 306 | 7 | 12 | 2 / 2 |

In boxes 3 and 6 the 34 marginals already settle all comparisons by constant terms and nonzero means. For box 125 we additionally compute the 45 joint histograms needed by the expansion under each filter. Here too, every zero mean is a genuine equality. The seven equal pairs are $(1,2),(3,4),(5,6),(9,10),(11,13),(11,14),(13,14)$. The last three pairs describe one class. The result is a partition of the same 18 IDs under each filter. It does not imply each ID can win at the global optimum.

### Why boxes 3 and 6 need three fixed questions

At a biallelic site encode a specified singleton as $+1$, its opposite as $-1$, and their union as 0. Fitch join is the sign of the sum in these coordinates. If $x_i+x_j\le0$ and $y_i+y_j\le0$, then $x_i+y_i\le-(x_j+y_j)$. Taking signs preserves the inequality since sign is monotone and odd. Thus each such inequality true on every legal child projection holds on every binary resolution, including those surviving bans.

For sites 166, 1125 and 1701 orient toward C, T and A. In both boxes the 43 required children project to $(-1,-1,-1)$ with multiplicity 31, the three choices with one positive and the other two negative with multiplicities 6, 2 and 2, and one each of $(0,0,-1)$ and $(0,-1,-1)$. Every pair sums to at most zero. The [pair formulas](../artifacts/campaign32/stems.json) give these necessary and sufficient events for separation at root $(a,b,c)$.

| Exterior IDs | Scores differ exactly when |
|---|---|
| 5 and 6 | $b=1$ |
| 11 and 13 | $c=1$ |
| 7 and 12 | $a\ge0$ |

At most one of the three events can occur on one tree. Each occurs somewhere. The three published trials 3, 39 and 52 distinguish all 14 functions. For adaptive reading, ask 52 first. Replies 305, 307 and 308 use trial 3, reply 309 uses trial 39, and all others already determine a price function. One question cannot suffice since classes 5, 11 and 13 are distinct and $p_{11}=p_5+1$, $p_{13}\in\{p_5,p_5+1\}$. The [interface replay](../artifacts/campaign32/interfaces.json) checks the policy on the published probe scores. All three probes are still needed across its branches.

### Why box 125 changes the answer

The signed triangle survives but two of its three demands become equalities. [Two named interiors](../artifacts/campaign32/named.json), trials 1 and 13 of the seeded search, separate all 146 unequal pairs. Each contains 94 internal clades on 95 tips. [Construction](thirtytwo/named.py) selects retained regional rules shared by both filters, checks the required and forbidden masks, and recomputes Fitch states from the original tips. There are 26 distinct separation patterns from the 1,024 attempts. The sample supplies the upper bound.

For the lower bound take IDs $1,3,5,7,8,11,12,18$. For every pair, insert the individual site minima and maxima in its formula for $\Delta$. Even this product relaxation gives $|\Delta|\le6$. Eight distinct functions therefore take values among at most seven consecutive integers on any single input. This proves two questions necessary on the full retained family. The lower bound is independent of the sampling procedure.

## Price equality, tie equality and coverage

### d2 box 107

The [comb experiment](thirtytwo/contexts.py) runs inside the pinned A15 verifier on the root and four signed branches. It receives child buckets, surviving exterior IDs, legal-prefix bans and product bounds. These inputs already include the cost of making the local charts. The aim is to avoid enumerating every joint interior at the large junction. Distinct signed branches keep their own banned prefixes and exterior rivals.

For each child and pair first bound both directed losses over the relaxed product. Two zero endpoints prove equality. Independently of the stored witness addresses, take the child, then two distinct ordered siblings, then the remaining siblings in index order. Reject a banned prefix. Use the first retained profile in each sibling and try surviving exteriors. Reroot at the child to score the whole bucket at once. For every selected separator, recompute the full cost in forward order. Stop only when every remaining pair has a legal separator.

| Branch | Blind legal context evaluations | Saved separating contexts | Equal / distinct pairs |
|---|---:|---:|---:|
| root | 84,763 | 18 | 35 / 66 |
| −− | 169,516 | 18 | 35 / 66 |
| +− | 162,934 | 18 | 35 / 66 |
| −+ | 84,763 | 18 | 35 / 66 |
| ++ | 81,472 | 18 | 35 / 66 |

The [records](../artifacts/campaign32/contexts.json) separately cross each stored prefix rotation with every surviving exterior and minimize the number of contexts covering all distinguishable pairs **within that comparison menu, separately by child**. This gives another 18 per branch. Over those 546 evaluations, 25 of the 505 pair comparisons have a zero signed sum and positive sum of squares. A positive entry names an actual distinction. Equality relies on the independent product bound. No claim is made that 18 is minimum among arbitrary trees or across children.

### d10 nested cuts

For scores bounded below by the same optimum $b$ on a common legal domain, put

\[
 D(i,j)=\sum_{T:C_i(T)=b}w_T(C_j(T)-b).
\]

The summands are nonnegative. $D(i,j)=0$ exactly when the winning set of $i$ is included in that of $j$. Check both directions for deterministic equivalence. If the legality domains differ, include a rejection symbol or compare legality first. A bound on the prices without a way to restrict to the minimizers generally does not give this test.

Each [nested cut](../artifacts/campaign32/interfaces.json) has two different live acceptance rows up to equality. The sum of inside count times outside count over zero cells is **2,756,148,702,220,415,328,583,680,000** on each. They count the same population. Multiplying the two totals would double count. Composition through a parent is valid if all reachable one-hole contexts are covered and every alternative in a merged state has the same response there. Replace one child at a time, keeping the others legal. For counting, addition also requires disjoint named alternatives.

## A physical witness across every slot

[Builder](thirtytwo/display.py) · [All panels and checksums](../artifacts/campaign32/display.json)

For an exact named subtree store the **set** of physical vertices that can realize it. The acceptance of a proposed child in a slot is the subset of owners permitting at least one of its possible vertices. Intersect across slots. A nonempty intersection supplies a single parent for the whole tuple. Summing the cardinalities of intersections counts routes, which can count the same topology several times.

1. Propagate feasible owner sets bottom up using just unions of alternatives and intersections of slot tests. Deduplicate after every slot. No arithmetic circuit, multiplicities or transition histories are retained in this pass.
2. Start at the root demand. For each hole, intersect a parent demand with the feasible choices of every sibling. Pull the surviving owners back to the permitted physical vertices of the hole. Keep every distinct resulting test. Induction on the outer context gives the list of reachable acceptance tests, since siblings occupy disjoint named spans in this grammar.
3. Drop the first pass's table. Build counts bottom up by the vector of nonempty intersections with those tests. At an unfinished parent use the suffix columns still to come to refine the tests. Keep one representative for each vector. Substituting it preserves every possible final answer. Child topology tuples on a fixed named partition form disjoint products and different partitions distinguish named splits. Sum equivalent alternatives once, and propagate the support of each marked span through the resulting circuit.

The optimized graph needs 28,421 Boolean summaries, 17,115 tests, 13,582 arithmetic states and 86,362 gates. The old forward reference has 26,623 states and 95,203 gates. The offline reconstruction uses 85,416 gates. The new construction matches the state count of that reconstruction while spending 946 more gates. All 8,545 marked entries agree with the reference and the pinned support digest. Eight named panels and 96 generated product families agree on counts and support. This algorithm still builds the Boolean relation. Its worst case can be exponential. In the identified eight-slot example the 255 possible nonempty subsets give distinct answers to a named sibling test even though the row space has rank eight.


### What the construction actually cost

The [optional measurement](thirtytwo/display_profile.py) loads the optimized graph, collects garbage, then starts one-frame Python allocation tracing. It times the complete call through root and marked evaluation. The graph and loading costs are excluded for both methods. Two fresh processes per method, in the order reference, context, context, reference, gave these measurements on Python 3.14.

| Builder | Peak traced bytes in both runs | Elapsed seconds under tracing |
|---|---:|---|
| Forward truth table | 67,559,760 | 8.92, 9.32 |
| Context construction | 48,456,292 | 20.59, 21.22 |

This is a 28% reduction in peak traced allocations with a substantial time cost. The numbers are local observations. They exclude untraced native buffers and do not estimate a native Larch3 implementation or all-process memory. The next comparison should bound the cost of the Boolean pass itself.

## Does an edge's role in a surviving cycle change the decision?

[Features](thirtytwo/temporal.py) · [Per-start decisions](../artifacts/campaign32/temporal.json)

On each of 105 starts the A15 reader checks 24 actions and 414 tested pairs. The observations cost $590+6+414=1,010$ before a choice. Select one legal ordered pair and pay 22 for its final scan. Compare the completed price against the already available minimum and against the oracle best of all legal continuations. The archive has 30,948 legal orders. Lineages with the same numeric prefix are held out together, including forced variants. No third-scan prices enter the features.

For the first three distinct quotes $b$ use graphs at $b$ and $b+1$. An unordered edge exists when some legal order meets the cutoff. On the flag complexes over the binary field, delete the edge associated to the candidate and record changes in both first Betti numbers, the inclusion rank and the rank with the late target held fixed. The last measurement asks whether a surviving class needs this edge early. Each unordered edge enters once, irrespective of how many orders witness it. Keep the candidate's actual order for its direct features and charge. Only 132 ordered candidates have any nonzero cycle coordinate.

Fit the sibling's direct ridge predictor on training lineages, then fit each extra feature group to its training residuals. Use endpoint degrees, common neighbours and edge incidence as the graph control. Permute the cycle vectors within each menu with seed 320 as the negative control. The direct predictor, degree correction, cycle correction, combination and permutation each win 13 of the 16 available strict improvements. Price alone wins 12. Total regret is three versus four, respectively. All five fitted rules sum to 34 for the ranks of the first winning choices, versus 44 for price. The added features earn no steering role on this test.

These are inclusions in quote, conditional on one history. A labelled temporal map between changing founder menus remains to be constructed. In particular a pairwise summary cannot settle the joint d10 exception/control comparison without the larger relation. The next experiment should freeze the test on genuinely new founders and report any disagreements in action identity even when totals tie.
