# Four letters recover the hidden reservations at 572

[Movement](campaign60_movement.md) · [Forecast](sixty/movement.md) · [LIX physical conditions](campaign59_jacobiforest.md) · [Checks](../test_composition60_movement_forest.py)

**On all nine three-path palettes, retaining the remaining degrees and adjacent sums can still lose the next action. Every collision between distinct short-pair reservations is detected by some oriented start of at most four gaps.** On palettes 6 and 7 the complete $3,4,18$ distance search fails, before any choice of origin. These are exclusions of that shape, leaving other shapes and palettes open. A [full placement theorem](campaign60_movement_lift.md) now isolates the exact physical test on all 1,389 palettes.

Keep the eleven paths, the single ordered panel at length 572, and savings of 33 and 32. For saving 33 every gap $1,\ldots,33$ occurs exactly once and every contiguous sum within any one path must be distinct across the family. For each of the 1,389 degree and adjacent-sum choices denote the prescribed sum set by $D$. It has 22 members. A degree-one gap is an endpoint, a degree-two gap is internal. A degree-zero gap is an independent one-gap path.

## What the long path remembers

[Enumeration](sixty/movement_bids.py) · [Palettes 0–2](../artifacts/campaign60/movement_bids0.json) · [3–5](../artifacts/campaign60/movement_bids1.json) · [6–8](../artifacts/campaign60/movement_bids2.json)

At three long paths, generate each short pair with each path's smaller endpoint first and remove exchange symmetry at equal lengths. Require distinct gaps and payments, and reserve every longer distance against $D$. The outstanding payments $L$ are exactly the adjacent sums on the remaining long path. Count classes separately inside each palette and shape.

| Gaps per long path | Pairs | Remaining endpoints and $L$ | All remaining degrees and $L$ | Also every legal endpoint triple | Also four-gap starts |
|---|---:|---:|---:|---:|---:|
| 3,3,19 | 115 | 114 | 115 | 115 | 115 |
| 3,4,18 | 48,699 | 28,271 | 48,678 | 48,699 | 48,699 |
| 4,4,17 | 223,803 | 61,579 | 216,083 | 223,742 | 223,803 |

Here a legal start is a **local** distance test. Begin at either remaining endpoint and use different internal gaps thereafter. Every adjacent sum must belong to $L$. Every longer sum must lie outside $D$ and outside the higher reservations of the two short paths. No distance may repeat. This asks which prefixes are admissible before a completion test. A different prefix language can still have the same empty set of full completions.

For example, on palette zero the two choices

$$
(9,33,13),(10,28,29,14)\quad\text{and}\quad
(10,33,13),(9,29,28,14)
$$

have the same residual gaps and $L$. Their higher reservations are respectively $55,67,71,81$ and $56,66,71,80$. The start $11,23,21$ pays 34 and 44, then 55, so only the second permits it. There are exactly 21 doubled classes on this shape, all split this way.

For the other new shape, 7,484 doubled and 118 tripled classes occur. The triples separate all except 59 doubled classes and one pair each in two tripled classes. On palette zero take

$$
(9,26,27,13),(12,29,28,14)\quad\text{and}\quad
(9,26,27,14),(12,28,29,13).
$$

Both permit the same triples. The four-letter start $10,24,21,15$ pays 34, 45, 36, 55, 60 and 70. The last amount collides only on the second choice. The archive supplies a four-letter separator for each of the 61 remaining pairs. Thus the forecast of a truly invisible pair of higher reservations fails in this population. The opposite transfer to [anonymous stars](campaign60_movement_search.md) is to ask whether all the named triple starts are needed, or if a smaller incidence statistic of the fourth payments determines the earlier histories.

## A joint obstruction on every original palette

[Window code](sixty/movement_windows.py) · [Bounds at all three path counts](../artifacts/campaign60/movement_windows.json)

A 286 run prices an internal antipode. Each end incident to a run of length 285 forces one more by the compulsory neighboring site. Two such contacts rule out the physical lift. A 285 prefix and a 286 run necessarily overlap since the gaps sum to 561. They cannot be nested. Containment would leave only gap one as a difference. Across all palettes just one has this gap in a nonsingleton path, as endpoint of the sole long path, whose span exceeds 286. The extra gap would finish the entire path, impossible. Reverse if needed so that the 285 run is first.

Write the union as $POQ$, with lengths in gaps $i,o,j$, respectively. Then $P,O,Q$ are all nonempty and the sum of $Q$ is one more than that of $P$. The number of gaps in $PO$ is $a=i+o$, in $OQ$ it is $t=o+j$, and in their union $h=i+o+j$. Each run has twice its sum equal to the sum of its adjacent payments plus its two endpoint labels, repeated for a singleton. Bound each list of $k$ payments by the least and greatest $k$-element sums of $D$. Use actual permissible endpoint ranges throughout.

1. For the individual windows this recovers $12≤a≤14$ and $11≤t≤14$. Require $h$ at most two plus the total number of interior gaps. This deliberately relaxes how many must be saved for the other long paths.
2. Bound $2\sum P$ and $2\sum Q$ separately and require their intervals to allow difference two. The last gap of a nonsingleton $P$ must be internal.
3. Add the two original window equations. Their left side is 1,142. The right side needs $h-1$ payments **plus** the $o-1$ repeated inside $O$, plus the first and last gaps of the union and the two ends of $O$. Both ends of $O$ are internal. Use distinct extrema unless $o=1$.
4. Check the union itself against $572+2\sum P=570+2\sum Q$. This last test removes no additional shapes here.

| Long paths | Palettes | Overlap candidates | After difference | After doubled payments | After union |
|---|---:|---:|---:|---:|---:|
| 1 | 1,005 | 111,399 | 99,419 | 87,984 | 87,984 |
| 2 | 375 | 35,409 | 31,479 | 28,675 | 28,675 |
| 3 | 9 | 660 | 583 | 562 | 562 |

The 30,247 exclusions are of proposed **simultaneous window lengths**, counted by palette and $(a,t,o)$. These are opportunities for two forced bad contacts that cannot occur. They do not exclude the underlying palette. The [weighted overlap and complementary triple tests](campaign60_movement_twelve.md) now cut these counts further. Every distance-valid family with at most twelve gaps on each path lifts automatically.

## Completing the distance search

[Residual search](sixty/movement_forest.cpp) · [Lift](sixty/movement_forest.py) · [Palette 6](../artifacts/campaign60/movement_forest6.json) · [Palette 7](../artifacts/campaign60/movement_forest7.json)

Use the same short-pair order as [the earlier descent](fiftynine/_jacobiforest.py). Keep all higher payments distinct even when adjacent sums and remaining degrees coincide. Build a disjoint union of subpaths on the remaining gaps in any edge order. Only vertices with degree still owed are live. Each live end knows the opposite end of its component, initially itself.

* For a live gap $x$, possible neighbors are the intersection of live labels with $L-x$, excluding itself and its opposite end. When it already has a neighbor $z$, reject any $y$ for which $z+x+y$ is already paid. Reject if there are fewer choices than the degree owed. Equality at degree two forces both edges, so choose the smaller one first.
* For every owed payment $j$, the possible smaller endpoints are the live labels $y<j/2$ with $j-y$ live. A reflected bit set constructs this list. It may still include a forbidden cycle closure. Reject an empty list.
* Select a forced edge if available, otherwise a smallest available list among one-degree vertices and owed payments. Try every option, rejecting cycle closure before linking. Joining the paths ending in $x,y$ creates exactly the cross sums of the two lists of contiguous totals measured inwards from these ends. The sum $x+y$ is the purchased payment. Reject any other cross sum meeting $D$, the older reservations or another new payment. Track all sums through 561. Only the quick triple check needs a low 128-bit projection.

Every complete path induces one branch at each choice. With all payments used, the degree counts and acyclicity force a single residual path. The most extensive search gives 62 million calls per palette on $3,4,18$. The two-four comparison stops at 4.5 million. An attempted call beyond the budget is recorded and its partial root earns no exclusion.

| Palette | Shape | Pairs | Complete failures | Calls including interrupted | Largest root |
|---|---|---:|---:|---:|---:|
| 6 | 3,3,19 | 8 | 8 | 204,066 | 36,340 |
| 7 | 3,3,19 | 1 | 1 | 32,897 | 32,897 |
| 6 | 3,4,18 | 5,198 | 5,198 | 42,471,631 | 51,404 |
| 7 | 3,4,18 | 3,507 | 3,507 | 35,306,060 | 53,079 |
| 6 | 4,4,17 | 24,767 | 2,250 | 4,500,001 | 6,999 |
| 7 | 4,4,17 | 18,099 | 1,791 | 4,500,001 | 8,631 |

Subtracting the already excluded prefixes of 20 and 14, then 152 and 98, leaves **8,671 and 3,791 new exclusions**, respectively. The remaining totals on palettes 0–7 are 35,904 and 199,825, including the interrupted cases. Palette 8 was excluded earlier. All ordered charges for the one- and two-path families remain live beyond the earlier controls. No surviving core was found in the descents. The other palettes received the full reservation and window tests. New full traversals there were deferred under the shared thermal limit.

### Applying the physical panel

For a successful core first count internal 286s and both incidences at 285. With at most one forced contact, fix the orientation of the longest path by reflection and try both orders and both orientations of each remaining short path. Assign each of the eight singletons to any of the three seams. Use the [exact split recurrence](campaign59_jacobiforest.md#an-exact-test-allowing-arbitrary-split-tails), followed by the single original ordered mark measurement on every pair. This was the full fallback for a surviving core. The [new placement theorem](campaign60_movement_lift.md) now proves a single order always exists whenever the forced count is at most one. On three paths it suffices to split singletons over two seams and try at most 254 assignments for each pair of orientations. The original observation check is retained for any actual common witness.

The [separate tests](sixty/movement_trials.py) replay [the original physical contacts](../artifacts/campaign60/movement_physical.json) and exercise the new search on [24 smaller residuals](../artifacts/campaign60/movement_trials.json). For each of eight historical paths of four through ten gaps, prescribe its endpoints, gap set and adjacent payments. Direct permutation agrees exactly with the search. Each has one solution up to reversal and none after forbidding either its span or its first triple. At 572, saving 32, the first split order gives 162,403 position hits and 903 distinct remaining replies, exhausting all 163,306 pairs. The other split controls at 540 and 572, the two-antipode failure and the successful contiguous tail all replay. A shift that changes the cyclic layout must still use one actual common set of marks throughout.

For a next test try attaching a four-gap reservation to the longer paths before deciding which of the short paths to place. In reverse, use the four-gap separators to ask whether information in a passing [phase pair](campaign60_movement_phase.md) can distinguish two continuation prices in a fixed ordering.
