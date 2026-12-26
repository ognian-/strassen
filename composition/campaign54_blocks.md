# Two displacement windows and the price of remembering dates

[Problem and previous controls](campaign53_calendars.md#the-interval-behind-the-deadline-sequence) · [Register](campaign54_plan.md) · [Clauses](fiftyfour/_tworange.py) · [Signed verification](fiftyfour/rangevalid.py) · [Prices](fiftyfour/overlap.py) · [Masks](fiftyfour/twoblocks.py) · [Measurements](fiftyfour/slotcounts.py)

For producer 41, permit any two **disjoint** intervals of jobs inside 43–73, with independent displacement limits. A job stays within its interval. A zero radius or a singleton does nothing. Truncate each radius at the interval's length minus one. This includes every effective radius, adjacent blocks and the cases with just one or no block. It gives 1,107,568 pairs, 4,960 singles and the identity.

We get two different answers to the interval question.

* To **certify** feasibility one interval of read slots with a threshold and at most two named exceptions suffice, once the correct branch is supplied. Every branch has a construction or a cover by signed constructions.
* To **decide** feasibility from interval counts one can need five fixed counts, or four adaptive ones, even with the total given. In this statement the counter knows the permission, one public exception and where necessary one more flag described below. Forgetting the flags altogether can already lose the decision with every slot visible.

Even complete knowledge of the deadline decision does not determine the minimum bill. There are 767 distinct decisions on the 31 labeled deadlines. **158 of them**, covering 135,294 permissions, admit two different optimum price pairs. For example take a first block 43–44 with radius one and give the second block radius three. The second blocks 45–60 and 56–60 give exactly the same decision. Their two- and three-position costs are respectively $(77,74)$ and $(78,76)$.

## What any schedule forces

Use zero-based positions and reads. The sixteen original producers are
$$
 A=(48,49),\quad B=(64,65,66,67),\quad C=(54,55,56,57),\quad E=(68,\ldots,73).
$$
Write $P_i$ for the greatest **new** position encountered through index $i$ in this list. The service date is $P_i+1$. Permute the assigned producers freely within a common service date. A deadline $(i,j)$ asks that the producer assigned to read $j$ have position at least $P_i-8$. There is an own test $(j,j)$ and, except at 15, a cross test $(j+1,j)$. Use bit $i+j$ for that literal. A slot is occupied if any test at that slot is requested. A deadline test asks to avoid expiry. Paid retention is a separate optimization.

First take $P_1<P_2$, $p=P_5\ge63$ and every $C$ position below $p$. Below we handle the exceptions. Let $s$ be the first index at $p$ and $e$ the last. Then $2\le s\le5$ and $9\le e\le15$. Use the following flags from the **actual** service assignment.

* $B_0$ indicates that $F=(2,1)$ passes. Put $G=1$ for $s=2$. Otherwise $G$ indicates that $(s,s-1)$ passes.
* Let $D$ count the $C$ positions below $p-8$. Set $h=B_0$ for $s=2$ and $h=G$ otherwise. Put
  $$
  d=\max(D,\ e-s+1-9+h).
  $$
  The interval $[p-8,p]$ has just nine places. A passing cross read into the first date of the tie uses one of them outside the tie. Hence at least $d$ producers within the tie are stale, even if additional high jobs have moved. Each needs a wholly unrequested slot in $[s,e]$.
* Put $L=1$ if $B_0=0$, $s>2$, and either some stale $C$ was still fresh at $P_2$, or $d>D$. Otherwise put $L=0$. The extra latitude for $d>D$ is deliberate. A stale producer outside $C$ may have a later expiry.

The resulting necessary alternative has key $(s,e,d,B_0,L,G)$. It excludes $F$ when $B_0=0$, excludes $(s,s-1)$ when $G=0$, and asks for at least $d$ vacant slots in $[s,e]$. Extra failures outside these conditions can only strengthen the obstruction.

### Getting a finite list without guessing a service order

We relax the permutation to intervals of permissible positions. Keep the leader at $p$, the four $B$ jobs and the tied prefix of $E$ at or below $p$. Bound their parents at $p-1$ or earlier. The immediate parents at the original indices are 50–53 for $B$ and 58–63 for $E$. Use the actual upper bound on job 64 minus one for its parent 50. The difference matters, for example when both 60 and its child 70 move.

Sort the two $A$ positions, the $B$ positions strictly before $s$ in the list and the four $C$ positions, each group separately. These exchanges are legal in the relaxation. Two inverted jobs must lie in the same window and uncrossing preserves the radius. The largest $A$ position is now assigned to 49. The first $B$ position can only go down and the largest before $s$ can only go up. Keep the bound on parent 50 from the **original** first $B$ before sorting. The last $4-D$ sorted $C$ positions are at least $p-8$. For $s>2$ and $G=1$ the last $B$ before $s$ is also at least $p-8$.

When $s=2$ use $z=p$. Otherwise, if $B_0=1$, set $z=\max(P_2,57)$, and if a stale $C$ licenses $L$, set $z=\max(P_2,51)$. In the remaining cases $p$ suffices as a cap. Require position 64 at most $z$ (here and below an original job number refers to its new position). For $B_0=1$ and $z>57$ require job 49 at least $z-8$. For the stale-$C$ license require job $53+D$ at least $z-8$. Clipping at 51 uses the earliest possible position 43. The program enumerates these caps and both choices of an optional license. It grants the additional $d>D$ latitude automatically when applicable. It never requires the sorted assignment to be a legal signed circuit.

Three exceptions reduce to easier alternatives in this list.

1. If an $A$ position reaches or passes job 64 then one block contains 49–64 with radius at least eight. Send jobs $49,64,54,55,56,57$ to $52,60,59,61,62,63$ respectively. Place the rest in increasing order. The radius is at most six and all deadlines pass.
2. If $p\le62$, one block $[l,r]$ of radius $R$ contains 59–67 and $R\ge5$. Indeed the four high jobs must all move into positions at most 62. Put them at $b,60,61,62$ where $b=\max(57,l,64-R)\le59$. Leave job 49 or move it to $\max(49,b-8)$ if needed to pass $F$. When $F$ actually passes there is room for this move. If $b>57$ the original job 64 cannot have been earlier than $b$ and some $A$ reached at least $b-8$. A shift of 49 to the same threshold is then available. Fill gaps in order within the respective windows. The $C$ jobs stay at or above 54. This gives $p=62,s=5,e=9,d=0,G=1$ with at most $F$ charged.
3. If $p\ge63$ and a $C$ lands beyond $p$, its block also contains 67. For $p<67$ it must meet the block bringing 67 to at most $p$. Its left end is at most 57 and its radius at least seven. The second construction works with $b=57$, clearing $F$ as well.

For these reductions it suffices to realize the interval bounds. The physical witnesses are checked separately.

For any given intervals, match released jobs to successive places by earliest upper bound. Exchanging the job used in the next place with the available one due first proves exactness. To enumerate minimal permissions, split the sorted constrained jobs at every cut. On each side the forced moves determine a required hull. At fixed radius sweep its left endpoint outward, moving the right endpoint inward to the last feasible choice. A larger window preserves feasibility by leaving added jobs fixed. A failed next shrink gives the first new candidate at the next left endpoint. Enumerating all caps, retaining pairs of disjoint windows and removing permissions which contain a cheaper one for the same key gives [58,968 interval systems, 499 keys and 2,522 minimal combinations](../artifacts/campaign54/rangebook.json). Containment allows a single wider window to implement both smaller ones. Empty pieces need no window.

### Closing the relaxation on actual producers

For each maximal literal request of a branch, omit exactly the named exceptions and both tests of exactly $d$ slots in the tie, with just one test at the end. Match increasing required positions against increasing actual positions within each date. Eligibility is nested. Removing the first $d$ slots is the hardest omission because the last slot may carry the next deadline. For **2,354** combinations one layout suffices. For each of the other **168** the [cover](../artifacts/campaign54/rangevalid.json) gives valid combinations on equal or smaller permissions whose union includes the entire requested family. This last assertion is on the whole Boolean table. No one layout is promised to work for every demand.

The verifier rebuilds 991 distinct signed layouts, checks operands, outputs and the shared memory trace, and replays all 140,460 maximal requests of the directly valid combinations. Dropping obligations preserves a successful order. Thus the union of the necessary alternatives is exact.

The [census](../artifacts/campaign54/twoblocks.json) groups permissions by the 725 window requirements that they contain. There are 7,783 such patterns. Bits 0–2 are free. Bits 3–9 stay separate. At slots 5–14 the two tests always enter the same occupancy condition, giving one bit of weight three when set. Slot 15 has one test. This gives 18 bits and restores the literal count by the weights and a factor eight. Maximal successes include **both** tests of every selected pair and every free bit. Minimal failures choose **one** test from each selected pair, and no free bits.

Across the 767 distinct decisions we save 105,967 maximal successes and 245,125 minimal failures with 2,287,858 single deletions. The latter two totals become 33,585,105 and 329,961,713 after restoring the names. The archive stores little-endian three-byte masks and two-byte success indices in increasing failure and deleted-bit order, compressed with zlib and base64. [The decoder](fiftyfour/_clauses.py) expands a deletion to a maximal success containing every other request. Both choices of a paired literal use this same witness. Function `read` takes the actual requested names and a permission and supplies a signed layout and service order, or reports impossibility. It also works when a failed branch needed several replacements.

## Retained coefficients and scratch

Put $f=1-B_0$, $g=1-G$, $a=c-1$ and let $c=2,3$ be the positions available above the background. The minimum for each permission is the least of the following expression over its accepted **keys**, before imposing any optional user deadlines.
$$
 16\big(2d+f+g-[e=15]\big)
 -a\left(2[d>0]+f[d=0\text{ or } L]+g[d=0]\right).
$$

A stale producer costs two reads except possibly the last producer in the program. When $e=15$ we have $d\ge2$. The two outside failures each cost at least one read. At the relevant services at least one scratch is always needed for a charged read. Indeed, the first possible expiry of a moved producer has date at least 53. From date 50 the nine-place background already uses the full $9\cdot64+8\cdot128=1600$ positions since every row from original job 41 on has all its blocks present. The base is unchanged under all these permutations. A full retention of sixteen never fits there.

If $d=0$ each outside failure can save at most $a$. Otherwise choose $d$ stale producers in the tie and write $k$ for their total retained pieces. At the **first** service of one of these producers all those retentions are live, so $k\le a$. They save at most $2k$. If $g=1$ the first service in the tie charges the previous producer while all $k$ are live, saving at most $a-k$ more. If $f=1$ and $L=0$, either $s=2$ or we may choose the $d=D$ stale lows all expired at $P_2$. In both cases the $F$ service likewise saves at most $a-k$. Even using both outside savings gives at most $2a$ in total. With $L=1$ allow $F$ the independent saving $a$. Other failures were omitted from the lower bill altogether. This argument also covers an order that sacrifices a nominally available clearance.

For the converse, at **each** of the 725 window requirements and each capacity the [price archive](../artifacts/campaign54/overlap.json) gives a contained signed layout with an attaining service order and integer retention amounts. The [backwards solver](thirtytwo/returns.py) prices both reads with the actual expiries. A separate forward pass counts all still-live retentions plus the number of charged scratches at each service. Passing to larger permissions preserves these witnesses, and every lower-bound key has a minimal requirement in this list. Thus taking minima over contained requirements is exact, including the 14 different price pairs in the census. The old 24 single-window comparisons agree on both price and literal count. At radius three in 43–73 and 43–67 the two old orders still charge $(78,76)$ and $(77,74)$ at the same minimum number of expiries.

## A general criterion for fixed interval readings

Let $x$ be a binary word of length $n$, with a public total, and let the desired answer be any function $V(x)$, possibly vector-valued. Connect prefix cuts 0 and $n$ for free. Each interval measurement is one edge joining its endpoint cuts. Two words give the same data exactly when their prefix differences are constant on each component, zero on the anchored one.

It suffices to test all unions of unanchored components for a **unit** change of prefix differences. To see this, peel a positive difference by its superlevel sets, and a negative one by the corresponding sublevel sets. Each layer is a union of components. Across an adjacent pair of cuts the difference changes by at most one, so at most one layer changes the bit there, in the direction of the final change. Every intermediate word is binary. If the endpoints differ in answer then at least one layer changes the answer. Negative layers are covered by reversing the two words. Conversely any such unit move gives two indistinguishable words.

Call an interior cut active when some adjacent swap there changes the answer. Inactive adjacent swaps imply that $V$ depends only on the counts in the consecutive runs between active cuts and the two ends. We can move every inactive measurement endpoint back to the preceding active cut or the left anchor without increasing cost. Here are details that matter for binary data.

* Any unit assignment on the resulting graph extends to the original graph by copying its preceding value onto each inactive cut.
* Given any legal unit change with those active values, the net change in a run is determined by its two ends. After copying, it is concentrated at the last bit of the run. If it is $+1$ the run already had a zero, and if $-1$ it had a one. Place that bit last and permute the others to keep the counts. With zero change use the same arrangement on both sides. Both answers are preserved, so an obstruction on the new graph is also an obstruction on the old one.
* The same argument permits testing only the copied extension when all measurements have active endpoints.

For $k$ active cuts the minimum is therefore $k$ minus the greatest number of disjoint nonempty free parts such that every union of those parts admits **no** answer-changing unit move. Anchor the rest and connect each part by a tree. The forest edge count gives the converse. No singleton active cut is free. The [search](fiftyfour/_cutcounts.py) branches on the first remaining cut, tries every admissible part containing it or anchors it, and bounds further savings by half the number remaining, rounded down. With a little-endian word and a mask $h$ on interior cuts the prescribed swap at each run's ends changes the word from $x$ to $x+h$. The program checks the requisite start and end bits before comparing answers. [Independent tests](../artifacts/campaign54/countpanels.json) compare 140 small functions through length six against enumeration of all interval choices. The chosen large panels are checked by grouping actual measurement vectors.

## What to remember on this producer

Start with $F$ public and the fourteen occupancy bits of slots 2 through 15. To check whether these suffice, compare own alone, cross alone and both at each of 2, 3 and 4 for **every** setting of the other bits. Cross alone always agrees with both. Own alone can differ. The [flag census](../artifacts/campaign54/slotcounts.json) needs one extra public cross bit at slot 2 on 16,326 permissions, at 3 on seven, at 4 on eleven, and nowhere else. It stores a separating pair for each affected class. No permission needs two. When the extra cross is present its slot is known occupied, so delete that position and subtract its known contribution from intervals that span it.

For each choice of these public flags we minimize fixed counts. We then allow the free total to determine the fixed panel, and finally adapt to every preceding count. Worst case over flags and totals gives the following numbers of permissions.

| Count budget needed | Fixed | Fixed after total | Adaptive |
| ---: | ---: | ---: | ---: |
| 0 | 370,830 | 370,830 | 370,830 |
| 1 | 426,706 | 426,743 | 426,743 |
| 2 | 187,368 | 187,331 | 189,527 |
| 3 | 76,465 | 76,465 | 89,455 |
| 4 | 47,207 | 47,207 | 35,974 |
| 5 | 3,953 | 3,953 | 0 |

For a fixed total set the answer outside that layer to zero. This preserves the prefix proof since the total is anchored. For adaptive queries [the recursion](fiftyfour/_counttree.py) accepts a constant cell immediately. Otherwise try an interval and require **every** nonempty answer cell to succeed at one smaller depth. Suffix queries duplicate prefix queries by the known total. In seeking a four-query upper bound for a five-query case we use the active cuts first. Every lower search tests **all** endpoints. A one-query strategy is already fixed. All improved trees are replayed on every word in their stratum. The 767 decisions reduce to 602 distinct conditional problems. Waiting for the total before choosing a fixed panel helps on 37 permissions. Subsequent adaptation helps on 20,343 more, including savings of two readings.

For example, take $(43,58,1)$ and $(63,72,5)$, with $F$ absent. This is class 496 and conditional case 369. At each total 8, 9 and 10 the fixed minimum is five and the adaptive minimum is four. At total nine, rejecting depth three visits 3,697 distinct subproblems. This example works with just own deadlines. A fixed panel for all totals here reads slots 3–13, 4–12, 5–14, 2–9 and 2–11.

A different instrument must choose its panel **before** learning any of four flags, namely $F$ and the three cross bits at 2–4. It reads the own bits at 2–4 and the occupancy bits at 5–15. All fourteen bits are independent of the four flags. Use the same criterion with the vector of sixteen answers. This variant needs as many as eight fixed counts, attained on 1,862 permissions. Class 496 has eight active cuts, after slots 2, 3, 4, 9, 11, 12, 13 and 14. The [witness table](../artifacts/campaign54/countpanels.json) supplies a flag word and two indistinguishable inputs for **each** of the 255 nonempty cut sets. The different instrument and the time of disclosure both matter. The eight is not a bound for the cost of the natural occupancy panel above.
