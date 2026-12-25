# Campaign LIII · Which merge pays for the live output?

[Report](campaign53.md) · [Question](campaign53_plan.md) · [LII definitions and controls](campaign52_proofs.md)

## A compulsory descendant with both operands alive

**Theorem.** Take a finite connected bipartite graph with $m>0$ edges and maximum degree three. Over the binary field there is a presentation of $\langle 8m,3,4\rangle$ with $80m$ products. Delete the last inner and last column coordinate. For both eager orders and deferral the optimum is $57m$. In each exchanged pair independently allow its two block names to be swapped for free. Forbidding cross-label mergers on a set $F$ of edges changes all three minima to $57m+|F|$ after choosing the best names. On every permitted edge every shortest reduction must bring the two labels together. The very product descended from that merger writes to both endpoints. Incident descendants share ten actual output bits at a left vertex and at least one at a right vertex. At a leaf one can take these same ten or one. Dual pairing stays connected through all intermediate states.

Use the LII move of merging terms agreeing on two factors, adding the third and dropping zeros. Products on the same side of one edge inherit the same name. Connections internal to one vertex use just that vertex's name. Labels constrain merges, never change the projection. The statement concerns this reduction system on a given presentation. It makes no claim on unrestricted tensor rank.

### The two-port calculation

Use the [40 products](fiftyone/persistent.py) and the [whole-space basis change](fortynine/shapes.py) in [the checker](fiftythree/lineage.py). Apply the inner and column changes $((2,2),(5,6))$ on the left and $((3,6),(5,3))$ on the right, in that order. Use slots numbered from zero. Exchange left 20 with right 33, and left 19 with right 23. Both exchanges have the form
$$
 (x,y,z),(w,y,v)\mapsto (x,y,z+v),(x+w,y,v).
$$
Keep right 32 as a fifth participant. The [four projection stages and every labelled history](../artifacts/campaign53/lineage.json) check the individual terms. All five originals and all five resulting products are nonzero even after both cuts. In particular survival here means individually nonzero. Right 33 and 32 become equal *after* projection in the original coordinates.

In the final two-port coordinates the five terms have common middle factor 45. Suppress this factor. With $x=16,w=16384,g=4096,z=200451,p=12,v=8388608,u=4194304$ the two outer masks, in order, are

$$
 A=(x,z+v),\quad B=(x+w,v),\quad C=(w,v),\quad
 D=(x,p+u),\quad E=(x+g,u).
$$

No internal merge is available until both cuts. First merge $B,C$ into $(x,v)$ or merge $A,D$. The $B,C$ merge is always required. The three terms with first factor $x$ then coalesce, allowing the earlier $A,D$ merge. This gives exactly seven reachable multisets and four complete histories. In each the terminal terms are
$$
 \underbrace{(x,z+p+u)}_{A,B,C,D},\qquad \underbrace{(x+g,u)}_E .
$$
The first term includes both $A$ and $B$, whose names are complementary under every swap. At the first meeting of two names both input subtrees have single, opposite names. The indicated descendant survives and writes to both blocks. For the two swap flags $00,01,10,11$, separation costs respectively 3, 3, 5, 4 products here, against two unrestricted. Thus exactly one extra suffices with the best names. Eager optimality on the rest cannot change this local obstruction.

### Why use three merges?

Here is a short lower bound for isolated two-block examples. Assume disjoint exchanges of original pairs with equal middle factors and disjoint row supports, all projected originals nonzero, plus arbitrary untouched products. Assume a final reduction all the way to a terminal multiset. If the **entire component** uses at most two binary merges, some free naming avoids a compulsory mixed-output descendant. This counts operations, including cancellations, and allows simultaneous changes on both exposed legs across successive operations. It does not bound the number of unrelated operations in a larger component or the depth of a parallel tree.

For disjoint merges, require equal names at each merger and opposite names at paired slots. The resulting constraints are paths and alternating even cycles. Two untouched products on different sides cannot merge. When opposite ends of one exchanged pair meet two fixed products, the fixed products must be on opposite sides. Indeed the only pure outer leg of $A$ is left and that of $B$ is right. Thus the paths are consistent, as are the cycles with two exchange edges. One cancellation gives no live descendant.

For two successive merges the three leaves can be named alike unless they contain both mates or two opposite fixed names. Mates $A,B$ differ on both outer legs. A third product must first match one outer leg and their middle factor, since a middle-leg merge could never bridge both differences. Inspecting the four choices, a mixed last output is possible only when the third product is $(x+w,z)$ and merges first with $B$ along the output leg. Indeed merging at equal $x$ with $A$ would have to yield output $v$, and changing a first leg at fixed output leads to final output $z$. Now $(x+w,z)$ itself has a mate $(w,z+q)$ for some right $q$. The putative last product $(w,z+v)$ can still merge or cancel with that mate. If instead there are two opposite untouched terms, an $A$-type third term can first meet only the left term, forcing a pure right output to meet the right one. A $B$-type term must meet $(w,v)$ first to leave $(x,v)$, then $(x,z')$ to leave $(x,z'+v)$. Its mate $A$ still merges or cancels. In these arguments exchange orientation may be interchanged along with the two blocks. Terminality rules out both exceptions. The five-slot witness attains three operations, with minimum parallel depth two.

### From ports to arbitrary vertices

Use one 40-product port per incidence. Remove slot 2 from the remaining local products of each port. At each vertex successively exchange this pivot of the first port with that of each other incident port, keeping the first result for the next exchange. All these terms belong to the same vertex. A left remainder takes 28 products, a right remainder 25, in all three policies. There are two pivot products per edge in aggregate, and the five-slot component takes two. This gives $28+25+2+2=57$.

To check independence before the final row shear it suffices to check stars with one, two and three ports on either side. A first unexpected merge must share a port, since both row factors of disjoint problems differ. Each star includes the entire incident five-slot components, the opposite local remainders and the central pivot group. A pivot group at the other end has disjoint ports from the central one. The two orientations cover every needed comparison. At each stage, including both orders of partial reductions before the final cut, take the union of possible individual terms of each problem. Across problems the [258,248 pairs](../artifacts/campaign53/lineage.json) never agree on two factors. Each local remainder and the intersection of its multisets, viewed as common terms, are connected in each of the three pairing graphs. All five-slot histories connect their two common cores. Each pivot group connects the cores at the vertex. These tests hold independently of operations outside the star. Hence the counts, connectivity and separation prices compose.

Finally add the corresponding $Z$ rows of every other port into the first port at each vertex and act by inverse transpose on $X$. This change is internal to the vertex, preserves all pairing tests and equalities, and commutes with the two cuts. The left mask $z+p$ has weight ten, the right mask $u$ weight one. Thus in the first port every incident marked result has all those bits. The checker verifies actual shared coordinates and overlaps with local terms on one edge, a path and $K_{3,3}$, including all tensor entries.

At a cut of any order of the marked products each mixed left vertex costs at least ten live coordinates and each mixed right vertex at least one. On the [explicit eight-cycle replacements](campaign52_proofs.md#explicit-graphs-from-four-shears) this already forces linear storage by LII. On a path process edges in order, issuing every vertex's locals on first encounter. During a step only the two endpoints can have live outputs, at most $2\cdot 24$ coordinates. This compares the same tensor, product count and three policies. The [physical 12-edge comparisons](../artifacts/campaign53/frequencies.json) keep all 684 masks. On the path the partial-sum peak is in $[11,30]$, on the cubic graph in $[14,54]$. These small intervals overlap. For the upper end optimize the edge order with each product issued when all edge blocks in its support have appeared, using the recorded order within a batch. For the lower end minimize over the projected edge order. If $b,a$ are the masks forced by marks on both sides just before and after the current mark $z$, use
$$
 \max\left(|b|,|a|,\left\lceil(|b|+|a|+|z\setminus(a\cup b)|)/2\right\rceil\right).
$$
Every bit of $z$ is physically used by another product, as checked on both instances. Minimizing the running maximum over the last edge of every subset proves the two bounds.

## Exact prices on the earlier explicit graphs

This section uses **LII's separate compulsory and supporting pairs**. Its smaller local masks make it a useful independent test. One unit is one live output coordinate, plus one slot for the next product. Inputs and permanent outputs have their own storage. See the [algorithm](fiftythree/barriers.py), [local tables](fiftythree/_loads.py), [48-edge recursion](fiftythree/barriers.cpp), [permutations](fiftythree/_column_orders.json) and [full schedules](../artifacts/campaign53/barriers.json).

| Side length | Vertices | Edges | Three product counts | Exact mixed-vertex width | Exact peak at issue width one, all policies | Exact peak at issue width two, same policy order |
| ---: | ---: | ---: | --- | ---: | ---: | ---: |
| 1 | 8 | 12 | 232, 224, 220 | 4 | 15 | 16, 15, 15 |
| 2 | 32 | 48 | 928, 896, 880 | 6 | 23 | 24, 23, 23 |

The earlier 32-vertex order used 55 and 56 units. On the equal-count paths LII gives at most seven and eight. Here even the exact mixed-vertex width alone is a poor estimate of storage.

### A lower bound that allows arbitrary interleaving

Pack the three rows of four bits at a vertex consecutively. At each vertex the shared masks in colour order are $768,49,3123$. They all meet 273. Write $I(p)$ for their union over the subset $p$ of completed colours. Let $L$ be the **actual multiset** of local masks. Immediately before a mixed operation let $x$ be all coordinates introduced so far at that vertex. Necessarily $x\supseteq I(p)$. Define
$$
 B(x)=\bigcup_{t\in L,\ t\not\subseteq x}t,\qquad
 b(x,p)=|x\cap(B(x)\cup I(\bar p))|.
$$
Then $b$ lower bounds the current local live count even if some products with support in $x$ have been delayed. At the mixed operation of colour $c$, set $y=x\cup I(\{c\})$, $q=p\cup\{c\}$. A lower bound immediately after is $|y\cap(B(x)\cup I(\bar q))|$. Using $B(x)$ here matters. Newly eligible local products have yet to run.

Enumerate all $2^{12}$ masks. The minimum $b$ in subset order $0,\ldots,7$ is $0,2,3,4,4,3,2,0$ on both sides. Retain the componentwise minimal pairs of before and after counts at each endpoint. Add endpoint pairs, plus minima for every other vertex. Optimize the largest component over successive edge choices by recursion on the processed set. This relaxation allows the minimizing local choices to change independently between edges. It therefore applies even to arbitrary schedules. There is only one possible local mask list per side and policy except for two left cases. In each exception a 3072 can instead be 3140. The latter contains the former. Replacing it by 3072 in any order can only lower live counts. This argument covers all shortest presentations in LII's reduction system.

The 12-edge recursion checks all subsets. On 48 edges reject a step above the tested ceiling, memoize failed prefixes by subset and identify the four translations of the two by two point torus. These commute with the shears modulo two and preserve colours and local tables. At 21 live coordinates the relaxation fails after 174,881 prefix classes for each policy. Thus at least 22 partial sums and a product are needed. Replacing the local costs by one per mixed vertex gives the exact graph width independently.

### Attainment and transfer pricing

For a compatible upper bound pick the largest numerical minimizing mask at each $p$. The eight choices here are $0,768,49,819,3839,4095,4095,4095$. Require all locals supported there to have run. These masks are nested along the subset order. Within a transition add one product and drain all newly contained products. This cannot increase the live set after the introducing step. Minimize the maximum local count on each side of the mixed operation, ordering the two endpoint preparations and cleanups independently. Expand the resulting orders and check the full multiset and the bitwise intersections of every prefix and suffix. With the local accounting described below, this rule reaches both lower bounds for all policies. The two saved column-first permutations give separate checks. They were found by relocating individual products to reduce the sum of squared excesses, with total live count as a secondary score and occasional perturbations.

Here is a second price relevant to execution on separate devices. Charge one off-device transfer per live partial sum exceeding $C$ immediately **on entry and on exit** at every mixed call. Local scratch space between calls is free in this tariff. Both sides of consecutive calls are billed even when they coincide. Replacing the maximum by the sum of positive excesses on both cuts gives a lower bound and a matching compatible schedule in every row. The comparator retains the [original peak-optimal order](fiftythree/_tariff_control.json) from the deferred 220-product case even after changes to local scheduling. The last column changes the model to a hard cap at every product, with free choice of which mixed products to evaluate twice, writing separately on the two sides. Each copy costs one additional product. No other recomputation is permitted.

| $C$ | Fixed order transfers | Minimum transfers | Extra evaluations under hard cap |
| ---: | ---: | ---: | ---: |
| 5 | 109 | 96 | impossible |
| 6 | 88 | 78 | 5 |
| 7 | 67 | 56 | 5 |
| 8 | 46 | 32 | 3 |
| 9 | 29 | 20 | 3 |
| 10 | 18 | 12 | 2 |
| 11 | 12 | 8 | 2 |
| 12 | 7 | 4 | 1 |
| 13 | 2 | 2 | 1 |
| 14 | 0 | 0 | 0 |

For copies the state is a subset of the 24 incidences. Either serve both ends together or serve one, paying on the first independent use. The second use remains obligatory. At a fixed cap and copy allowance, a failed subset rules out any smaller remaining allowance there. Use the same lower and upper local tables with the second endpoint empty for a one-sided call. The [replays](../artifacts/campaign53/barriers.json) replace the mixed output mask by the two disjoint pieces and check the entire resulting multiset.

The one-sided orders in the table are exact on **all three policies**. The transfer columns concern just the deferred presentation. At capacity eight the original independent choice of endpoint minima gives three as a lower bound. In the first constructive calculation an introducing **local** product was left in its own future list. That was a conservative overcharge. Remove one occurrence of that product before counting the bits live immediately afterward. All other newly contained products still have to run. This permits five extra evaluations at six and three at eight. The earlier preliminary prices six and four at these caps were too high. Keeping $B(x)$ intact at a **mixed** call remains necessary because it has consumed no local occurrence.

At cap nine the separate minima still permit two extra products. Here a [continuation test](fiftythree/_incidences.py) rules them out. At each vertex retain a set of possible masks of introduced bits, initially just zero. For each fixed pattern of already issued incidences do the following.

1. Allow arbitrary local moves at each vertex separately. Reserve only the old unconditional minima at the other vertices. Keep the starting masks within that allowance and close under adding local terms introducing a bit. Use the corrected future multiset above at the introducing cut. Local moves adding no bits can be omitted from this relaxation. The resulting set contains the actual masks at every cut up to the next mixed or one-sided call.
2. Take the least $b(x,p)$ on each set. At a candidate call combine every pair of endpoint masks whose before and after counts fit with the other minima, using a dummy endpoint for a one-sided call. Keep each projection of the surviving pairs separately. A mask at an idle vertex must also fit with the least endpoint peak and the other idle minima. Filter by this necessary inequality.
3. Recurse on the new subsets and mask sets. A failed state rules out all smaller remaining budgets. At the end require the full mask in every local closure.

The relaxation drops correlations, hence a failure excludes physical schedules. For two extra products it fails on all three policies after 7,321, 7,083 and 7,209 states. Dropping only the idle-vertex filter also works and raises these counts to 11,565, 11,317 and 11,533. Three extra evaluations suffice by the [full replays](../artifacts/campaign53/barriers.json). A marked request cannot simply be erased. Deleting its nonzero mask changes the tensor. Reissuing the same input forms to the two outputs is legal and explains the additional charge.

### Why the second issued product can be free

Issue products in batches of two, retaining the order inside each batch. With $h_i$ partial sums after $i$ products charge $h_{2i}+2$ before the pair and $h_{2i+1}+1$ between them. The next pair starts on an even cut. All six schedules have even length. Compared with width one the peak can only stay put or rise by one.

**Upper bounds.** The [stored permutations](fiftythree/_batch_orders.json) of the sorted multiset for column-first and deferral have all partial-sum maxima on odd cuts. The counts of such cuts on the two sizes are 2 and 11 for column-first, 3 and 9 for deferral. In each case this gives the width-one optimum again. Inner-first uses its width-one order and pays the extra slot. One way to find the permutations is to optimize the sum of squared excesses with separate odd and even thresholds.

On the 896-product case simple relocation left a gap. The following structure helped. Separate the six bits of mask 3276. Every local product of the column-first solution lives on these six bits or the complementary six except for one copy of 3123 on the right. Schedule that copy in the same interval as the mixed 3123. Of the three mixed colours only 3123 touches the separated bits, on submask 3072. Thus the group of 13 left or 12 right purely local products can prepare the two coordinates before that interval or finish them afterward. A prepared pair occupies two places until use. A pair still awaiting completion pays the same on the other side. While placing a group, optimize over its subsets with the current cut parity. While placing a mixed interval, retain which endpoints have prepared or unfinished pairs, together with the parity. This permits preparation well before an expensive call. The archived [full schedule](../artifacts/campaign53/barriers.json) verifies the answer without relying on completeness of the construction search.

**Lower bound for inner-first.** Subtract one common product slot. Each batch now tests the three partial-sum counts with additions $(1,0,1)$, including its exit. The last exit is empty. Track the subset of mixed calls issued at batch boundaries. The [local computation](fiftythree/_batches.py) begins with any mask $x$ obtainable as $I(p)$ union a subset of the local masks. Every member of the local multiset not contained in $x$ is certainly still pending. Follow both operations, accumulating introduced bits, removing each actual call from the pending list and retaining the remaining mixed incidences. At each cut, intersection with those mandatory future bits gives a lower bound. Keep componentwise minimal triples.

* A batch with one mixed call of colour $c$ can have a local call first or second on either endpoint. A local call elsewhere leaves the two endpoints unchanged on that step. This idle possibility is included. Minimize the maximum of the summed triples with the three additions. This gives 48 scores $J(p,q,c)$ for the two endpoint states. Every other vertex contributes at least its minimum for the unchanged subset.
* If two mixed calls have a common endpoint, use the same test on the three vertices. In all **384** ordered cases the smaller peak of the two serial orders using $J$ is at most this lower bound, adding the minimum for the third vertex at each step. This is a numerical inequality on the tables. Serializing here is solely for the bound.
* If two mixed calls are disjoint, use their actual changes in live counts and take the smaller change first. The intervening count is no larger than the larger exterior count. For either edge the idle option in $J$ charges at most the larger of its two endpoint totals plus one. The relaxed serial order therefore costs at most the two exterior bounds from the physical batch, also when the physical order was the other one.
* A batch with no mixed call can be dropped from this lower-bound path.

Consequently any width-two schedule would produce a path through single mixed edges with these relaxed costs. The 12-edge recurrence needs 15 after subtracting the common slot. The 48-edge recurrence rejects 22 after 175,201 translation classes, then reaches 23. Restoring the slot proves the stated 16 and 24. Replacing a support by its subset still only helps on each individual cut. This preserves the argument across the alternative shortest local presentations.

### What the four shears predict

On a point $(x,y)$ take cyclic phase $ax+by\bmod n$ with $\gcd(a,b,n)=1$. Its four increments under LII's permutations are $2ay,2ay+a,2bx,2bx+b$. Sweep by phase and break ties in coordinate order. The squared differences of each phase-prefix indicator count crossing arcs of the corresponding shear. Within a tied phase use the point order directly. If all twelve edges of a point are issued together in left-port order, then at a completed point the mixed vertices are precisely the right ports whose external edge has the opposite status from their cycle. Thus the four energies predict that entire subsequence **exactly**.

[Predictions and actual curves](fiftythree/frequencies.py) minimize peak and then total boundary over primitive phases. At $n=2$ the boundary prediction is four, the physical sweep reaches eight and unrestricted graph width is six. At $n=5$, $y$ and $x$ sweeps tie on both scores (28 peak, 480 total), but their intermediate widths are 33 and 31. At $n=6$ the tie breaks the other way, 43 and 45. A within-point order or an equivalent state describing open incidences is necessary. The [ten sizes](../artifacts/campaign53/frequencies.json) include $n=1$, where every point energy vanishes despite graph width four.

## The complete three-product lift on the retained slots

For the [19,0 problem](campaign52_proofs.md#a-single-short-obstruction-across-seven-residual-spaces) keep all thirteen ordered pairs $(y_i,z_i)$ of any retained list. Allow arbitrary changes in their first factors and add three arbitrary products. Write $v=16$ for the deleted coordinate. The LII quotient kills every old column $y_i z_i^t$ and leaves rank three in the $v$ slice. Hence all three new columns must project to nonzero rank-one matrices with independent left factors and independent right factors. They are linearly independent. On every other slice their coefficients must vanish, and all are required on the missing slice. Thus their first factors are **forced** to equal $v$. The thirteen old columns are independent as their subset sums have size 8,192. This forces the old first factors outside $v$ as well.

For each choice of the thirteen remaining bits, the residual has rank at least three. A rank-three residual has exactly 28 unordered minimal decompositions. Choose a basis of its three-dimensional column space. The coefficients on the other side are then unique. There are $7\cdot6\cdot4$ ordered bases and six permutations. Conversely each such basis supplies a lift. The [checker](fiftythree/lift.py) expands all candidates and checks every slice of the original tensor, distinctness after forgetting term order and independence in the quotient. The proof does not assume the three added first factors in advance.

| Affine space, LII order | Minimizing residuals | Least sum of termwise support excesses over its lists |
| ---: | ---: | ---: |
| 0 | 50 | 41 |
| 1 | 62 | 34 |
| 2 | 63 | 36 |
| 3 | 63 | 39 |
| 4 | 73 | 36 |
| 5 | 42 | 45 |
| 6 | 43 | 47 |

The [seven certificates and full cost histogram](../artifacts/campaign53/lift.json) give **242,172 distinct lifts** over the 132 lists. Each of the 28 unordered decompositions downstairs occurs 8,649 times. Counting support size minus one in each factor separately, without sharing, the unique minimum has component prices $(14,12,8)$ against $(24,21,11)$ for the original 15-product list. All seven displayed minima change zero retained bits on the missing slice. They spend 16 products, so they do not improve the product count. The classification depends on keeping the old column pairs.
