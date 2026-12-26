# Campaign LIV · When a third issue slot changes the price of an edge

[Prior local proof](campaign53_proofs.md#exact-prices-on-the-earlier-explicit-graphs) · [Zero copies](../artifacts/campaign54/tripleslots.json) · [Full prices](../artifacts/campaign54/batchprices.json) · [Separate cubic theorem](campaign54_serial.md)

These are LII's original 12- and 48-edge graphs. Let $h_i$ count output coordinates written both in the first $i$ positions and later. Charge
$$
 h_i+\min(w-i\bmod w, N-i)
$$
with the remainder taken on $i$ alone. The extra slots contain issued products awaiting their writes. The last group need only be as large as the actual remainder. The output masks and both operands of every product are checked against the tensor. Splitting a mixed output into two endpoint masks **repeats** the evaluation, so $N$ increases by one. The two masks must partition that output.

## Exact prices

With no repeats, width three costs **16 on the cube, 24 on the torus**, in all three policies. For column-first and deferral this loses the saving at width two. Inner-first pays no more than at width two. These compare 232, 224 and 220 products on the cube and four times each on the torus.

On the cube the following entries are the minimum number of repeated products. Every smaller capacity than seven is infeasible even with all repeats. Width one is from LIII. The two eager orders are inner-first and column-first.

| Issue width and policy | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| One, all | 5 | 5 | 3 | 3 | 2 | 2 | 1 | 1 | 0 | 0 |
| Two, inner-first | 8 | 5 | 5 | 3 | 3 | 2 | 2 | 1 | 1 | 0 |
| Two, column-first | 8 | 5 | 5 | 3 | 3 | 2 | 1 | 1 | 0 | 0 |
| Two, deferred | 8 | 5 | 5 | 3 | 2 | 2 | 1 | 1 | 0 | 0 |
| Three, inner-first | 8 | 8 | 5 | 5 | 3 | 2 | 2 | 1 | 1 | 0 |
| Three, column-first | 8 | 8 | 5 | 5 | 3 | 3 | 2 | 1 | 1 | 0 |
| Three, deferred | 8 | 8 | 5 | 5 | 3 | 2 | 2 | 1 | 1 | 0 |

At capacity 13, column-first beats inner-first at width two. At 12, inner-first beats column-first at width three. Consequently a single ranking by their unbatched output loads or by their product counts cannot make the purchase decisions. The width-three charge at a **particular** cut can even fall below the width-two charge. The lower proofs use only dominance over width one and monotonicity in capacity at a fixed width and fixed number of purchases.

## From issues to local profiles

Use the [local masks](fiftythree/_loads.py) and let $p$ record which of a vertex's three marked incidences have been written. A mark may be one side of a repeated call. $I(p)$ is the union of the corresponding masks $768,49,3123$. Both sides and all policies have minimum local partial loads
$$
 f(p)=(0,2,3,4,4,3,2,0)_p .
$$
The only other shortest local presentations replace a 3072 by its superset 3140 in two cases. At every physical cut the smaller mask can only reduce the live intersection. All constructions use the smaller version.

For a full batch followed by a full batch charge slot counts $(w,w-1,\ldots,1,w)$, including the exit. For each vertex start with the actual set $X$ of introduced coordinates, necessarily $I(p)$ union some subset of the local masks. Every local call whose mask lies outside $X$ in at least one coordinate is still pending. Regard the other local calls as finished. Track these mandatory occurrences separately **through** the batch. At each position take a mark, a pending local occurrence or an idle step. Remove exactly one occurrence on an actual issue. Update $X$ by union and bill its intersection with the union of remaining mandatory masks and future incidences. In particular a mark can expose a whole cluster of eligible calls without having performed any of them. A physical operation whose mask was already wholly in the starting $X$ can be represented by an idle. This understates or preserves every physical cut.

Consider the components of a batch formed by overlapping vertex sets of operations. With at most three operations a disconnected batch has an isolated operation. Replace it by its own virtual batch with idle padding and the remainder by a batch with that operation idle. Put the isolated batch first if that operation decreases the actual live count on its vertices, last otherwise. Its own cost fits the larger of the two exterior bounds. The remaining operations see the smaller isolated charge throughout. Induction therefore gives a sequence of connected virtual batches preserving endpoint progress and the full-batch ceiling. This argument only produces a lower bound. It permits extra idle positions and earlier drains between batches.

For one mark minimize the largest charged cut over all positions and assignments of any spare local calls on its endpoints. Denote the minimum by $J$. Other vertices contribute their $f$. For two and three marks enumerate connected stars and three-edge paths, allowing leaves to disappear for one-sided calls. Simplicity and bipartiteness exclude parallel edges and triangles. For each such pattern compare the relaxed batch peak with the cheapest serial order using $J$ and $f$. The [local computation](fiftyfour/batchcuts.cpp) and [pattern check](fiftyfour/_batchcuts.py) test 300 two-mark and 1,450 three-mark cases per policy at width three. There are exactly **two failures**. A joint colour 1 and a one-sided left colour 2 need only 9 in the relaxation against serial 10, at initial left/right subsets $(0,4)$ and $(1,1)$. Both involve a repeated product. This rules out simply extending the single-mark proof to repeats on the strength of the local tables. A table exception alone does not establish a globally feasible saving.

## No repeats

For simultaneous marks every connected pattern passes. Thus any physical prefix with full charges at both ends gives a path through single mixed edges with $J$ at the two endpoints and $f$ elsewhere. Ignore the last full group and any shorter group, losing at most five marks. At capacity 15 the [cube recursion](fiftyfour/tripleslots.py) reaches 1, 12, 52, 40, 24 and 4 prefixes by number of marks and then none. On the torus at 23 the [translation recursion](fiftythree/barriers.cpp) visits 92,665 classes, reaching only 22 marks of 48. Neither can finish with the ignored positions. The [six complete permutations](fiftyfour/_triple_orders.json) of the sorted product supports give the matching upper bounds.

## Paying for repeats

Keep connected batches intact, including the two exceptions. In the [larger search](fiftyfour/batchflow.cpp) the key comprises 24 incidence flags and the number of splits started. Completing one half of an untouched edge starts a split. Its second half adds nothing. Both halves of the same edge cannot be connected inside a three-operation batch. That would require a parallel connecting edge. All allowed marked batches enumerate their positions and local or idle fillers on their vertices.

At each key keep the **union** of possible introduced sets separately for each vertex. Start at the empty sets. Close each vertex under local-only virtual batches with at least the minima $f$ paid elsewhere. This includes every sequence of local-only batches by monotonicity. For a marked batch use that closure to compute endpoint vectors of charges and resulting sets. Sum the charge vectors over the touched vertices, retaining the coordinatewise minima in the partial order for the compatibility tests. To keep a particular resulting set, require that some vector leading to it fit with some choices at all other touched vertices and the least loads on idle vertices. At any idle vertex retain those introduced sets affordable with the cheapest compatible batch and the other idle minima. Union these projections over all predecessors in increasing order of incidence count. Every physical choice survives by induction. Correlations lost here could only admit spurious paths.

For exactly $b$ purchases let $r=(N_0+b)\bmod w$. If $r>0$ the last $w+r$ positions have a reduced charge at the intervening boundary. Use a separate suffix test there. For $r=0$ the final exit is empty and can be priced as full. With $x$ incidence flags and $a$ purchases started, the remaining marked count is the number of incomplete edges plus $b-a$. Test all possible last mark orders and local fillers. At each cut independently, for every vertex consider each $X\supseteq I(p)$ for which the still mandatory local calls fit the remaining local positions **in total**. Charge before and immediately after a mark as above, and just before a filler. Resetting the sets independently between these cuts is permissive. Failure of this test at every reachable prefix excludes the exact purchase count.

The [price audit](fiftyfour/batchprices.py) tests each still disputed exact count at its **highest** disputed capacity. For instance at width three and capacity 12 the two-repeat column-first search exhausts 3,685 keys including a four-position suffix. It admits two repeats at 13 as a positive control. At capacity seven all six eight-repeat controls pass. Each zero-repeat exclusion uses the separate earlier proof. The [coverage test](../test_composition54_batches.py) checks every cheaper count against these exclusions.

## Real schedules

The [fourteen new permutations](fiftyfour/_copy_orders.json) and prior width-one and width-two orders are all expanded back to input forms and outputs. At seven, keep the four colour-zero products joint and split the other eight. One purchase on edge 0 and two on edges 2 and 8 provide the tight improvements at higher capacities in the cases recorded. A useful search decomposes each vertex into bits 3276 and 819 as in LIII. Place the high group either before or after its only mixed interface. Between two prescribed introduced sets on the low bits, try actual local orders at the current batch phase and charge the other vertices throughout. Limiting these intervals to 22 products missed all eight tight improvements. A bounded depth-first search allowing a 28-product interval found all eight. These searches only discover witnesses. The published permutations, tensor expansion and independent cut counts suffice to verify them.

## Keep the value instead of repeating the evaluation

Now return to width one and the original cube. A delayed edge performs **one evaluation**, writes one side at once and retains the value in one register until the remote write. At each cut put $s=$ number of open edges. Compare a reserved arithmetic slot ($h+s+1$) with a slot charged only before a new evaluation ($h+s+[\text{fresh}]$). In either case the value register is live before its delivery and free after it. Newly required arithmetic storage is charged before the write, consistently with the original definition.

The exact minima are as follows. The allowance counts edges that can wait, independent of how long they wait. The base product counts remain unchanged.

| Allowance | 0 | 1 | 2 | 3 | 4 | 5 | 6 through 12 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Reserved slot, all policies | 15 | 14 | 13 | 12 | 11 | 11 | 10 |
| Reusable slot, either eager order | 15 | 14 | 13 | 12 | 11 | 11 | 10 |
| Reusable slot, deferred | 15 | 14 | 13 | 12 | 11 | **10** | 10 |

Thus even one delay helps. At peak 10 with deferral, five delayed edges buy the same capacity as three actual reevaluations with the original width-one convention. In the [five-edge witness](fiftyfour/_hold_orders.json) four partial values are outstanding at the first full delivery and three at the next. The cuts carry $(h,s)=(6,4),(7,3)$ at zero-based positions 131 and 154. The [verifier](fiftyfour/heldwrites.py) identifies every waiting product by the exact input pair taken from the joint term, accounts for its two complementary nonzero masks and rejects a mismatched delivery. In particular a local call with the same mask cannot stand in for the pending remote value.

### A lower proof in two directions

Use the [continuation search](fiftyfour/_held.py). The three flags at each vertex determine $s$ exactly by counting edges whose two incidence flags differ. A step is a joint write, the opening of a split, or its closing. It changes $s$ by $d=0,1,-1$ respectively. Only the opening consumes allowance. The minimum loads at the idle vertices must fit both the before and after cuts.

In forward order, with the charge for old registers already deducted, the two checks for the reusable slot are
$$
 h_{\rm pre}+[d\ge0],\qquad h_{\rm post}+d+[s+d=0].
$$
The last indicator is necessary because with no held product the next operation must be fresh, unless work has ended and the charge trivially fits. The reserved convention sets both indicators to one. In reverse order the same split still consumes one allowance but the closing and opening are interchanged. The necessary checks for reuse become
$$
 h_{\rm pre},\qquad h_{\rm post}+d+[d\le0].
$$
The extra charge on a local operation likewise moves to its exit. This is a second projection of the same physical constraints, without any requirement that reverse execution be legal as a forward program.

Each vertex stores candidate pairs of introduced mask and mandatory pending union. The latter starts as the union of all local terms. In either direction take local closure separately at each vertex using the current lower bounds elsewhere. Start with $f$, replace each bound by the minimum over its entire local closure and repeat from the same incoming sets until unchanged. Each bound applies at every intermediate local prefix. For the induction, all other vertices of a physical prefix respect the preceding bounds, so every step at this vertex was included. At a mark test both endpoint domains together for affordable pre/post pairs. Project back to the possible results at each endpoint and filter each idle domain using the least compatible endpoint price, exactly as with the batch proof. Memoize failures, including the remaining allowance by dominance.

There is one subtlety. In forward order if another slot is available, all contained pending locals could be drained with no further introductions. If all slots are full, they might still be mandatory. Keep their union through the next delivery until a slot is available. When a real local issue introduces a bit remove just that occurrence from the previously uncontained multiset before testing its exit. In reverse order it is safe for the **bound** to forget all contained locals free between calls. A real issue introducing a bit must still pay at its exit. These operations only relax a physical schedule. Acceptance supplies no construction.

The [complete tests](../artifacts/campaign54/heldwrites.json) exclude the lower prices at allowances one through four and twelve by reversal. At one edge and capacity 13 the forward test alone admits spurious words under every policy. For five at 10 the reverse test admits inner-first and the forward test rejects it. Both reject column-first. Both admit deferral and its independent physical witness succeeds. The reserved-slot test excludes all three at five. The allowance-zero proof is LIII's. The unchanged entries between tested allowances follow by monotonicity.

This is also an example for the general search question. The two projections are incomparable even on one graph with fixed masks. An obstruction in either is decisive. Agreement on existence alone still leaves the need to exhibit a common ordered schedule.
