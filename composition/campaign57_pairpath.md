# Travelling through every address of a signed incidence table

[Prediction](fiftyseven/pairpath.md) · [Refinement and fixed tours](fiftyseven/pairpath.py) · [Fixed certificates](../artifacts/campaign57/pairpath.json) · [Moving cut](../artifacts/campaign57/dualgate.json) · [All positive populations](../artifacts/campaign57/signedgraph.json) · [Checks](../test_composition57_pairpath.py)

Take $k$ disjoint pairs of physical slots, one occupied endpoint per pair. A word $x$ of $k$ bits chooses the endpoints. Weight its history by $(-1)^{|x|}$. These are two positive populations of $2^{k-1}$ histories each, grouped by the parity of the number of second choices. Looking at fewer than $k$ slots leaves an untouched pair. Interchanging its choice bijects the populations while preserving every observed value. In particular summation over supersets of any $k-1$ sites gives zero on the signed difference. This is a primitive column in the Boolean incidence complex with a specified marking. We make no assumption that it is invariant under rotation or odd under reflection.

## Which price is intended?

* Distinguish the two known populations with a membership sensor. Exactly $k$ address bits are necessary, even adaptively, and one address from each pair suffices. A permanently disclosed endpoint choice reduces the additional requirement to $k-1$. A single **simultaneous** half-window test of the mass at a specific transversal also distinguishes, since that word appears in exactly one population. We price reaching the window below.
* Measure a response on each population, for example the existence of a closing support. This gives a signed difference directly. Whether it is nonzero must be checked geometrically.
* Determine the top difference of an **unknown** response accessed one table entry at a time. Every one of the $2^k$ entries is necessary since changing an unread bit alone changes that sum. This lower bound does not apply when the graph and its response law are supplied and one can calculate the answer by inclusion and exclusion. The geometric tables below serve as real inputs for replay of the charged universal procedure.

## Exact travel for one fixed half-window

Arrange the $2k$ labels on a line and pay one per adjacent swap. A read at the central boundary takes the last $k$ labels on the line. It is informative for the complete table when they form a transversal. Other acquisitions can be discarded. With a freely chosen initial layout permit its initial reading. With paired home the order is $(0,1),(2,3),\ldots$ in increasing order and we start there. A closed trip must restore its initial layout. The following prices are **swaps alone**.

| Start | Open | Closed |
|---|---:|---:|
| Freely chosen | $5\cdot2^k-4k-5$ | $5\cdot2^k-8$ |
| Paired home | $5\cdot2^k-4k-5+k(k-1)$ | $5\cdot2^k-4k-4+2k(k-1)$ |

### Reduction of arbitrary jumps to single changes

By [stable sorting](campaign57_sixturns.md#a-closed-travel-formula), a prescribed list of words costs exactly the sum of changes of required relative order for each pair of labels. Ignore dates when both labels are on the same side of the window. First consider free initial layouts.

Within each named pair the charge is the number of flips of that bit. For different coordinates $i,j$, consider the projected two-bit sequence. Keep just $00,11$ and count changes in this sublist. Do the same for $01,10$. Their sum $A_{ij}$ contributes $2A_{ij}$ swaps. Indeed opposite states reverse both cross comparisons that are forced there, and the other parity forces the other two comparisons. Use cyclic changes on a closed list.

Even when several bits change at once, one can refine every jump **without adding to this price**. Keep an ordered list of bit names. For a changing set $T$, toggle its members one at a time in their current list order, moving each toggled bit to the front. The new list starts with $T$ in reversed relative order. Initialize by applying this list update to the jumps in reverse chronology, starting from any list.

To verify the refinement, project onto $i,j$ and delete steps changing neither. A double flip contributes one alternation to the current parity sublist. Between two successive single flips, suppose there are $z$ doubles. The other parity sublist gets an alternation just when the single flips have different names for $z$ even or equal names for $z$ odd. In the refinement, the first bit of each double is the current front of these two bits. Thus the double gives one switch and reverses the front, and the next single causes exactly the switch just counted. An initial run of doubles has to end with the name of the first single at the front. The reverse initialization ensures this for **all pairs at once**. For a circular list the same argument applies between the last and first singles. Every pair has a single somewhere since both projected parities occur. Consequently $A_{ij}$ equals the number of switches in the subsequence of individual flips with names $i,j$. Within-pair charges are unchanged. Extra intermediate words and possible repeats are harmless.

### Why recency forces a large price

In the refined flip sequence keep the most recently used distinct bit names in order. The sum of the switch counts over all pairs is the sum, over $s=1,\ldots,k-1$, of the number of references outside the preceding $s$ most recent names once $s$ names are available. Indeed a reference switches with each other name more recent than itself, or with each preceding distinct name at its first appearance. In a cyclic sequence use the cyclic past.

While those $s$ names stay fixed as a set the words lie in an $s$-cube. On a miss the new cube contains the word just before the flip and shares an entire $(s-1)$-face with the preceding cube. The initial cube, chosen by the first $s$ distinct names, also contains the earlier words. Thus $b$ misses cover at most $2^s+b2^{s-1}$ words. The open lower bound is $2^{k-s+1}-2$ misses.

Cyclically the bound is $2^{k-s+1}$. No word can be in every cube, since its bitwise opposite would be in none. Count vertex memberships in the cyclic list of cubes and subtract memberships in successive intersections. Each visited vertex contributes its number of runs, at least one. Each intersection has size at least $2^{s-1}$, so the union has at most $b2^{s-1}$ words. This also handles a putative single persistent cube, which cannot cover all words for $s<k$.

The lower bounds sum to $2^{k+1}-2k-2$ switches open and $2^{k+1}-4$ closed. Within named pairs there must be at least $2^k-1$ open flips or $2^k$ cyclic flips. Together these give the first row of the price table. The binary reflected Gray sequence attains both bounds. Its flip at step $t=1,\ldots,2^k-1$ is the exponent of two in $t$, and the closing flip is the last coordinate. For any two labels $i<j$ (numbering bits from zero), their flip sublist begins and ends with $i$ and every $j$ is isolated between occurrences of $i$. It gives $2\cdot2^{k-1-j}$ changes. Closing the sequence adds two changes per pair involving the final coordinate. Summation gives exactly the two switch bounds.

### Paired home and signed lifts

For each pair of coordinates, the two complementary comparisons for each of the two parities force opposite orders, while paired home puts both endpoints of the earlier coordinate first. Coming from home costs one extra comparison per parity, and returning does the same. The minimum open charge within named pairs is still $2^k-1$ by starting with the second endpoint of every pair in the measured half. For a return it is at least $2^k$ since the number of flips is even, attained by the final single change of the Gray cycle. Adding these costs to the **open** switch sum gives the second row.

All words are installed by stable sorting at each step. The last central exchange of a step already exposes the requested set, so intervening changes of internal order need no extra acquisition. Increasing inversions is lifted positively and decreasing inversions negatively, restoring the frame on a closed route. The checks include 1,200 arbitrary jump comparisons and independent breadth-first search of positions and visited entries at four and six slots. Six slots give 29 and 36 from paired home. The twenty-slot certificates give **5,165 and 5,256**. The first attempted replay used the opposite convention for the active half and spent a needless flip per pair at the start. Taking the complemented Gray word realizes the stated bound.

## Change the cut when the instrument moves

Now after the exchange at positions $j-1,j$ read the following $k$ sites starting at $j$, cyclically. The first useful reading admits an independent certificate. For each desired transversal with sorted positions $B$ and each final swap $j$, take the pre-swap window positions $R$ by replacing $j$ in that window by $j-1$ and sorting. Stable interleaving costs exactly $\sum_i|B_i-R_i|$ because a selected item can pass an unselected item at unit charge and the sorted pairing minimizes displacement. Add one swap. At six slots the two signs are first available at one and two. At twenty they are first available at **21 and 20**. A closed first detection for either sign together costs twice the smaller price. Every order with a transversal has distance at least that smaller price, since the first acquisition of a transversal in any shortest approach creates one at a changed cut or its complement.

For the whole unknown table the [moving-boundary construction](fiftyseven/dualgate.py) takes **2,084 swaps open or 2,158 closed** at twenty. These are upper bounds. The single-acquisition lower bounds, allowing only one changed reading per exchange, are 1,043 and 1,063. Pay for the approach, one swap for each subsequent new entry and a return from some informative order. At six slots direct search gives exact prices 9 and 12.

Here is the construction. Keep two adjacent pairs across opposite cuts $A,B$. The devices read complementary halves. Reserve one more split pair at the outer edges of the remaining strips. Fix a choice $z$ on the $k-3$ other pairs. The eight toggles $ABABBABA$ acquire all four choices of the two boundary bits over both the current interior choice and its complement. Advance $z$ in Gray order. Make its crossing at $B$, then restore the two boundary slots in their old relative order. This crossing has already given one of the eight readings. The remaining seven are $BABAABA$, leaving one switch reversed for the next stage. The reserved pair separates the two complementary halves of each group. The archive replays every acquisition at its actual changed cut with all signs and the return to identity.

## Real graph and polygon responses

The [population panel](fiftyseven/signedgraph.py) starts at the three pairs $(5,25),(3,9),(22,4)$ in thirtieths. Only the first entries together close. The response is one. For each length 3 through 10 also take distinct odd prime vertices $p_i$ in cyclic order, $u_i=1/p_i$ modulo one. Offer edge $i$ either $u_i-u_{i+1}$ or $2u_i-u_{i+1}$. The first-return order stays $p_i p_{i+1}$. Each second choice leaves exactly its own nonzero primary residual. Hence all first choices close and any other pattern fails, giving the same unit coefficient at arbitrary length.

For the ten edges on $2,3,5,7,11$ the two slots specify absence and availability of that edge layer. These are literal availability histories. A present edge can use any point on its prescribed layer. For each allowed set list a closing subset if one exists, with actual points in units of $1/2310$. The 37 minimal certificates are the simple cycles. For the whole support choose nonzero vertex contributions summing to zero at each vertex, pairing $1,-1$ and using $1,1,-2$ for an odd remainder at an odd vertex. At two an odd degree is impossible. A leaf is impossible everywhere. Independent choices at the vertices give the [earlier exact multiplicity](campaign56_returnlayers.md#exact-checks). The empty set is assigned response zero for all nonempty-closure questions.

| Question | Even population | Odd population | Top difference |
|---|---:|---:|---:|
| Contains a closing triangle | 316 | 320 | −4 |
| Contains a closing quadrilateral | 256 | 220 | 36 |
| Contains a closing pentagon | 106 | 112 | −6 |
| Any nonempty subset closes | 341 | 392 | −51 |
| Whole nonempty set closes | 95 | 98 | −3 |
| Number of closing assignments on the whole nonempty set | 68,354,904 | 19,765,636 | 48,589,268 |

Both signed routes reproduce the two Boolean differences on all 1,024 entries. The signed sum can also be grouped by cardinality since parity survives. That grouping alone cannot tell whether an individual three-edge input contains a triangle. Removing the choice in any specified pair before the question is chosen leaves identical counts of the positive populations on all remaining addresses. Thus the grouping convention determines what survives.

Finally consider a client with a single unknown input and one address per query. A decision tree of depth $h$ has multilinear degree at most $h$ by expanding each branch on its tested bit. Both nonzero top coefficients force worst depth ten. On the uniform input law exact dynamic programming minimizes expected cost by selecting an unasked bit and adding the optimal continuation costs in both branches, stopping on constant subcubes. The optimal total numbers of queries over all 1,024 inputs are **6,594 for any and 6,122 for whole**. The first client must resolve more cases on average even though both worst-case bounds agree.
