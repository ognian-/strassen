# Separating physical origins from distance completion at 572

[Forecast](fiftynine/jacobiforest.md) · [Calculation](fiftynine/jacobiforest.py) · [Archive](../artifacts/campaign59/jacobiforest.json) · [Checks](../test_composition59_jacobiforest.py) · [LVIII short paths](campaign58_movement.md#returning-to-the-572-degree-choices)

At length 572 a saving of 33 forces eleven paths on gaps $1,\ldots,33$ and a tight cyclic placement. Within each path take the partial sums including zero as sites. Every positive distance along a single path must occur only once across the whole family. There can be at most one antipodal pair among **all** the sites. The [LVI degree and sum reduction](campaign56_tailguard.md) leaves 1,389 candidates with $b=1,2,3$ long paths. All remaining paths have one gap. The following test handles every physical origin once a putative family passes the distance test.

## Two obstructions that survive splitting the tail

A distance 285 in a path incident to its first site and the preceding site's compulsory neighbor give one antipodal pair. More explicitly, take a path starting at zero. If 285 is occupied, the preceding path ends at $-1$ and the two are opposite. Apply the same rule at the last site with the following path. Thus each end incidence of a distance 285 forces one antipode regardless of the placement of the other paths. Any internal distance 286 forces another. If **a whole path has length 285** both incidences occur and give distinct pairs. This already rules the family out even without an internal 286. The whole-path case cannot occur on the much longer single core of LVI.

For another quick bound, each two different paths support at most one antipodal pair. Two such pairs would give the same distance on both paths or two distances summing to 572. The first is forbidden by the distance test. The second is impossible since the sum of all the spans is only 561. Thus cross-path contacts can be represented by a simple graph with at most one additional loop over all paths. The compulsory length-285 edges specify particular neighbors after the cyclic order is chosen.

## An exact test allowing arbitrary split tails

[Subset recurrence](fiftynine/_jacobitails.py) · [Physical checker](fiftyfour/rulers.py) · [Original price contract](campaign54_rulers.md#1-the-distance-condition)

Fix an order and orientation of the long paths. Assign each of the $11-b$ singleton gaps to the seam following some long path. There are $b^{11-b}$ assignments. A set of gaps $S$ in a seam occupies an interval of exactly $\sum_{a\in S}(a+1)$ dates. Hence the assignment already fixes the starts of **all** long paths and every seam interval. Let $A$ be the resulting long-path sites and $O(B)=B+286\pmod {572}$.

Join two seam intervals when the opposite of one meets the other. The graph of nonempty seams is a matching. A seam cannot see itself since the total seam length is at most 75. This proves the claim at one and two seams. With three seams, all adjacent sums 34 through 53 occur, so every path with three or more gaps has span at least 54. An opposite seam of length at most 46 cannot cross a whole long path to hit two other seams. These facts use the actual LVI budgets.

Count antipodes internal to $A$ first. For an isolated seam ending just before $R$, mark $O(A)$ and set $P(\emptyset)=0$. For a remaining inventory $S$ write $x=R-\sum_{g\in S}(g+1)$ and use
\[
 P(S)=\min_{g\in S}\big\{
      [x\text{ marked}]+[x+g\text{ marked}]+P(S\setminus\{g\})
 \big\}.
\]
This pays exactly once for each antipode joining the seam to the long paths. It takes at most $|S|2^{|S|-1}$ transitions on a nonempty inventory.

For a matched pair of seams try every permutation on the one with fewer gaps. It has at most four, even at $b=2$. Pay its contacts with $A$ and add the opposites of its sites to the marks for the other seam. Use the same recurrence there, charging each new contact exactly once. Minimize over those at most 24 orders. Different matched pairs and isolated seams have no possible interaction, proving additivity for a fixed assignment. Minimization over the assignments and oriented cyclic orders is the exact minimum over all layouts, including any number of empty seams. Retaining the minimizing sequence reconstructs **one common placement** for all the antipode tests. This reduction applies even when all contiguous-tail choices fail.

### Physical controls

The [saving-32 control](campaign58_movement.md#returning-to-the-572-degree-choices) has four long paths, outside the three-path claim. Here the calculation first checks the matching condition explicitly. With a contiguous tail the old order passes at one antipode. Another order of those paths fails at two even after minimization within that tail. In twelve split cases put the first $k$ singleton gaps in the first seam and the remainder in the third. The seams interact in every case. The results agree with literal enumeration of both orders.

| Length | $k=1$ | 2 | 3 | 4 | 5 | 6 |
|---:|---:|---:|---:|---:|---:|---:|
|540|0|3|2|2|3|2|
|572|0|1|1|0|0|1|

Here unused dates are fixed after the last bin. A saving-32 witness with $k=1$ at 572 passes the original physical observations on every pair. These checks cover one lower saving. The 33-gap assignment needs actual long paths first.

## Charging a prescribed start before search

[Prefix and disjoint-path generator](fiftynine/_jacobiforest.py) · [Matching price](fiftyeight/movement_palette.py) · [Two-ended traversal](campaign57_bothends.md)

Let $D$ be the prescribed adjacent sums and $I,E$ the interior and endpoint gaps. In every admissible family
\[
 \sum_{\rm triples} T+\sum_{e\in E}A(e)=2\sum D-\sum I,
\]
where $A(e)$ is the unique adjacent sum incident to the endpoint $e$. No two endpoints are adjacent under the LVI palettes. For every directed prefix $a,v,w$ with the first gap an endpoint and the next two interior, fix the payments $h=a+v$ and $t=a+v+w$. Require $h,v+w\in D$ and $t\notin D$. Lower bound all remaining payments by the cheapest still unused permissible values. Then test every possible next neighbor $q$ of $w$. Charge $v+w+q$, also $w+q$ as an endpoint payment if $q$ is an endpoint, remove those sums from all future lists, and repeat the lower bound. If no such $q$ exists the directed start is impossible. These tests reach the one- and two-path families as well as origins without any three-gap path. Shorter paths are outside this prefix test.

### Exactly which windows can force a cut failure?

A useful restriction holds before any branch traversal. A run $v_1,\ldots,v_m$ of total $T$ pays
\[
 2T=v_1+v_m+\sum_{k<m}(v_k+v_{k+1}).
\]
Thus a forced 285 at an endpoint can only use **12, 13 or 14 gaps**. Every internal 286 can only use **11 through 14 gaps**. The test verifies the bounds on all 1,389 palettes. To see the arithmetic, use $I+J=11-b^2$ from LVI. The largest end label is at most $11+b+I$ since each higher label passed in the sorted list costs at least one inversion. Thus ten adjacent sums and a path end can pay at most $505+J+11+b+I+33<570$. Even the two largest gaps and nine adjacent sums pay at most $65+459+J<572$. In the other direction the smallest fourteen adjacent sums cost at least 567. The two smallest nonsingleton gaps together are at least $2(11-b)+3-I$ by counting displaced singletons. This puts a fifteen-gap window beyond 286. At $b=3$ an eleven-gap 286 forces the end labels $32,33$, the ten largest adjacent sums and the full two units of slack in those sums.

The 285 and 286 windows must **overlap in gaps** if both occur, because all available gaps together sum to only 561. They belong to the same long path. If neither contains the other, removing their overlap leaves two disjoint end runs whose sums differ by one. This supplies a cheap search veto. It works before the orientation of any other path is learned. On the two new shapes below only the final long path can carry either obstruction. The whole-path 285 veto also addresses the more balanced shapes in the two- and three-path families.

### What the budgets detect, and when

The prefix test becomes a useful negative result. At $b=1,2,3$ there are respectively 240,420, 178,166 and 6,402 directed starts after the three initial distance tests. **All** survive the payment lower bound and one further neighbor, on all 1,389 degree and sum choices. Thus a test of a single end with one more reserved payment cannot give the desired exclusion. In particular these starts survive even on the palette already ruled out by the [complete traversal at index eight](campaign57_bothends.md). One must account for the joining of further paths.

For $b=3$ enumerate each three- or four-gap path with its smaller endpoint first. Take disjoint pairs, ordering the two paths only when they have different lengths and otherwise removing exchange symmetry. Reserve both entire lists of nonsingleton distances. A four-gap path, for instance, consumes not only three adjacent sums but also two triples and a four-gap sum. Reject all repeats, including collisions of the longer sums with **any** of the prescribed adjacent sums. Remove those gaps and adjacent payments from the degree problem. Exactly two endpoints remain. Every eventual forest gives one of these residual searches, which must join the remaining gaps in a single path. All its distances must avoid all previous reservations.

At each search node apply the unassigned payment bound, the [two-ended path consistency tests](campaign57_bothends.md) and then the two [center matchings](campaign58_movement.md#returning-to-the-572-degree-choices). Preserve the earlier budgets and traverse the actual distance choices. The two matching relaxations bound purchases by possible centers and always understate or equal the physical cost. Stop each new shape's descent separately on each palette at 65,000 processed nodes. Still run the root tests on every remaining residual. For the old three-three control allow one million nodes per palette.

| Shape | Disjoint pairs | Complete exclusions | Stopped in descent | Root only | Visited calls | Scalar rejections | Additional matching rejections |
|---|---:|---:|---:|---:|---:|---:|---:|
|3,3,19|115|115|0|0|381,958|463|29,371|
|3,4,18|48,699|178|9|48,512|633,521|91|56,983|
|4,4,17|223,803|1,318|9|222,476|807,485|0|51,164|

No root is rejected by either budget or by the local consistency test. The sharp difference appears **inside** the first residual paths. With two four-gap paths there are over fifty thousand matching rejections while the unassigned bound never fires in this traversal. Counts are of rejections on this tree. They do not measure additional solutions or time saved. The archive records shape, palette, offered and completed residuals, calls including stopped entries, solutions, all scalar and matching rejections, root scalar, root matching and root consistency rejections, root-only jobs and interrupted jobs respectively.

At indices 0 through 7 in order, the newly excluded counts are $18,19,24,24,21,23,20,14$ on the first new shape and $155,174,178,160,166,138,152,98$ on the other. Thus **1,384** completed exclusions add to earlier information. Index 8 contributes only controls. On the first eight palettes 44,575 and 203,616 jobs remain respectively, counting the interrupted ones. The earlier 50,000-node pilot is nested in this traversal. The first Python attempts to expand the job lists were stopped without a conclusion and replaced by direct streaming of the disjoint masks.

No 33-gap common lift or whole new shape exclusion has been found. The next comparison should group short pairs by the unpaid adjacent sums and the exposed long-path endpoints, while keeping their forbidden higher sums attached. Require a witness that two such groups permit the same two-ended purchases before transferring any exclusion. The counterpart in the [physical repair experiment](campaign59_jacobisearch.md) is that identical individual projections can hide different pairs. The failed projection at all roots here is a warning against treating a purchase bound as the continuation language.
