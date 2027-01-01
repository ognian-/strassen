# The 496 exchange prices and the width of a detour

[Study](campaign61_rightsets.md) · [Prediction](sixtyone/rightsets.md) · [Construction and replay](sixtyone/rightsets_routes.py) · [Interval search and lower bounds](sixtyone/rightsets_intervals.cpp) · [All new routes](../artifacts/campaign61/rightsets_routes.json) · [Checks](../test_composition61_rightsets_matrix.py)

**All 496 unrestricted exchange prices on the original 32-block board at zero purchases are now exact.** The 36 one-unit gaps left in [LX](campaign60_rightsets_matrix.md) all close at the earlier lower price. Eight require exactly three simultaneous background inversions in the complete-block model. Two require **eleven and twelve**. Even the latter can look free to every single-event test of this resource.

| Peak price |35|36|37|38|39|40|41|42|43|44|45|
|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Pairs |1|2|21|37|39|122|45|173|25|24|7|

The ledger uses [400 LIX equalities](campaign59_gocstep.md#matrix), the [separate four adjacent right proofs](campaign56_toruslocks.md), the 56 prior nonadjacent witnesses and the 36 new paths. Replay includes all 56, all four adjacent right constructions and the seven-step control at positions $(20,23)$ costing 40. These lower bounds allow arbitrary individual instruction paths under the original conditions. The new upper bounds use actual complete adjacent block crossings, both endpoint scripts and the full set of incidences.

## Two different prices

Use the original block order and numbering. Exchange the positions $a<b$ and leave every other block in its original place. At a crossing of consecutive letters $x,y$ after a prefix whose boundary mask is $S$, the grid price is

$$
32+2([x<16]+[y<16])+\min_{u,v}|S\mathbin{\triangle}u\mathbin{\triangle}v|.
$$

Here $u,v$ range over the actual scripts for $x,y$. A right letter offers the full or empty incidence star, a left one a private edge with the option to include its singleton. The earlier central-grid lower bound and script-restoration construction apply at every crossing. The archive reports minimizers, predecessor masks on both sides, the full mismatch and the charge for restoring scripts across the outer boundaries.

Now hold this peak at its proved optimum. Distinguish the two exchanged letters. At each date delete both and count inversions in the remaining thirty relative to their original order. Minimize the maximum of this count. This is a question about complete block paths. There is no assumption that arbitrary instruction paths can be assigned the same inversion statistic. On the 92 nonadjacent cases left after LIX, combining the old exact radii zero through two with the new ones gives

| Simultaneous background inversions |0|1|2|3|4|5|6|7|9|11|12|
|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Exchanges |1|48|7|8|8|6|3|3|6|1|1|

The new radius-three cases are $(1,10),(1,27),(4,27),(7,27),(12,18),(12,20),(27,29),(27,30)$. For $(27,29)$ one legal path at price 38 uses left indices

~~~text
27 26 27 30 29 28 27 28 27 26 29 28 29 30 27
~~~

At price 44, $(4,20)$ requires eleven inversions and $(4,23)$ requires twelve. Witnesses use 57 and 77 moves. No move-count optimality is inferred.

## The projection that prices both crossings at once

Name background letters by their original positions. Record the full predecessor **sets** of the two distinguished letters, including their relative order. This records the three intervals before, between and after them, without internal order. Sorting each interval attains the smallest possible background inversion count $c$ of the state. Swapping two background letters inside an interval preserves this state.

Consider moving the current distinguished letter rightward over a background letter $t$ in its immediate right interval $R$. Write $L$ for the interval on its left. The smallest inversion count at this adjacency is

$$
c+|\{r\in R:r<t\}|.
$$

Indeed $t$ must be the first letter in $R$. That forces exactly the displayed extra inversions when all other letters are sorted. After the crossing, sorting its new left interval saves $|\{l\in L:l>t\}|$ inversions. Moving left reverses these costs. For a crossing between the two distinguished letters require the middle interval empty. No extra inversion is needed. The grid price for the distinguished crossing is determined by the recorded sets and $t$ alone.

**Lower test.** Allow all internal sorting and fetching operations for free, respecting the inversion cap at the required adjacency. Follow every distinguished move whose grid price fits. Any actual path projects to a walk, since even an unsorted arrangement must pay the same compulsory adjacency inversions. For each of the 36 achieved radii close from the destination at one less. All fail, with **611,974** reachable states in total across these tests. The largest two failures contain 107,532 and 137,116 states respectively. Reversing the path preserves prices and inversion counts. The calculation records the distribution of $c$ in each closure.

**Upper test.** Starting at either end with each interval sorted, physically fetch the chosen $t$ by adjacent exchanges, perform the distinguished swap and insert $t$ in order on the other side. Require *each* crossing to meet the peak price. This has the advertised adjacency inversion count. The construction search prioritizes positions near the destination and sometimes tries a wider radius. The script retains these search hints. It certifies the actual smaller peak by replay on all 32 letters, then excludes one less by exhaustive closure. Two difficult paths at $(1,31),(4,20)$ first surfaced by constructing backwards. A failed sorted lift on its own would not prove impossibility.

Thus here the relaxation forgetting internal order gets the **exact secondary price** on every new pair. It uses both sets jointly. This is stronger than treating a cut shared by successive events as a list of independent requirements.

## How much information one event leaves out

Retain only the predecessor set of one distinguished letter, with a bit for whether the other precedes it. Permit the other to move freely among the background letters on its side. Apply exactly the same adjacency calculation to each move of the retained letter. The bit can change only by an affordable crossing between the distinguished letters. First record for each compulsory crossing its cheapest background radius somewhere in this graph, without requiring the chosen occurrences to lie on a common path. Next take the minimum radius for an entire walk in the one-letter projection. Repeat in the other direction and take the larger bound.

The scan through radius five is exhaustive for these numbers. To list predecessor sets, process background labels in increasing order. Including the next one costs one inversion for each smaller omitted label. Once that exceeds the budget no later label can enter. Test both positions of the other distinguished letter. The resulting 1,010 marked states per experiment suffice. A union of connected components across increasing edge thresholds gives the walk price.

| Exchange | Isolated crossings | One letter at a time | Both letters, exact |
|:---|---:|---:|---:|
| $(8,19)$ |5|5|5|
| $(27,29)$ |0|3|3|
| $(27,30)$ |1|3|3|
| Other 33 |0|0|3 through 12|

A single retained order can force more than its separate events. In the 33 other cases even **both** single-order tests together see no cost. The two orders have to coexist on one background. This is the reverse of the [polygon comparison](campaign61_rightsets_programs.md), where permuting whole gadgets preserves all separate layer readings and changes the paid joint stock. The first proposed cross-test in the circuit setting is to keep both live register intervals through an inspection and price bringing a selected operation to their boundary. A separate optimum for each register can be checked against a joint cut exactly as here.
