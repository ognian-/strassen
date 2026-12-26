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
