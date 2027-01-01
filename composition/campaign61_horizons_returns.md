# A first strict saving on the full return polygon

[Forecast](sixtyone/horizons.md) · [Solver](sixtyone/horizons_polygon.py) · [All prices and witnesses](../artifacts/campaign61/horizons_polygon.json) · [Earlier travel bounds](campaign60_horizons_returns.md#travel-and-joint-histograms-under-two-column-erasures)

Keep the full permutation of the moving slots after the first edge, and, in the blind experiment, the orientation as part of the target. At each visited layout buy as many independent joint histograms as needed. Each comprises one, two or at most three dates of the integer cumulative turn. In the pairs experiment its size is at most two. Under two column erasures, even within a purchase, the answer retained is its marginal on the surviving dates. Costs count columns given a maximum open travel budget. The instrument, the protocol with the positive half of the first edge marked, and the blind variant are [unchanged](sixty/horizons_polygon.py).

Here are the exact minima, written as pairs limit / triples limit.

| Vertices | Crossings | Unmarked | Marked | Marked with hidden sign |
|---:|---:|---:|---:|---:|
|6|3|9 / 9|8 / 8|8 / 8|
|7|2|12 / 12|11 / 11|11 / 11|
|7|3|**11 / 10**|9 / 9|9 / 9|

Together with [the lower orders](campaign60_horizons_returns.md#the-complete-six-vertex-travel-price) this gives the first size, then the first travel budget at that size, with a strict advantage in the unmarked full problem. The [home quotient](campaign59_spiralreturns.md#the-first-home-board-where-a-triple-buys-a-saving) has a different target. At seven the unmarked route 23 already saves a column at two crossings, from thirteen to twelve, but other routes buy twelve with pairs. The marked and blind route 343 saves a column at three crossings, from twelve to eleven, also lost on reoptimizing the route. In contrast, the ten-column saving survives reoptimization.

### Two ten-column installations

Number adjacent swaps from zero in the six moving slots. A triple below is always the law on dates 2,4,5 and a single is date 5. Count the initial layout as step zero.

| Walk | Home | After step 2 | After step 3 |
|---|---|---|---|
|232|Triple twice|Single|Triple|
|323|Triple and single|Triple|Triple|

Neither installation needs a purchase at the first new layout. Positions and dates stay physical, so the double purchase at home is two separately erasable copies. In the marked and blind experiments a different route, 132, buys nine columns already with pairs. Deciding whether to install the mark and deciding whether to increase the maximum group size are therefore linked in this tariff.

### From transpositions back to all histories

The terminal count at date $n-1$ is independent of the order of the final two moving names. The visible layout is therefore the ordered first $n-3$ of the $n-1$ moving slots. All labels are permutable. Generate all walks through budget crossing the boundary immediately before the final two, required since otherwise exchanging those two preserves every purchased law. Canonicalize the visited sets by trying each member as reference and either naming of its unseen tail. Drop all sets contained up to relabelling in a different feasible set. This leaves 7 cases at six and 3,14 at seven. The reductions use repeated purchases, no return obligation and the full history populations.

Start only with the 600 and 5,400 unordered transposition pairs respectively, on one fixed sign in the blind experiment. For every comparison and available group record its deletion distance. Agreement gives zero. Otherwise the distance is one plus the least distance of the one-column deletions of the group, with equality of laws tested by integer regrouping of the full histogram. Distances add across purchases since agreement is needed on all of them. Thus each comparison needs three total units. Remove a comparison whose distance profile dominates another coordinatewise, and keep a cheapest group for each identical remaining profile. At a positive need branch on every group giving it a positive distance. Memoize the three disjoint sets of comparisons still needing three, two or one units. Repeated purchases commute, so some purchase in any feasible solution can always be taken on the chosen comparison first. The recursion gives a lower bound irrespective of other changes than a transposition.

Test the selected solution against **all** 120 or 720 histories, doubled when sign is hidden, for every pair of physical deletions including deletions within one purchase. A failure would supply new necessary comparisons for another iteration. All $24\times3\times2=144$ initial optima passed. Thus the transposition problem gives the exact minima in this experiment. This does not imply that any transposition-separating solution separates every pair. The [archive](../artifacts/campaign61/horizons_polygon.json) gives the surviving lower obligations, the purchase lists in (step, date mask) notation with bit zero for date two, and the all-history verification count for every case.

## When does the third overwrite happen?

Keep the [intermediate reading and one translation across precisions](campaign60_horizons_returns.md#an-intermediate-observation-on-the-damaged-tree). Insert one additional **hidden** zero write either before the intermediate binary observation or after it, before the final observation modulo four. Allow repeated locations. Only the original two writes may be named, at their own dates. Each entry gives the minimum coarse alphabet, the minimum isolated fine alphabet and the minimum successive fine alphabet at that coarse optimum. The fine observation includes the stored intermediate observation. All prices are numbers of names.

| Addresses named | Early, ordinary | Early, translated | Late, ordinary | Late, translated |
|---|---|---|---|---|
|Neither|2,15,15|4,19,23|2,8,12|3,15,23|
|Second|2,12,12|4,19,23|2,8,12|3,15,23|
|First|2,14,14|3,15,23|1,8,8|1,15,15|
|Both|2,10,12|3,14,22|1,8,8|1,14,14|

For each placement enumerate the 32 legal original coefficient vectors times $4^3$ ordered addresses and merge equal observations and desired responses. For each low observation, group final demands by desired low response. The sorted maxima of their multiplicities over fine observations give the child bill, with coordinatewise maxima over low observations. In the translated variant use the exact [parent and child cycle rule](campaign60_horizons_returns.md#an-intermediate-observation-on-the-damaged-tree) with the quarter-turn action, including all choices of parent allocation at each orbit. The solver records ordinary child capacities and an attaining orbit allocation separately.

The early placement removes the old sufficiency of naming the first address even at coarse resolution. In the late placement naming the first still buys the entire ordinary improvement, but translation now charges one more successive name if the second remains hidden. In particular comparisons that agree at one price can disagree at another. A useful next test in both problems is a paid first reading before a hidden second location is chosen. Compare a precommitted walk with a walk allowed to condition only on that reading. Return the resulting partition to the orbit allocation before assuming that every independently cheap suffix admits one translation.
