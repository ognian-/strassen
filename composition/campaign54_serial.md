# Campaign LIV · A delayed write, a second evaluation and a change of order

[Vertex tables and cubic family](campaign54_ports.md) · [Signed transfer](campaign54_signedorder.md) · [Compiler comparison](campaign54_compiler.md) · [Physical checker](fiftyfour/_serialports.py)

On the $57m$ cubic family, splitting the two endpoint **writes** changes the exact scheduling problem. If the second use needs the same value it costs one live register throughout the intervening cuts. A purchased second evaluation removes that charge. Both writes use the original input forms and partition the required output mask. Dropping either nonzero part would change the tensor. We allow either endpoint to go first. As in the previous partial-sum result there is no separate charge for the instant of arithmetic. The [smaller LII graph](campaign53_proofs.md#exact-prices-on-the-earlier-explicit-graphs) has its own product-slot convention.

| Instance | All writes simultaneous by edge | One edge may wait | One edge may reevaluate | Any number may wait, no reevaluations |
|---|---:|---:|---:|---:|
| Original 12-edge cube | 22 | 21 | 20 | 21 |
| 12-edge gap example | 22 | 21 | 20 | 21 |
| Original 48-edge torus | 25 | — | — | 23 |

Dashes indicate prices outside the individual-edge census. The unrestricted columns retain all 684 or 2,736 evaluations.

## A theorem for arbitrary purchases

On a simple cubic bipartite graph let $P$ be any set of edges purchased for reevaluation. All others may use a register. At each left vertex choose which private edge comes first, and assign the singleton to either side of the cut between the two private calls. Order the left vertices. This gives a word of $n$ cuts and $n+1$ gaps, where $n=m/3$. An edge assigned early occurs in the gap before its vertex cut and one assigned late in the gap after. For a right vertex keep only the occurrences of its **unpaid** edges. Its interval covers the cuts separating its first and last such occurrences, with zero length if they lie in one gap or fewer than two remain.

**Theorem.** For any $P$, the exact minimum peak is 18 plus the minimum possible maximum number of these intervals covering a cut. The lower bound allows joint writes, arbitrary local interleaving and arbitrary directions of delay. The construction uses only separate writes.

### Lower bound

Freeze the subset $p$ of left endpoints already served at one right vertex. Write $q$ for the right endpoints served there. A cut must pay
$$
 f_R(q)+|(p\mathbin{\triangle}q)\setminus P|
$$
where $P$ denotes the local purchased incidences. Minimize over $q$. The answer is zero when all unpaid endpoints are on the same side and one when they are mixed. Indeed choose all three right marks together on the majority side, and use that any nonempty proper $q$ already costs one or more. This is a lower bound even for a simultaneous write consuming no register.

Use the left first-private order of any actual schedule. At each such event charge 18 plus the sum of the above minima just after that private call. This is valid by the [two-cut inequality](campaign54_ports.md#two-local-bounds), since the minimum changes by at most one. Replacing other partially marked left vertices by completed or fresh stars as appropriate costs at most two per star in the right sum and frees at least ten. The resulting right sum is exactly the number of intervals crossing that left cut. This proves necessity.

### Construction with physical registers

Fix any oriented word. Use the four full left scripts with segment peaks $(10,18,16,0)$ or $(0,16,18,10)$, according as the singleton is late or early. Perform every right vertex as a separate block. If $d$ incidences there are unpaid, place the block as follows.

* With $d=0$ use the beginning. With $d=2$ choose the boundary immediately after the earlier of the two left stars.
* With $d=1$ or 3 take the median unpaid incidence in left order. Place the right block immediately **before** its star for an early median, immediately **after** for a late median.

Before the right block the register bill is the number of earlier unpaid endpoints. Afterwards it is the number still to come. At each left central cut this equals exactly the mixed fee. At the two neighboring segments the fee for actual registers changes by at most one per intervening mark. Therefore adding the left peaks 16, 10 or zero there stays within the bill at the central cut. This also covers a singleton put on either side deliberately.

At a boundary between stars let $R$ be the sum of mixed fees, and let the word height be $H$ including 18. We have $R\le H-16$ since a central cut is at most two marks away. During a right preparation with $k$ earlier unpaid endpoints use the 81 local products of [mask 0](../artifacts/campaign54/rightgaps.json) first, then all three endpoint writes, or the reverse schedule when $d-k<k$. The peak at this vertex including registers is at most $16+\min(k,d-k)$, the latter minimum being its mixed fee. The three writes at the end cost at most six including registers.

The remaining detail is the other waiting registers at a preparation. First finish blocks for late medians of the preceding star, then ordinary preparations, then blocks for early medians of the next. A median changes its mixed fee by zero. Before finishing a late block or after an early preparation there is a surcharge of one at that vertex. There are at most two such blocks on either side. If there are two, both intervening marks are medians, so $R\le H-18$. Otherwise no other surcharge is present during the preparation that incurs one. Thus every intermediate cut fits. The [checker](fiftyfour/_serialports.py) assigns each occurrence to the actual product, counts distinct evaluations and endpoint writes, reconstructs the live registers and checks the resulting tensor including zeros.

### A single movable edge

When only selected edges may split, constrain $q=p$ on the other incidences before taking the minimum. The resulting table has entries between zero and two. Apply the first charge of the [cubic theorem](campaign54_ports.md#exact-formula-on-every-simple-cubic-bipartite-graph) with this new table. Keep its extra interval charge whenever both private calls at the qualifying right vertex are still simultaneous. The earlier high-interval proof continues to apply. Even if the singleton alone may move, both private marks force all three future bits at the first cut and all three past bits at the last. Their middle minimum is still two. When holding the status fixed in the interval the common bit has writers on both sides regardless of the singleton's actual position. The other vertices' contributions include their register bills.

We use this as a **lower bound**. Independently search for schedules with a whole block of locals per right vertex and one freely placed right call. Test both private orders on the left. If a legal sequence hits the bound it certifies optimality among *all* interleavings. [All 180 choices](../artifacts/campaign54/oneport.json) hit their respective bounds, including the two original examples above and representatives of every realizable price pair in the $K_{3,3}$ and cube census. For the original cube only edge 10, $(3,1)$, can save even one by retention alone. It saves two by reevaluation. Edges 3, 5, 7, 8, 9 and 11 save one by reevaluation. Edges 3 and 5 would appear to save two if the interval charge were omitted. Indices start at zero.

## Minimum evaluation prices over all orders

| Allowed peak | 18 | 19 | 20 | 21 | 22 | 23 |
|---|---:|---:|---:|---:|---:|---:|
| Extra evaluations, cube | 4 | 2 | 1 | 0 | 0 | 0 |
| Extra evaluations, torus | 16 | 5 | 3 | 2 | 1 | 0 |

For a fixed word, successive occurrences of a right vertex can be joined by keeping its name across every intervening central cut. Every break costs one. Indeed with three occurrences and two joins no purchase is needed. With one join buy the isolated occurrence. With no join buy two. Conversely the interval of the unpaid occurrences realizes at least the required number of joins, since an intervening paid occurrence may also be counted. This uses degree three. With four occurrences two disjoint pairs could both earn credit without one continuous interval.

Here is the [finite recurrence](fiftyfour/gapprices.cpp) at height $18+K$. Store remaining left vertices and the set of available names with future occurrences. A name is available if its last occurrence has not been separated by a break. A new occurrence makes it available again. Choose the next vertex with early and late sets $E,L$, and let $F$ be the set of right names incident to later vertices. At the central cut the candidates are
$$V=(\mathrm{available}\cup E)\cap(F\cup L).$$
Keep $\min(K,|V|)$ names and pay for the rest. The new available set is the union of those kept and $L$, intersected with $F$. Prioritize names in $V\cap L$. They earn their join immediately and become available again regardless. Displacing a different name loses at most one future join, since at its next occurrence it too becomes available. The [expanded solutions](../artifacts/campaign54/gapprices.json) recover the connected occurrence groups, the paid edges, and check each disclosed price again by a different subset recursion. On the cube an independent search over purchase sets gives 26, 12, 12 and one minimizing sets at the first four heights.

At peak 18, at least one incident edge per right vertex must be bought. Three distinct left vertices cannot all use a single gap. Equality has a direct test. Join the two unpaid neighbors of each right vertex by an edge. On the left this must give paths after parallel edges are collapsed. At most two edges may be parallel, and if two then each endpoint needs its singleton among them. This is sufficient. Orient each path and assign the incidence toward the predecessor early and the one toward the successor late. At most one private goes each way. Fill unused choices arbitrarily. The [construction](fiftyfour/portmoves.py) checks this criterion directly.

**The purchases can be nested on both graphs.** For the cube, sets at peaks 20, 19, 18 are $\{4\},\{4,10\},\{4,8,9,10\}$. Every minimizing pair at 19 has an extension to 18, with one, five or six options. For the torus the consecutive nonempty sets starting at peak 22 are

$$
 \{17\}\subset\{17,41\}\subset\{5,17,41\}\subset
 \{5,11,17,41,47\}\subset
 \{1,5,9,11,13,17,21,23,25,29,33,37,41,42,45,47\}.
$$

### Reconfiguring the purchased set

Allow the physical schedule to be reoptimized freely after each edit. At peak 19 the twelve optimal cube pairs split into three four-cycles under a single substitution. In fact they are the complete bipartite pairs on the following three disjoint parts of the index set.

| First choice | Second choice |
|---|---|
| 0 or 6 | 3 or 9 |
| 1 or 11 | 5 or 7 |
| 2 or 4 | 8 or 10 |

This follows by decoding [the twelve masks](../artifacts/campaign54/gapprices.json). Under individual additions and removals, allowing three purchased edges gives 168 feasible sets across sizes two and three and still three groups of optima. Four suffice, with 647 feasible sets through size four. The [enumeration](../artifacts/campaign54/portmoves.json) includes also the larger sets containing no optimal pair. The one-element and four-element families of minimizers at 20 and 18 are each connected under substitution. Thus nested static optima do not ensure reachability from a given optimum by single edits, as in the [compiler](campaign54_compiler.md).

## When one physical instruction may move

Keep the separate endpoint instructions and the local products. Permit one relocation within the list or a change between reevaluating and retaining one product with the order fixed. Require every intermediate schedule to meet the cap. Here the number of temporary reevaluations is unrestricted. In particular any cap obstruction survives even after making all of them free. This model tests changes of a physical schedule, whereas the previous subsection allowed a fresh order after every purchase edit.

### A general serial obstruction

Take two disjoint sets of instructions with nonnegative submodular cut costs $f,g$, both zero at the empty and complete sets. Suppose every global cut costs at least their sum on the two restrictions. Let $\alpha,\beta>0$ be the individual minimum peaks over permutations. Changing a schedule with all of the first set before all of the second into the opposite order by single relocations needs peak at least $\alpha+\beta$. When the two lists are individually optimal and these are the only charges, the bound is sharp by successive adjacent swaps.

Here are two details needed for the proof.

1. For a submodular cost, an undirected path from empty to full by toggling one instruction, with every cost below $\alpha$, would give an increasing path with that property. Maintain at the current set $P$ a superset $Q$ reachable increasingly with $f(Q)\le f(P)$. On adding $x$ add it to $Q$ as well if absent. Submodularity gives $f(Q+x)-f(Q)\le f(P+x)-f(P)$. If $x$ is already present or the step deletes a letter, take a minimizer $Z$ between the new set and the old $Q$. Intersect the whole increasing path to $Q$ with $Z$. At each old prefix $U$, $f(U\cap Z)\le f(U)$ because $U\cup Z$ lies in the minimization interval. Remove repeated sets. This proves the claim inductively. Thus among sets of load below $\alpha$ the components of empty and full are different.
2. On each family label a set by 0 if in the low component of empty, by 2 if low elsewhere, and by 1 if its cost is at least the individual optimum. A one-letter change between low sets preserves the label. For the two labels $x,y$ along a global permutation compute $\sum y\,\Delta x$. They begin at $(0,0)$ and end at $(2,2)$. The two block orders give zero and four. An adjacent swap within one family cannot change the sum. A swap across families traces opposite sides of a square. If both labels change, each has an endpoint of label 1. One of the four corners then incurs at least $\alpha+\beta$. So below that price the sum is invariant. For a longer relocation, the adjacent swaps moving the same letter across the interval use only prefix sets from the two endpoint schedules. The projected sum bound still holds at each of these sets. An edit of the retention flag alone changes neither restricted order.

Every live bit is exactly a cut hyperedge, hence submodular. The left family of 90 local and endpoint writes has individual optimum 18 by its private-mark test and script. The right family of 84 has optimum 16. Here it matters that the three right writes can move **anywhere** among the 81 local products. The [full variant](fiftyfour/rightgaps.cpp) includes them in the introducing and draining search. At 15 it rejects after 2,996,461 states. A 16-order is also stored.

### Exact criterion for the displayed block schedules

For any cap at least 28 covering both endpoints, take two of the schedules of the construction above, each with a separate right or left block per vertex. **They connect if and only if every pair of blocks whose order reverses meets its threshold.**

| Reversed blocks | Threshold | Adjacent swaps in a direct crossing |
|---|---:|---:|
| Right, right | 32 | 7,056 |
| Left, right | 34 | 7,560 |
| Left, left | 36 | 8,100 |

Necessity follows even if intermediary schedules have no block structure. For sufficiency first remove every register obligation one at a time by paying its reevaluation. At a block boundary no partial sum is live. Internally turn each block into the desired script by moving the next required occurrence to the front of the unsorted suffix. Across all script pairs the peaks are at most 24 on the left and 28 on the right, with repeated occurrences distinguished by order. Then exchange inverted neighboring blocks until the target order is reached. A direct crossing visits all pairs of local cuts, and the [physical replays](../artifacts/campaign54/portmoves.json) attain the sums. Finally remove the temporary purchases one at a time. Every cut stays at or below its final charge.

This characterizes the block endpoints at the stated caps. Below 28 a changed block order remains impossible, while the internal script bounds alone do not classify all same-order cases. For the [signed transfers](campaign54_signedorder.md) the capacity obstruction disappears on the 21 nominal returns. Compulsory reads still prevent certain interchanges even at unrestricted capacity.
