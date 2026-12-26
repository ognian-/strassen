# Campaign LIV · When a shared output forces a second cut

[Scope](campaign54_plan.md) · [LIII construction and legal moves](campaign53_proofs.md) · [Third projection](fiftyfour/thirdport.py) · [Exact cubic schedules](fiftyfour/cubics.py)

There are two different costs in this construction. An eager merge can waste one product per edge. Even when all the products are fixed, a single output can force one more live partial sum than is visible from every individual marked operation. The second difference is at most one **on the entire graph** for the cubic family below. Both differences occur.

## One more projection

Take the binary presentation of $\langle 8m,3,4\rangle$ from [LIII](campaign53_proofs.md#the-two-port-calculation), with $m$ edges on a connected bipartite graph of maximum degree three. Retain its exchanges, five individual slots per edge, vertex pivots, final invertible row shear, free choice of the names within each exchanged pair and the rule that merges require two equal factors. We count products under these rules. No absolute tensor rank assertion is involved.

Write $I$ for the last inner deletion, $C$ for the last column deletion in the current chart, and $D$ for the column restriction with dual kernels $3,6$ in [binary mask coordinates](fortynine/shapes.py). Its two surviving row lists on the low three coordinates are $(3,4)$ and $(1,7)$. In dimension four just append the fourth unit to each. In particular $C,D$ commute, and $I$ acts independently. We chose $D$ after [screening](../artifacts/campaign54/thirdport.json) the six inner and 28 column keys available after $IC$. Twenty-one pass the individual survival and two-product marked-output test. We establish the global result for this $D$.

**Theorem.** Partition the three cuts into ordered nonempty groups. Take the cuts of each group together, then minimize the remaining product count, retaining all minimizing ties. The result on $\langle 8m,2,2\rangle$ costs $42m$ if the last group is $D$ alone and $41m$ otherwise. This accounts for three and ten policies, respectively, including all six eager orders and complete deferral. In either case forbidding cross-name merges on $F$ edges costs exactly $|F|$ extra with optimal naming. On every unrestricted edge the two names must meet, and the product descended from this meeting writes to both endpoints. The three pairing graphs stay connected throughout unrestricted reduction.

### Proof and finite checks

In the two-port example take the five products after the exchanges in the LIII order $A,B,C',D',E$. A prime here distinguishes a slot from a projection. At every one of the eight subsets of cuts, each of the five originals and each of the five exchanged terms is nonzero individually. Equality of some originals after projection is allowed. Until both $I,C$ are present these five exchanged terms have no move. With $I,C$ there are seven labelled multisets and four complete histories, whether $D$ is present or absent. At the final cut the middle mask is 5, and the outer pairs are

$$
 (16,33548),\ (16400,32768),\ (16384,32768),\
 (16,16396),\ (4112,16384).
$$

Merge $B,C'$ and combine the three terms with first mask 16, possibly starting with $A,D'$. The two terminal terms have outer pairs $(16,17152)$ and $(4112,16384)$. The first contains $A,B,C',D'$, hence both names, and $17152=768+16384$ writes two bits on the left and one on the right. Incident products share those bits on the first port under the row shear. Independent separation of the two names for the four swap choices gives costs $3,3,5,4$ in place of two for every policy. The [ledger](../artifacts/campaign54/thirdport.json) records the allowed partners at each multiset, the merge trees and the original terms.

To cover arbitrary interleavings within a reduction, project a prior merge through any later cuts. If a common factor dies both inputs vanish. If a differing factor dies, the other input survives unchanged or both vanish. Otherwise linearity gives an allowed merge, including cancellation. Consequently each intermediate state lies in the full orbit of the raw projection at its current subset. The exhaustive test uses these larger orbits, including 576 states of the final left remainder. On stars of degrees one to three in both orientations it compares the possible terms in different groups, including the opposite remainders. None of the 466,948 comparisons allows a merge. Disjoint port sets already differ on both outer legs. As in LIII this covers every possible first interaction. At each subset the common terms of each local remainder form a connected core, each state is connected, every five-slot state connects its two cores and the pivot group connects the cores at the vertex. All assertions hold in each pairing graph. The row shear preserves the tests. This proves independence and connectivity.

There are two pivot products per edge in aggregate, two edge products and 19 right remainder products. The left remainder takes 18 or 19. Here is the full source of the difference. Just after $IC$ on the left, its 30 products have two independent merges, slots $11,18$ and $32,33$. The [four possible states](fiftyfour/thirdport.py) give

| Already merged | Size before $D$ | Raw size after $D$ | Minimum |
|---|---:|---:|---:|
| neither | 30 | 27 | 18 |
| $11,18$ | 29 | 26 | 19 |
| $32,33$ | 29 | 26 | 18 |
| both | 28 | 25 | 19 |

Keeping **one extra term at the correct address** suffices. After $D$, slots $6,11$ become $(5,4,256),(5,4,514)$, whose sum at the third factor now matches slot 7, $(5,7,770)$, on the outside. Slot 18 is $(12,4,514)$. Prematurely combining $11,18$ loses that option. The other group orders all attain 18 by the exhaustive minima with ties. Thus for $IC$ followed by $D$ a shared intermediate allowance of $q$ above the $IC$ minimum buys exactly $\min(q,m)$ savings, as long as the allowance is measured at that common cut. No saving is possible on another group beyond its projected floor. The [69 tensor replays](fiftyfour/_portchain.py) include a single edge, a three-edge path and $K_{3,3}$ for every policy and each uniform left choice. They check all entries, terminality, actual shared bits and overlap with local products.

## Scheduling the $57m$ products after $I,C$

From here on omit $D$. Keep the products and masks fixed, allow arbitrary permutations, and count live **partial sums** after each issue, including both ends. An output bit costs one exactly when its support meets both past and future. This part does not charge a register for the product itself. All calculations include the terminal $E$ and every repeated support. The LIII eager orders and deferral give identical products in the replays.

At each vertex list incident edges in port order starting at zero. The only two-vertex products are the marked descendants, one per edge. At either endpoint port zero writes a common set, and port $j>0$ writes the common set and its copy in port $j$. Call these the singleton and private marks, respectively. Their common mask within a 12-bit port is 1023 on the left, 1024 on the right. All other products are local, 29 per left incidence and 27 per right incidence, including pivots. A private mark still writes to both endpoints.

### Two local bounds

Fix the subset $p$ of already issued marks at a vertex. Write $f(p)$ for its minimum possible live load, varying the set of already issued local products freely. A bit is a unit cut hyperedge on the products writing it. Split it into two nodes with an arc of capacity one, attach products to the first and the second to products by arcs of capacity 100, pin past and future marks to opposite terminals. A minimum cut therefore computes $f$ since at most 36 bits are present. At a cubic vertex the table in mask order $0,\ldots,7$ is

| Side | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Left | 0 | 10 | 16 | 16 | 16 | 16 | 10 | 0 |
| Right | 0 | 1 | 2 | 2 | 2 | 2 | 1 | 0 |

Immediately before and after a mark, **the set of issued local products is the same**. Keep the nondominated pairs of live loads with this constraint. If identical local supports are split, moving all copies to the past at this boundary can only reduce both loads. For each distinct local support use one Boolean. For each bit take the conjunction of a past writer and a future writer existing, on each side of the mark. The [finite check](fiftyfour/vertexwidth.py) enumerates ceilings before, minimizes the after count by successively excluding rectangles, and checks every positive witness by direct union. The [archive](../artifacts/campaign54/vertexwidth.json) has all 34 one-vertex and 289 joint cases. In particular the left first private pairs, with singleton still to come or already issued, are respectively

$$
 (0,20),(10,18),(22,16)\qquad
 (10,20),(16,18),(22,16).
$$

With left counts $l_-,l_+$ we get $\max(l_--2,l_+)\ge18$. At the last private use the reverse inequality $\max(l_-,l_+-2)\ge18$.

For any fixed mark order, bound each event by adding the idle $f$'s to the least maximum of the two endpoint sums before and after, then maximize over events. This gives a lower bound for arbitrary orders of all the other products. It is **within 16** for any degree at most three. Indeed use maximal source-side minimizing cuts, nested for increasing $p$ as verified on every local table. For each event, [explicit local lists](fiftyfour/_vertex.py) take each endpoint from its old cut to its new one, with a single common mark. Choose the less expensive of the two orders for the preparations and independently for the drains. The largest excess over the two-endpoint bound among the 289 cases is 16. The lists restore multiplicities and check actual loads. Only positive lists are used from the bounded heuristic search here. Concatenation leaves every other vertex at its minimum.

For the path $e_i=(\lfloor i/2\rfloor,\lfloor(i+1)/2\rfloor)$, $0\le i<2r$, the optimum is **14** for every $r\ge1$. The degree-two left private mark forces at least 14 by the two-cut table. Process the initial right leaf, then alternate entire left and right vertices. A left script places its two marks in port order with segment peaks $12,14,12$. The previous right contributes at most two before the first and zero thereafter. The next contributes zero until the second, then one. Interior right preparations between marks go from one to two at peak 14. Leaves cost at most six. The [scripts](fiftyfour/blockorder.py) and [full replays](../artifacts/campaign54/blockorder.json) include $r=1,2,3,6,24$ and the original 12-edge cube.

## Exact formula on every simple cubic bipartite graph

Let $S$ be a set of left vertices. Pretend that exactly their stars have issued their marks. Write $p_r(S)$ for the resulting mask on right vertex $r$ and

$$R(S)=\sum_r f_R(p_r(S)).$$

Order the left vertices. At $u$ let $S$ be the earlier set and choose $a_u\in\{1,2\}$ as its first private port. Put $b_u=3-a_u$. Let $\Delta_i$ be the change in $f_R$ at the right neighbor of port $i$ upon marking that edge starting from $S$. The three changes are independent by simplicity and $|\Delta_i|\le2$.

* Charge each $u$ the height $h_u=18+R(S)+\min(0,\Delta_0)+\Delta_{a_u}$.
* Between consecutive $u,v$ charge $16+R(S\cup\{u\})$ if a right vertex has private neighbors $u,v$, and its edge at $u$ is **not** $a_u$ and its edge at $v$ is **not** $b_v$. A single qualifying right vertex suffices.

**Theorem.** Minimize the maximum of these charges over the left order and first private choices. The result is the exact minimum partial-sum peak for unrestricted permutations of all $57m$ products. Omitting the second charge decreases the answer by at most one.

### Why the first charge is necessary

Take an arbitrary schedule of peak $H$. Order the left vertices by the issue of their first private marks and read off $a_u$. At that event the right minimum changes by at most two. Hence the left two-cut inequality forces $H$ to cover 18 plus the right minimum immediately **after** the event. In comparing with $S$ leave the singleton of $u$ in its observed position relative to this mark. Any other partially marked left star has at most two marks missing from its ideal completed set, or at most one issued instead of none. It changes the right sum by at most four but costs at least ten in both cuts. Thus

$$ H\ge h_u+6\,(\text{number of other partially marked left stars}). $$

This argument also gives 18 plus the actual right minimum **before** a last private event, by reversal. It needs no assumption on when local products run.

Call a boundary high if $R=R(S\cup\{u\})>H-16$. Since
$$
 h_u=18+R-\max(0,\Delta_0)-\Delta_{b_u},
 \qquad h_v=18+R+\min(0,\Delta'_0)+\Delta'_{a_v},
$$
where primes denote changes at $v$, the singleton at $u$ has positive change and that at $v$ has negative change. Each neighboring boundary has right minimum at most $H-16$, by applying $|\Delta|\le2$ to the respective first and last private term. High boundaries are isolated.

### The local obstruction in a high interval

Suppose a high boundary qualifies for the second charge via $r$. We derive a contradiction even for schedules interleaving arbitrary local work.

At $v$'s first private event, the right minimum after replacing the other left stars by their ideal statuses is at least $R-4$. There is at most one unit of slack above $18+R-4$. So no other left star is partial and $v$'s singleton has already issued, since otherwise the right minimum is at least $R-2$. In particular $u$ has finished. At $u$'s last private event no later left vertex has issued a private mark yet. The same comparison backwards forces every other left star to be complete or untouched and $u$'s singleton still to come.

Take the interval **from immediately before** that last private at $u$ **through immediately after** the first private at $v$. At its first cut the actual contribution of $u$ is at least 18. Otherwise the reverse pair table forces at least 22 just afterwards, when the right minimum is at least $R-2$. Likewise the last cut costs at least 18 on $v$. At the first cut neither private mark at $r$ has issued, and at the last both have, by the two exclusions in the charge. The right singleton at $r$ belongs to a third neighbor and stays fixed. At each end its own minimum is at most one, and with the slack of at most one its actual load is at most two.

Now keep only the local products of $r$ in this interval and **hold its marks at their middle status** throughout, with just the private neighbor $u$ issued and the singleton as observed. The resulting local height is at most $H-(R-2)\le17$. Indeed when all left stars have complete or empty mark sets we are at the middle status and the other right vertices cost at least $R-2$. Each partially marked left star costs ten or more and changes the other right minima by at most four. One such surplus already covers the at most three bits changed at $r$ by fixing its marks.

Two finite facts now matter. Both refer to the same 81 local products of $r$.

1. With neither private issued and at most two live bits, at most three locals can already have issued. The union of their bits with the fixed past mark bits has size at most four. To verify, cover the live bits by any of the $\binom{36}2=630$ pairs. All three marked bits have future writers. A bit forced into the future outside the pair forces every incident product into the future, hence all its bits. Iterate to closure. Count all unforced locals together, allowing either private as the fixed one. [The maxima](../artifacts/campaign54/rightgaps.json) are three and four. Reversal gives the corresponding end claim. Thus we can prepend the missing prefix and append the remaining suffix in arbitrary order, at local height at most four.
2. With the marks fixed at their middle status every complete local order costs at least **18**. The resulting full path of height at most 17 is impossible.

For the second fact, [the exact finite search](fiftyfour/rightgaps.cpp) stores the union of introduced bits $X$ including the past marks. At a fixed status we may immediately issue all pending local products contained in $X$. Moving any of them forward to this point cannot add a past bit or enlarge the future. For each new introducing product charge the cut just after that occurrence, **before** draining the newly contained products. Compute remaining bits by keeping all bits with two or more outstanding writers and removing the sole writers used by this issue. This retains repeated supports and fixed future marks. The next drained state depends only on the new union. Every private bit implies its common bit in this cubic table, giving five possibilities on each of 12 triples and an injective $5^{12}$ index. For masks $0,1,2$ the failed caps $15,16,17$ visit respectively 2,986,408, 3,364,401 and 2,382,399 states. Reversal, private interchange and equality of the past and future unions for masks 2 and 3 cover the rest. The [expanded orders](fiftyfour/rightgaps.py) verify the full height list
$$16,17,18,18,18,18,17,16.$$

### Achieving all the charges together

Fix any oriented left order with charges at most $H$. At $u$ issue its locals and marks as one block. The mark order is $(0,a_u,b_u)$ if $\Delta_0<0$, otherwise $(a_u,b_u,0)$. The [left recipe](fiftyfour/_cubics.py) and its reversals and private permutations have segment peaks $(0,16,18,10)$ and $(10,18,16,0)$ respectively. When right fees stay minimal throughout, adding their current values to each segment costs at most $h_u$ by $|\Delta_i|\le2$.

Perform the locals of each right vertex together between left blocks. Before this preparation its fee is the union size of past marked bits, afterwards of future marked bits. Both equal the minimum two while exactly one private is issued. Ordinarily prepare at any boundary of right minimum at most $H-16$ between its two private neighbors. This replaces two by at most 18.

If no such boundary exists, isolation forces consecutive private neighbors $u,v$ at a high boundary. The absence of the second charge there forces the relevant edge to be $a_u$ or $b_v$. In the first case prepare just before $u$, in the second just after $v$. These boundaries are low. For early preparation the local peak is 16 or 17, replacing zero or one, then the fee is at most three until the **first** mark of $u$ since its singleton comes last. Its initial left segment costs at most ten, which fits with this surcharge. The delayed case is the reverse. At most one delayed and one early case occur at any low boundary. Service the delayed one, the ordinary ones, then the early one. This proves attainment.

Finally, on any charged interval the designated right vertex has singleton fixed. If it is already present, the change at its $u$ edge is $+1$. That edge is one of $0,b_u$, so $\max(0,\Delta_0)+\Delta_{b_u}\le3$. If absent, the $v$ edge changes the fee by $-1$, giving $\min(0,\Delta'_0)+\Delta'_{a_v}\ge-3$. Either way one of $h_u,h_v$ is at least $15+R$. Thus the added charge raises even the cost of a **fixed oriented order** by at most one.

### Scope of the computation

At trial height $H$ store reachable subsets of completed left stars at low boundaries. Append one star if the new boundary is low. If high, append two together, checking both first charges and the forbidden contact between them. Isolation proves completeness. The [implementation](fiftyfour/_cubics.py) returns an order, each designation and the intervening right preparations, then issues every original product once and checks the tensor again. On the original 12-edge cube the optimum is **22**. On the 48-edge extension it is **25** for 2,736 products.

[The census](../artifacts/campaign54/cubics.json) varies the first incidence at every vertex independently. Private order has no effect by symmetry. A common edge list can induce the choices precisely if the local precedences from each first incidence to both others are acyclic. The last column restricts to that convention.

| Graph | First charges alone | Exact | All assignments | From one edge list |
|---|---:|---:|---:|---:|
| $K_{3,3}$ | 21 | 21 | 324 | 252 |
| $K_{3,3}$ | 22 | 22 | 405 | 303 |
| Cube | 21 | 21 | 1,056 | 804 |
| Cube | 21 | 22 | 432 | 384 |
| Cube | 22 | 22 | 4,965 | 4,005 |
| Cube | 23 | 23 | 108 | 108 |

In the archived `gap` example an optimal first-charge order is $0,2,3,1$ with first private ports $1,2,2,1$. The successive right minima are $0,4,6,4,0$. Between 2 and 3 the two shared private obligations at right vertices 2 and 3 force 22. **Every** way to stay at first charges at most 21 fails. The obstruction is a constraint on an interval of a schedule. Counting just the incidences at either end of the interval loses it.
