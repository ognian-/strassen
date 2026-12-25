# Campaign LIII · Which dates have to survive together?

[Report](campaign53.md) · [Plan](campaign53_plan.md) · [Earlier expiry bound](campaign52_interactions.md#propagating-a-change-through-a-calendar) · [Live products](campaign53_proofs.md#exact-prices-on-the-earlier-explicit-graphs)

## A rotation calendar has an exact price for every expiry budget

On the historical eight-date blocks, with any of the three orderings, **integer tariffs give a closed formula for the transient, for arbitrary concatenations, period lengths and budgets**. Order alone cannot bound the transient, even with the same physical seam, the same expiry action and a single expiry permitted. Fractional tariffs give a counterexample below.

A block starts and ends on the same board $A$. Its required set switches to $B$ immediately. The two boards have eleven keys each, with two or three keys exclusive to each. In addition to the eleven keys keep up to $c=2$ optional ones. The formulas also work for zero or one optional place. Each key has a version that records its entire ancestry. At each step pay rent $r$ per spare chosen, the current tariff per new key, and one per required retained key whose version has to be rebuilt. A new required key receives its correct version on load. The adversary can expire versions **after** the spare choice at each final step. The budget counts expired keys globally. See [the transition checks](fiftythree/_wrap.py) for the precise inherited rule.

### The reset

A seam state is a set of $t$ optional keys with $u$ surviving versions. These are $B$-only keys while $A$ is required. Each possible $B$-only version has all ancestors either $B$-only or identical in $A,B$. The converse holds too. This is checked separately for each pair of physical boards. Valid optional keys form an order ideal in the optional ancestor order.

At the first change to $B$, the state modifies the empty-state bill by
$$
 -qt+t-u,
$$
where $q$ is that step's tariff. The $t$ saves are new-key loads and the $t-u$ charges are missing versions. Shared keys with changed versions already have to be rebuilt. The new spares are $A$-only. Their versions depend on which ancestors the new choice keeps. All were mandatory a moment earlier, so **the incoming state no longer affects the future**. Every starting state has this same additive correction at every positive horizon and budget.

At the final step $A\to A$, loss of the common root destroys all eleven required versions and every surviving optional version. The reset proves that no other expiry, including multiple simultaneous expiries, can cost more. Spending less also preserves more future budget. Thus one expiry suffices for the worst nonempty action, with charge $11+u$ including the next reset. At the terminal step with no continuation its charge is just eleven.

### Which optional tags are worth carrying?

Number the steps 0 through 7. Let $k$ be the last step from $B$ to $A$, $p_j$ the current block's tariff at step $j$ and $q$ the next block's first tariff. To supply a valid optional key across the seam it has to stay through all $8-k$ payments of rent. Its net cost is
$$
 v=(8-k)r-q.
$$
Define the alternative
$$
 a=\min\left(0,\min_{k<j\le7}\{p_j+(8-j)r+1-q\}\right).
$$
A late load saves the next purchase but leaves the version missing. Another possibility is to carry a key with a broken ancestor all the way, costing $v+1$ or more. Extra temporary optional keys after the return to $A$ give no further benefit here. The cost before the spare choice at $k$ is independent of it by the same reset, now from $B$ to $A$.

Use any initial segment of a topological ordering of the optional keys for the valid part. This gives every size up to $c$ with no extra ancestors. For $v<a$, the cheapest clean choice carries $c$ valid keys. Choosing just $u$ valid ones incurs excess at least $(c-u)\min(1,a-v)$. For $v\ge a$ an optimum uses no valid keys. This includes ties. Put
$$
 D=11+c[v<a].
$$

**Integer transfer.** Suppose $x_b$ are future expiry surcharges with budget $b$. At a nonterminal seam and $b>0$, subtracting the clean cost gives
$$
 y_b=\max(x_b,D+x_{b-1}),\qquad y_0=0.
$$
Indeed, a clean optimum with the smallest valid count gives that upper bound. With $v<a$, each omitted valid tag saves at most one on the expiry branch and incurs at least one of clean excess by integrality. With $v\ge a$ even the cheapest expiry hits eleven required tags. This proves both inequalities. The proof uses the single current decision before the expiry is revealed.

### Stabilization

For a period of $s$ blocks let $D_1,\ldots,D_s$ use the cyclic next tariffs. For $h\ge1$ periods make $h$ copies of the list and replace its **last** element by 11. The surcharge is the sum of the $b$ largest entries, taking all if fewer exist. This follows by the transfer from right to left. The clean bill is affine in $h$ starting at one because every interior transition has its cyclic cost and the terminal adjustment is fixed.

Let $m=\max_i D_i$ and $K$ count its occurrences in a period. After subtracting the cyclic clean rate the values on all seam states are nondecreasing from the first period. The first stable positive horizon is
$$
 H_b=\max\left(1,\left\lceil\frac{b+[m>11,\ D_s=m]}K\right\rceil\right).
$$
Before that many periods there are too few maximum entries. At that horizon and thereafter the premium is $bm$. Thus $b+1$ is a uniform upper bound and it is sharp. Observing only the leading clean rate loses the endpoint effect.

[Physical enumeration](fiftythree/rotations.py) checks 239,736 seam action and expiry combinations including all losses of up to three keys. It then uses the actual minimum costs grouped by surviving counts, with a direct scalar minimax step independent of the formula. All 432 two-block controls match the prior state counts, rate, upper fee and budget-two transient. At budget three, 400 require two periods, 16 three and 16 four. Three-block periods use all three orderings and the two earlier tariffs plus $(2,7,2,7,7,2,7,2)$ at each position. The [full archive](../artifacts/campaign53/rotations.json) groups them by seam fees, transient vector and tariff changes.

| Budget three | 1 period | 2 | 3 | 4 |
| --- | ---: | ---: | ---: | ---: |
| All 17,496 triples | 7,992 | 7,128 | 1,584 | 792 |
| Both adjacent tariffs change | 3,312 | 2,952 | 1,080 | 432 |
| Three distinct tariffs | 1,512 | 1,296 | 720 | 360 |

There is no monotonicity failure from the first period in these tests. The one-block checks also vary the capacity. Among the 216 cases, adding either the first or the second spare gives identical clean savings, ranging from zero to 18. Even a saving of ten occurs with both $D=11$ and $13$. The number of occupied places alone misses the effect of valid ancestry.

### Fixed order with no uniform bound

Repeat the first block with rent one, $k=6$, first tariff $2+1/n$ and all seven others four. The margin is $1/n$. At budget one, write $x$ for the current premium. Initially $x=11$. Taking $u$ valid spares and leaving the others empty attains the excess bound. Set $y=n(x-11)$. The update is
$$
 y'=\min_{0\le u\le2}\{2-u+\max(y,un)\}.
$$
For integer $y<n$ this adds two. From $n$ on it adds one up to $2n$. Hence the first stable horizon is $1+\lfloor3n/2\rfloor$. The last of twelve exact rational checks reaches 1,537 at $n=1024$. All these examples have the same optional ancestor order. A bound based only on that order needs an extra quantitative hypothesis such as the unit margin above.


## The interval behind the deadline sequence

We can classify **every subset of the 31 payment deadlines** on all three windows. There are $2^{31}$ such subsets before the classification. The result retains tied service order, producer precedence and individual expiry dates. In particular a total count of requested clearances need not decide feasibility.

Number producer positions from zero. The requested output jobs, in order, originally occupy
$$
 (48,49,\quad64,65,66,67,\quad54,55,56,57,\quad68,69,70,71,72,73).
$$
Allow any legal permutation of jobs in a specified window, with displacement at most $r$. Write $P_i$ for the maximum position through output $i$ and use date $P_i+1$. Within equal-date groups freely permute the actual reads. A deadline $(i,j)$ asks that the producer assigned to read $j$ occupy a position at least $P_i-8$. The possible tests have $j=i$ or $j=i-1$. We count $j$ once if **either or both** are requested.

The windows are 43–73, 43–67 and 57–73 inclusive. For $r\le3$ exclude $(2,1)$ first. It fails on its own since $64-r-(49+r)>8$. In the third window the first two outputs are fixed, so the exclusion holds up to $r=6$. Write $Q$ for the set of requested read indices on the remaining tests. A request still including the excluded deadline fails.

### A necessary and sufficient spacing test

For $r\le3$, let $d$ range from 0 to $r$, restricted to zero in the second window. The answer is yes exactly when **some** $d$ gives
$$
 |Q\cap[5-r+d,9+d]|\ \le\ 1+r+\ell_d,\qquad
 \ell_d=\max(0,r-1-d).
$$
Cap $\ell_d$ at one in the third window.

To see necessity, write $P_5=67+d$. This is at least 67. Otherwise job 67 would have to move to an earlier position while some job at most 63 moves to 67 or later, violating displacement. Equivalently, positions up to 66 would have to contain all jobs through 67. The earliest read index attaining $P_5$ is at least $5-r+d$. All four low jobs 54–57 belong to that tie. It ends by read $9+d$ since at most $4+d$ high jobs fit by then, with every earlier job through 63 already placed. At most $\ell_d$ low jobs can reach the threshold $59+d$. At least $4-\ell_d$ of the $5+r$ positions in the stated interval must therefore miss even their own deadline.

For sufficiency move job $67+d-r$ to $67+d$ and cyclically shift the intervening jobs down one. This produces the full indicated tie. Swap the last $r$ low positions with the next $r$ jobs. With only job 57 movable among the lows, exchange it with $57+r$ instead. For each tie, match increasing required lower bounds to increasing available producer positions. These are nested eligible sets, so sorted matching checks every named Hall constraint. In particular the last read in the tie may need the next date too. A high job can serve it. [The program](fiftythree/_expiry.py) checks this construction on the actual signed circuit, with both obligations of every selected read. It recomputes all dependencies, outputs, wires and the nine-step memory trace.

The original window always works from radius four on, as does 43–67. Exchange 49 with 52, 54 with 58, and the block 60–63 with 64–67. The third window at radius four instead has the following alternatives.

| $P_5$ | Interval | At most |
| --- | --- | ---: |
| 63 | 5–9 | 4 |
| 64 through 67 | 2–9 | 6 |
| $67+d$, $1\le d\le4$ | $1+d$ through $9+d$ | $5+[d\le2]$ |

Indeed for $P_5\le67$ all jobs through $P_5-4$ already fit below the cutoff, leaving room for only four high jobs. At 63 the last of the four must be job 67, and job 54 expires. From 64 on at least 54 and 55 expire. For $P_5>67$ the previous count applies with only job 57 eligible among the lows. To attain the first two alternatives use the layouts at 63 and 64 respectively, moving the high suffix to positions four earlier. The [witnesses](../artifacts/campaign53/boxes.json) include the extra shifts of job 57 and the orders for each maximal feasible demand. At radii five through seven bring jobs 64–67 forward by the radius, shifting each crossed job back by four. This clears everything apart from the stated forced exception, which disappears at seven. The same schedule suffices for higher radii.


### What fails together and what another position buys

Each mask gives $3^s$ actual requests where $s$ counts selected slots with two available tests. Each such slot permits either test or both. Slot 15 has one test. Slot 1 has one after the forced removal. We checked all $2^{16}$ masks per case, retained every maximal feasible and minimal impossible mask, and supplied a feasible repair index for **every** deletion from a minimal mask. [Census and prices](fiftythree/boxes.py).

| Window | Smallest joint conflict after removals, radii 0 through 7 | Number of feasible named requests at radius 3 |
| --- | --- | ---: |
| 43–73 | 2, 3, 5, 7, none, none, none, none | 682,391,296 |
| 43–67 | 2, 3, 5, 7, none, none, none, none | 679,591,936 |
| 57–73 | 2, 3, 5, 6, 8, none, none, none | 417,198,592 |

For example, in the first window at radius two choosing slots 5–9 fails every interval. Choosing 0–4 passes. The equal minimum conflict sizes of the first two windows hide a different family of feasible requests.

At capacity $c=2,3$ above the background storage, choosing zero retention makes all read orders legal for scratch. A third position cannot clear an expired deadline. It does reduce the bill. Let $f$ indicate the forced exception and $D$ be the fewest unselected read slots in a feasible mask after the removal. On this panel the minimum reload bill is exactly
$$
 16(2D+f)-(c-1)(2[D>0]+f).
$$
For $D>0$ the interval proof supplies at least $D$ low jobs expired together by $P_5+1$. The last service is later, so each costs two reads. At the first such read all the retained pieces for this group are still present. At least one scratch is needed, leaving at most $c-1$ retained coefficients in total. The forced exception similarly saves at most $c-1$ on one read. These give the lower bound. The witness paths attain it with every individual occupancy and read charge checked.

| Window | Two positions, radii 0 through 7 | Three positions |
| --- | --- | --- |
| 43–73 and 43–67 | 141, 141, 109, 77, 0, 0, 0, 0 | 138, 138, 106, 74, 0, 0, 0, 0 |
| 57–73 | 141, 141, 109, 109, 45, 15, 15, 0 | 138, 138, 106, 106, 42, 14, 14, 0 |

At radius three in the first two windows, using the maximal tie at $P_5=67$ gives the minimum number of expiries but reloads cost 78 or 76. Interchange the placements of jobs 64 and 65. The first large date moves forward and the forced retention can end before a later retention starts. This attains 77 or 74. Like the storage bound for [mixed products](campaign53_proofs.md), the price depends on overlapping lifetimes, even with the same count of charged uses.


## Compiler openings and nested optimum paths

At each cut $i$ an exact set $S_i$ of labels is absent from fast memory. It is chosen from the live labels excluding the next operands. Its load is $n_i=(\lvert V_i\rvert-c)_+$ for capacity $c$. Entering absence costs a positive fixed fee per label. A second schedule for $c+1$ has load $(n_i-1)_+$. Nesting requires its absent set to be contained in the first at every cut. This is a question about optimal storage for an actual operation order. No products or data dependencies can be dropped.

### The smallest possible failure

Two cuts always admit nesting with fixed label prices and arbitrary finite label sets. Split labels into left only, right only and common. Let $u_j,v_j,w_j$ be the sorted prices of those lists, indexing from one. With $k$ distinct common labels in the union, the minimum cost is the sum of the first $k$ common prices plus the first $(n-k)_+$ left and $(m-k)_+$ right prices. It suffices to take $k\le\max(n,m)$. The same cheapest common prefixes serve both sides. Use the largest optimal $k$. The next increment is
$$
 w_{k+1}-u_{n-k}-v_{m-k}
$$
where a nonpositive subscript contributes zero and an unavailable positive subscript gives an infinite marginal saving when that exclusive list is still too short. These increments are nondecreasing. After shrinking both demands the increment at $k$ is bounded below by the old one at $k$ and above by the old one at $k+1$ wherever defined. The feasible endpoints also drop by at most one. Hence the largest minimizing count stays put or drops by one. The prefix solutions nest on all three lists. With just two labels even many cuts are harmless. Whenever the smaller schedule is nonempty, both labels must already be in the larger.

**Three cuts on three labels.** Sort the fees as $a\le b\le c$. Up to reversing time the only failure with positive prices forces label $b$ on the left and $c$ on the right, with all three available in the middle and demands $(1,2,1)$. It fails exactly at $a<b$. The loss is $\min(a,b-a)$. Those two repairs respectively add the cheapest label to the large schedule or change the small choice to the second cheapest.

Here is a finite proof covering the entire fee cone. Zero load separates the problem. For positive loads [enumerate](fiftythree/threecuts.py) the 1,728 availability and demand tables and 27,000 independent schedule pairs. With $h$ denoting total opening counts by label on both schedules, the price coefficients in coordinates $(a,b-a,c-b)$ are
$$
 (h_1+h_2+h_3,h_2+h_3,h_3).
$$
For each of 11,661 distinct table and coefficient combinations look for a nested pair with all three coefficients weakly smaller. [Exactly two](../artifacts/campaign53/threecuts.json) miss, the two orientations above at $(3,2,1)$. The minimal nested competitors have coefficients $(4,2,1)$ and $(3,3,1)$. This proves the claimed loss without discretizing prices.


### An exact calculation on the compiler

Use the four physical orders and 64 positive integer fee vectors from LII, plus the four unit controls. Rebuild the signed program, live sets, allowed spills and next-operands exclusions. [Integer dynamic programming](fiftythree/_cut.py) uses the entire space of legal cuts. If $F(x)$ is the best price through state $x$ and $w$ sums label prices, the forward update for $y$ is
$$
 w(y)+\min_{S\subseteq y}\left(\min_{x\supseteq S}F(x)-w(S)\right).
$$
The saving is attained at $S=x\cap y$. Backtrack every equality from the empty terminal mask to get a layered graph of **all** optimal paths. Edges between optimal vertices matter. A choice of one vertex per layer need not follow these edges.

Program 1874 at capacity 12, draw 8 counting from zero, has 12,150 optimal paths costing 29 and 4,692 in the next capacity costing 21. At two cuts *no pair of states* can nest.

| Cut | Capacity 12 absent | Capacity 13 absent |
| --- | --- | --- |
| 34 | 10, 23, 25, 45, 46 | 14, 23, 25, 46 |
| 35 | 10, 25, 45, 46 | 14, 25, 46 |

Every listed set is forced on its layer. Dropping just these two nesting tests leaves 82,728 pairs. On the [recovered pair](../artifacts/campaign53/compiler.json), substitute 14 for either 10 or 45 in the larger absent set over the two cuts. Either repair costs 51 overall. Changing 14 to 45 in the smaller set also attains 51. Changing 14 to 10 costs 52. This gives another exact proof of the strict optimum. Integrality rules out all bills strictly between 50 and 51.

### What can a sequence of exchanges repair?

One exchange replaces the same selected label by the same absent alternative on a contiguous interval of cuts at one capacity. Both endpoint schedules must be optimal. A step of width $d$ can jointly perform up to $d$ such exchanges on one schedule, with disjoint label supports at each cut. The individual substitutions are all physically legal. Zero excess applies at step boundaries. If the changes are applied separately there can be a temporary cost. The [path ledger](../artifacts/campaign53/compiler.json) charges each intermediate separately in the listed order.

We first retained the independent schedules chosen by the same single-layer solver used in LII and validated their prices by integer equality. [Exact search](fiftythree/compiler.py) gives the smallest possible width, then the fewest steps at this width.

| Weighted starts | Count | Steps to nesting |
| --- | ---: | --- |
| Single exchanges suffice | 47 | 1 through 8 |
| Pairs of changes required | 12 | 2 through 5 |
| Triples required | 4 | 2 or 3 |
| No nested optimum | 1 | Infeasible at any width |

Only four weighted starts need just one exchange. In the 16 simultaneous repairs, executing the displayed substitutions individually raises the maximum temporary excess to one in nine cases, two in five and four in two. These are replayed costs, with no minimization of that temporary excess. The unit controls take 5, 8, 9 and 6 single exchanges. This is compatible with LII's construction of a nested unit optimum from scratch.

[Reachability](fiftythree/_swaps.py) represents the language of paths within a given distance by a layered acyclic graph sharing identical suffixes. One step reads an old mask and emits a new one along optimal edges. For one exchange it can copy, start a fixed substitution, continue it, then only copy. [For a batch](fiftythree/_batch.py), take every matching between removed and added labels at that date and charge just the pairs newly started since the preceding date. This is equivalent to counting intervals. Project out the old masks by taking unions of suffix languages. Every shorter path remains included. Stop at a fixed point or the first joint distance admitting nested outputs. Counts and witnesses use the synchronized product with the containment test at each date. For each delivered repair the code rechecks the operands, cardinalities and prices on the original labels.


### What information determines a connected component?

An interval substitution changes each of its two labels' opening counts by at most one. If the prices differ, a cost-preserving move must keep both counts unchanged. With equal prices one opening may move between labels. This gives conservation of total openings at each price. Refine the count by date using a graph on possible occupied pairs $(i,x)$ in the optimal language for one capacity.

1. Join consecutive occurrences of the same label if an optimal transition retains it.
2. Within a date join equal-price labels when two possible masks differ just by exchanging those labels.

Counting openings per component is again invariant. Along the exchanged interval the deleted label forms a continuous strip on the old path and the inserted one on the new path. An opening that shifts through an endpoint is connected by retention there. A transfer across labels requires equal prices and the permitted exchange of masks. This proves necessity. [The refined count](fiftythree/_strata.py) detects all 16 unreachable starts in the selected sample, including three left unresolved by the price totals. Across **all** starts it overstates repairability by 353,953,728 pairs on four draws.

**A parity test with one conditional reading.** Record one binary coordinate per edge of the optimal schedule graph, including the entrance. Add the edges of a path over the binary field. Take this vector modulo the span of differences from single allowed exchanges. It is constant along any exchange sequence. The span can be computed without enumerating all paths.

[Run two paths together](fiftythree/_circles.py) along their unique interval of disagreement. The first different masks have a common predecessor. At every further difference the same two labels must be exchanged. The last different masks have a common successor. Each step carries the binary sum of the two edges. Collapse all starts and ends to a common base, with charge zero off the interval and its incident edges. Retain states reachable from a start and admitting a finish. Choose a prefix sum $p(u)$ along one path from the base to each state $u$, with $p=0$ at the base. For each arc with charge $w$ take $p(u)+w+p(v)$. These vectors span the desired differences. They telescope on complete paths, and comparing two prefixes with a common finish realizes each such vector in the span. For a terminal arc use a complete path directly.

Across the 128 weighted single-capacity graphs, recording only occupied cells modulo the analogous exchange span gives 377 classes. Recording edges gives 387. Exact saturation from a representative fills each edge class except **one**. At draw 8 of 1874, capacity 12, an edge class of size 216 splits into components of sizes 180 and 36. They are distinguished precisely by whether label 23 is absent from fast memory at date 24. This is a conditional reading. It need only be used in that class. [Closure checks](fiftythree/_classes.py) verify the two disjoint components, their sizes and the extra bit throughout each. Thus the resulting 388 classes give an exact component test on this panel. There is no general sufficiency claim for parity.

### All starts, including those omitted by a tie choice

Form the product of the two classified languages, retaining only nested pairs. Every pair of components intersecting this product admits repair from **all** its starting pairs, since either schedule can move alone. At larger widths merge components using exact batch reachability. [The archive](../artifacts/campaign53/openings.json) records the multiplicities, reachability counts and partitions separately for every weighted draw.

| Maximum changes per step | Starting pairs that can reach a nested optimum |
| ---: | ---: |
| 0 | 125,936,124,884 |
| 1 | 410,165,328,194,544 |
| 2 | 574,021,063,183,440 |
| 3 or 4 | 585,239,422,116,624 |
| 5 | 585,239,433,262,224 |

There are 585,239,490,270,024 pairs over all draws. The remainder at width five is exactly the 57,007,800 pairs on the strict-loss example, given by $12,150\cdot4,692$. Of the 63 draws admitting any nesting, the least width sufficient for **every** start is one on 24, two on 27, three on 11 and five on one. On draw 5 of 1874 at capacities 12 and 13, an entire component of 2,160 schedules on the second side cannot reach another component with fewer than five changes in a step. An independent check matches paths from two distinct single-exchange components directly. At a pair of suffix nodes and previous matching $S$, minimize $|T\setminus S|$ plus the remaining charge over next masks and matchings $T$. Thresholding these exact intercomponent distances and closing transitively gives the same width partitions on the two examples reaching width five for full single-side connectivity and on the split 216 case.

### A shorter live interval need not be a legal simplification

In the compiler a value is live across exactly the cuts after its production through its last read, with inputs initially available and required outputs read at the terminal cut. This is the intersection of the preceding and following incidences used in the mixed-vertex bound. The four physical orders reach 17 live values, with 175, 145, 172 and 138 total units above their respective capacities. [Drop each single read](fiftythree/remove.py) in turn. Of 102 incidences per order, 53, 55, 54 and 52 shorten the charged occupancy. The largest apparent savings are 29, 29, 33 and 28 places summed across cuts. **Every** deletion, implemented as substituting zero at the addressed input port, changes a required coefficient on mask 219. [Signed error counts](../artifacts/campaign53/remove.json). A shorter interval alone cannot justify suppressing that signal. Likewise on the torus removing the contribution at a used output bit of a nonzero product changes that slice by its nonzero outer product. The common support with mask 273 witnesses another use, without making the first contribution disposable. The rotation test differs because expired versions have an explicit rebuild rule with a fee.


## Dispatch has a cube of optima

Keep the historical static transition problem on arms 4, 16 and 64, splitting two doubletons on arm 4 and one on each other arm. A split forms two singleton outputs with the same outgoing assignments. Choose the destination of every incoming letter. Charge states after identifying equal output and identical future behavior. A seal remembers the installed decision at an input address. Changing one such decision costs one edit.

**The complete answer at 1,010 states.** The four splits must be at $(4,243),(4,319),(16,319),(64,245)$. Each has 15 incoming addresses. Exactly ten per split must take the second piece. All 20 remaining decisions are independently free. Hence $2^{20}$ settings attain the optimum. See [the address list](../artifacts/campaign53/dispatch.json) and [the proof checks](fiftythree/dispatch.py).

* For necessity use the [physical solver](fortyfive/dispatch.py) without any installation restrictions. Give a candidate equality between nodes on different arms a Boolean variable if their literal outputs agree. Require active endpoints and equality on all selected successor pairs for all nine letters. Within an arm literal outputs are distinct, since the nonempty initial groups partition the 512 histories. A later node can save one state by matching an earlier one. This count is exact. Certified pairs form a bisimulation, and conversely every true equality can be certified at once. The 1,391 physical nodes have 1,536 candidate equalities in the formulation including split alternatives. The state bound 1,009 fails. At 1,010 block each selected split separately and test each permitted incoming bit with the second piece forbidden. These satisfiability checks force the four splits and forty redirects.
* For sufficiency build the table with the free bits off. There are 791 singleton classes, 57 doubles and 162 triples. Every free input has an unsplit source in a singleton class. Changing its successor preserves this partition for every assignment, because no equality compares that row with another. The lower bound still applies. The all-on table gives the identical partition. For legality, forgetting which split piece was reached projects every transition to its old transition. Thus each history report remains inside the old compatible report. Nonempty intersections remain nonempty on a subset. Both extreme tables also pass explicit history replay.

For any installed split outside this list the target is impossible, even with no seals. Otherwise the optimum edit count on a set of seals is just the count of disagreements with forced decisions there. This includes fixed zero destinations on unsplit nodes. Free bits can always be copied. Thus the late pair $(4,244,1),(4,245,0)$ excludes nine edits jointly, with neither alone enough, exactly when both are mismatches and eight other sealed mismatches are present. On the original installs the ten mismatches all enter split 243. Installing both splits from the later recipe erases this cost completely. Changing arm 64 changes a free input. **The earlier finding about changing arm 16 to split 199 was vacuous.** At the stated state price the empty set of seals already excludes success.


### Three different common decisions

**Preserve costs.** Cross all historical alternatives on each of the menus $(4,64),(4,16),(4,64,16)$. This gives sixteen installations. Ten are viable at 1,010. All ten use one of just two minimum bills, zero and ten. One fixed list of ten addresses, the compulsory incoming redirects at 243, preserves every such bill. Removing even one changes a bill. No seal set can force a positive cost on all viable sources, since some are already complete. The [full case comparison](../artifacts/campaign53/installs.json) includes the six with split 199.

**Detect a missing split when either one might be missing.** Take just one of 243 and 319 as installed on arm 4, with arbitrary legal presets and otherwise compatible splits. A public subset forcing at least $q$ changes whatever the source needs $q$ of the compulsory addresses at each possible missing part, hence $2q$ addresses for $1\le q\le10$. The lower bound takes the other installed compulsory inputs already correct. The first possible exclusive row boundaries for these ten demands are 233, 260, 292, 316 and then 320 for all six remaining cases. In particular with a boundary of 246 only the first demand is possible.

**Return a common optimal-state target.** Allow the source to be disclosed through a bounded public menu, then apply one target setting from that menu. Use the ten viable historical sources. Even on the prefix, one setting for everyone first works at 11 edits in the worst case. Two settings attain the individual worst case ten. To attain every *individual* minimum needs four settings. Measured as worst excess over the individual minimum, the optima with one, two, four settings are respectively 4, 1, 0 on the prefix and 6, 1, 0 globally. The union of positions that may need changing with one common target has minimum size 17 on the prefix and 21 globally. It includes the ten compulsory positions and every varying optional bit. [The menu calculation](fiftythree/dispatch.py) groups bits by their vector of demands across sources, including absent entries. Enumerate each count selected per group and charge Hamming distance on the installed bits. The multiplicities sum to $2^{20}$. Exact cover on the ten sources gives the price and regret thresholds.

### The whole state and edit tradeoff

In the sixteen-source panel, add one to every state limit below when the installed split on 16 is 199. Lower limits in that case are impossible. If arm 4 already has both splits with the later redirects, the bill is zero at the first viable limit. For a single 319 installation on arm 4, use the following table.

| State limit before adjustment | Through row 245 | All rows | Minimal full edit sets | Fewest seal addresses preserving the full price at this adjusted limit |
| ---: | ---: | ---: | ---: | ---: |
| 1,010 | 10 | 10 | 1 | 10 |
| 1,011 | 9 | 9 | 1 | 9 |
| 1,012 | 9 | 9 | 2 | 18 |
| 1,013 | 0 | 9 | 8 | 46 |
| 1,014 | 0 | 8 | 10 | 58 |
| 1,015 | 0 | 8 | 24 | 94 |
| 1,016 | 0 | 7 | 28 | 94 |
| 1,017 | 0 | 5 | 12 | 60 |
| 1,018 | 0 | 0 | 1 | 0 |

All eight applicable installations have exactly the same antichains after the one-state adjustment. This is stronger than price agreement. The [budget search](fiftythree/installs.py) replays each success and checks the lower adjacent edit limit. Independently [enumerate minimal paid sets](fiftythree/editsets.py) by shrinking each successful set under negative assumptions, then excluding every superset and repeating to exhaustion. Monotonicity of the restrictions makes a single shrink pass sufficient. [The certificate archive](../artifacts/campaign53/editsets.json) includes the actual split and redirect witnesses, with zero-price endpoints supplied by the budget search. The minimum over intersections with a subset of seals gives its price, since every attainable set contains a minimal one.

To preserve a price $d$, every minimal edit set must meet the chosen seals in at least $d$ places. For truncated prices take the smaller of $d$ and the truncation level. Each positive constraint involves one destination on arm 4, so these integer covers split into disjoint problems of at most 15 addresses each. [Enumerating them](fiftythree/seals.py) gives the last column. At one **unadjusted** state price across all sixteen sources the minimum full counts at 1,010 through 1,019 are 10, 10, 18, 46, 62, 94, 94, 99, 60 and 0. Across *all* source and budget pairs simultaneously the unique minimum lists contain **19** prefix addresses or **99** full addresses. For full prices truncated at 1 through 7 the minima are 12, 24, 36, 48, 60, 71 and 99. [Exact lists and counts](../artifacts/campaign53/seals.json).

Finally [two additional controls](../artifacts/campaign53/unmarked.json) separate the installed split from its preset decisions. With just the original arm 4 installation the price curves stay as in the table. Install 199 on arm 16 with **no** redirects preset to the second piece. At 1,011 the price becomes 19 on both horizons. Zero first occurs at 1,019 and 1,024 respectively. Thus the one-state translation in the table depends on the historical redirects.
