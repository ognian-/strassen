# Campaign LV · The one unit lost by grouping pairs

[Earlier batches](campaign54_batches.md) · [Test and replay](fiftyfive/pairwindow.py) · [Physical permutations and local table](../artifacts/campaign55/pairwindow.json)

On the original LII cubic graphs, the fourth position allows two disjoint pairs, with two calls in each pair sharing at least one incident vertex. There need be no isolated call. **Making both pairs contiguous inside the same four places costs at most one unit of peak, and one is necessary.** Both local orders within each pair are free. If two extra idle-padded groups may replace this group, as in the earlier relaxation, the charge never increases.

We use the original width-four price. Add $4,3,2,1,4$ to the five successive partial-sum counts of a full group followed by another full group. A final shortage reduces the last addition. We keep the full exterior charges here, as in the earlier lower-bound method. These are local results with a fixed exterior, independent of any optimum over the entire graph.

## Proof by the overlap of two calls

For a pair write $u,w$ for its before and after counts and $v,v'$ for the two possible intermediate counts on its vertices. For a bit written by both calls its contribution to $v+v'-u-w$ is at most one, or at most two if no other call writes it. Every other bit contributes zero. This follows by checking whether there is an outside writer in the past, future, both or neither.

Across all three policies the maximum overlap counting two-writer bits twice is **four on a left vertex, six on a right vertex**. The checker uses every local support and all three marks. Two distinct calls can share at most one endpoint by simplicity. Splitting an edge into repeated evaluations preserves the count at each endpoint. Consequently

$$
\min(v,v')\le\lfloor (u+w+6)/2\rfloor.
$$

Put a pair with nonpositive change before a pair with positive change. For two padded batches place the two calls last in each batch, ordered to minimize its interior count. The intermediate surcharge is only one. At the join the uncharged count does not exceed the larger exterior value. Thus the original full exterior ceiling suffices.

For a **single** group keep the pair containing the original first call first, with that call leading, unless its net change is positive and the other pair decreases. When this exception does not occur the join is safe, the first interior charge was already paid and the other pair can choose its cheaper order. In the exceptional case put the decreasing pair first in its cheaper order. Its intermediate count is at most its starting count plus two by integrality. With the three-slot surcharge this spends at most one more than the starting bill. The join and the second pair are safe. This proves the claimed upper bound.

## Physical equality

Use a complete zero-repeat cube order, fixing every call except positions 52 through 55 from zero. The [archive](../artifacts/campaign55/pairwindow.json) records the permutation of sorted supports and all 24 reorderings for each policy. In the original four positions use a local 1 on vertex 4, edge 8, a local 3123 on vertex 6, then edge 9. The first and last form one pair, using vertices 3 and 4. The middle two use vertices 2 and 6. Write $h$ for the partial count on entry.

| Policy index | $h$ | Complete original peak | Best contiguous peak |
|---|---:|---:|---:|
| 0 | 32 | 36 | 37 |
| 1 | 31 | 35 | 36 |
| 2 | 31 | 35 | 36 |

The original profile relative to $h$ is $(0,0,2,-2,0)$. The inner pair has change $-2$ and both orders pass through $+2$. If grouped first, it spends $2+3$ immediately. If grouped second, it spends $2+2+1$ at the last interior cut. The checker rebuilds both operands and each nonzero output, including equal-support occurrences, and verifies the entire tensor after every tested permutation. This confirms the [forecast](fiftyfive/order_forecasts.md) only for actual grouping.

## An independent check at the level of marked progress

Use the [local profile generator](fiftyfour/batchcuts.cpp) on two positions at a time. For a set of one or two marks, enumerate the 72 and 300 respective choices of incident sides, colors, and starting flags. Extra places can be local or idle. Denote the minimum exterior loads before and after by $a,b$ and any actual relaxed triple by $u,v,w$. Minimize $\max(4+u,1+v,4+w)$ over triples and both orders, obtaining $J$. Subtract $J$ from all five numbers for this case. This normalizes the price of an independently padded pair to zero.

With the second normalized record denoted by $c,d,x,y,z$, the better serial price is $\min(\max(c,b),\max(a,d))$. Compare that with each of the six interleavings charged at $4,3,2,1,4$. Larger $a,b$ and smaller $u,v,w$ only make this test harder. The raw counts 5,841, 5,927, 5,927 reduce to the same 63 maximal records. Of $3\cdot63^2$ tests using ordered records, 777 are tight and none fail. Pairs without marks may be erased in this progress calculation. This separate check allows the exterior to reset to a minimum. The overlap proof also works with actual exterior loads.

The [LIV triples](../artifacts/campaign54/tripleslots.json) and [priced repeats](../artifacts/campaign54/batchprices.json) were independently rerun and compared byte for byte. Their width-three prices are unchanged. Connected four-call patterns, exact full-graph minima at width four and terminal batches with partial exterior charges remain separate questions.
