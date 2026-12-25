# Campaign LIV · Which short rows must the receiver find?

[Design](fiftyfour/prospective.md#packing--specify-the-two-permutations-before-computing-pair-costs) · [LIII comparison](campaign53_decisions.md#one-short-row-and-the-price-of-naming-it) · [Physical bills](../artifacts/campaign54/packing.json) · [Tests](../test_composition54_packing.py)

Keep the same 456 held records, wraps, inspection budgets $nt$, internal sort and fallback. Expose every unordered pair of unavailable second candidates once in each pool. Pool and scenario names are private. At decision time the only new observation is a message or the result of reading a row length. Service orders are permutations. The restriction to one installed permutation per leaf matters. [Literal execution](fiftyfour/_pack.py) charges a partial last inspection and skips a sort that would consume the balance. The five entries of a ledger are setup, complete inspection, partial inspection, fallback and successful service.

All intact schedules agree as functions of the remaining budget except record 372. That exception and the two short rows determine each permutation's bill through at most three positions. Group by these exact functions, sum all the contributions **before** choosing the order, then replay each winner literally. All $9!$ orders are retained at size nine. The [single-loss control](fiftyfour/packing.py) recovers the 20 old common, single-bit, informed, oracle and optimized prefix bills.

## Paying both ends of a question

Use $s=\lceil\log_2(n!)\rceil$. An installed leaf costs $1+s$. A sender knows the separation, either $j-i$ on the line for $i<j$ or $\min(j-i,n-j+i)$ on the circle. An internal node splits its remaining $r$ classes arbitrarily for $r$ setup bits including its flag. The other format lets the receiver read any row length, charging $1+\lceil\log_2 n\rceil$ setup bits to choose a row at that node. Each visit costs one bit or one read. Either can stop early. Training, table lookups and permutation indexing have no additional price. [Recursion](fiftyfour/_packtrees.py) tries every split or test, combines both subtrees and keeps the lower envelope of service plus setup against running price. At a tie it prefers less traffic. A discarded subtree cannot improve the parent at any nonnegative price by additivity.

| $n,t$ | One leaf | Line prefix | Cycle prefix | Read and stop | Read to identify both | Public pair with table | Fixed-length pair with table |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 5,2 | 14,236 | 14,236 | 14,236 | 14,236 | 16,210 | 12,944 | 16,624 |
| 5,5 | 29,256 | 29,058 | 29,256 | 28,692 | 29,174 | 25,908 | 29,588 |
| 7,5 | 58,418 | 57,999 | 58,418 | 56,452 | 57,173 | 50,142 | 57,072 |
| 9,5 | 89,786 | 89,786 | 89,786 | 87,778 | 93,064 | 81,072 | 92,088 |

The last two columns install $s$ bits per pair, with no tree flags. At $(9,5)$ a receiver spends 4,335 reads, 95 setup and 83,348 service, with peak three tests. At price $1009/612$ per read the single leaf takes over. Moving the short rows stably to the end saves table space but takes 12,852 adjacent swaps plus 80,398 service even with both locations public. At unit price, line disclosure buys a split in three regimes, cyclic disclosure in zero and adaptive reads in eight.

## An exact price for separation alone

Set service aside. Given a uniformly hidden pair among $n$ positions, how many single-position length reads suffice to learn a specified edge color? Price the **sum** across pairs and the worst depth separately. After negative answers the remaining pairs form the clique on some $U$ of size $r$. Stop on a monochrome clique. Query $x$ otherwise. On a hit, each further useful query either identifies the partner or excludes just that one partner. The best final unqueried set is a largest same-color class of the star at $x$, of size $d$. It saves reads on every partner still possible at stopping. The optimal recurrence adds

$$
\binom r2+\sum_{j=d+1}^{r-1} j=r(r-1)-\binom{d+1}2
$$

to the negative child's total on $U\setminus\{x\}$. This works for arbitrary colors. For distinct pairs, summing with $d=1$ gives $P=n(n^2-4)/3$. Peak is $n-1$ for $n\ge3$. At $n=2$ all questions cost zero.

For either gap, $d\le2$. Each step with $d=2$ saves two reads. In reverse it inserts the midpoint of two distinct retained names, taking congruences on a circle. Put $I=P-2(n-2)$. A single failed midpoint forces peak $n-1$ by the hit branch. Pure midpoints give $n-2$ except when no test is necessary.

* **Line.** The minimum is $I$ if $n-1$ is a power of two and $I+2$ otherwise. The last two names must be the extremes for pure bisection. Every odd divisor of their span persists and prevents filling the line. Conversely ordinary bisection fills every dyadic span. One extra seed 1 suffices for arbitrary span. Given $0,\ldots,j$ and the next known name $k>j+1$, bisect $j,k$ if possible and $j-1,k$ otherwise. The next gap shrinks. The corresponding peak $n-2$ or $n-1$ is also least possible.
* **Circle.** For $n\ge4$ pure midpoints from a pair always suffice. Start from $0,2$, insert 1, then $1+\lfloor n/2\rfloor$ using $0,1$ for odd $n$ or $0,2$ for even. Fill the intervening line. Insert $n-1$ from two distinct known positions summing to $n-2$ and fill the remainder. Unless $3\mid n$ there is no monochrome triangle, giving minimum $I$ and peak $n-2$.
* **Equilateral ending.** At $n=3k$ one may stop on a rotated $0,k,2k$. Each vertex has at most two neighbors of a given color so no larger ending is possible. This saves three more reads. For dyadic $k$ fill the three arcs by bisection. Otherwise the odd divisor obstruction applies modulo $n$ too. Adding 1 suffices by filling $[0,2k]$ then $[1,n]$ with $n$ identified with 0. Thus the optimum is $I-3$ or $I-1$ respectively. For nondyadic $k$ it has peak $n-1$. Insisting on the least peak $n-2$ forces the pair ending and costs $I$. At $n=3$ cyclic separation is constant.

The first total versus peak conflict is $n=9$. The circle takes 216 reads at peak eight or 217 at peak seven. The line takes 217 and identifying the pair takes 231. [Subset recurrence through 14 and literal constructions through 130](../artifacts/campaign54/midpoints.json) agree with the formulas. An independent test branches on *both* answers without using the star argument through nine.

## Serving the pair without naming it

Take a different target, the **service bill** with both positions publicly known but pool identity private. [Every minimizer mask](../artifacts/campaign54/ordercodes.json) is computed over actual schedules. In 18 regimes each useful permutation attains the individual minima for just one pair. At $(7,2)$ and $(9,2)$ the nonempty masks are exactly all triangles through $c=372\bmod n$. This classification concerns this stock.

Each edge avoiding $c$ forces one leaf of its own. There are $\binom{n-1}2$ such leaves. Assign the other $n-1$ spokes by putting two on each edge of a perfect matching of the outer vertices. Take an optimal binary prefix tree on these weights, three on matching edges and one elsewhere. This is sharp even if extra leaves are allowed. Each leaf holds at most three pairs and there are at most $n-1$ assignments beyond one per required leaf. The proposed descending weights therefore majorize every feasible list padded with zeros. Putting larger weights at shorter depths minimizes the weighted sum for each tree. Suppressing unused leaves can only help. Huffman merging realizes the optimum. The sum of internal membership costs is exactly the same external path length for one complete pass over the pair labels. Thus this solution also minimizes the combined sender prefix and installation bill.

For a receiver scan, after a first hit at most two partners may remain together and a final unresolved clique has at most three names. Keep the center until the end of the negative path. For each hit on an outer vertex leave the center and one other outer vertex untested. This attains $I-3$ and the minimum leaf count. [Direct search](fiftyfour/ordercodes.py) also checks these totals.

| Size at $t=2$ | Required leaves | Prefix bits per pool for pair / service | Reads per pool for pair / service | All-in service by prefix / scans |
| --- | ---: | ---: | ---: | ---: |
| 7 | 15 | 94 / 79 | 105 / 92 | 33,187 / 34,022 |
| 9 | 28 | 188 / 168 | 231 / 214 | 53,360 / 55,673 |

Both exact service commitments are too expensive at unit traffic prices. This provides a concrete distinction for the [common search question](campaign54_hall.md) between an observation, an optimal decision and a financially justified decision.

## The private pool and the reserved transfers

A different pair of exceptions remains on comparing the fully informed pair with the oracle that knows the pool. At $(5,2)$ an extra 18 service units can be saved, at $(9,2)$ an extra 22. Require one pool label shared across all loss pairs. [Exact intersections](../artifacts/campaign54/pooltags.json) need two and three labels respectively. Disjoint optimal-order sets on even one loss pair force different labels. A conflict edge at five and a triangle at nine supply lower bounds. The installed orders for each label attain the oracle. Even if every pool could be marked independently, the smallest number of exceptions to a default label is two or three. For five these are pools 5 and 74 or 74 and 88, for nine exactly 2, 41 and 49 (zero based). To certify this, enumerate all inclusion-minimal empty intersections of optimal-order sets after grouping identical cost functions. Test that deleting fewer pools can never destroy all of them. At size five on loss pair $(0,2)$ pools 0, 5 and 74 have nonempty pair intersections but empty triple intersection. A fixed length label sent at every visit would exceed either saving even before charging its table.

[Two held seeds](../artifacts/campaign54/poolorders.json) use the announced reordering controls. Reordering whole pools preserves the multiset and all bills. For a common column permutation the [transport check](fiftyfour/poolorders.py) verifies the full price matrix under the induced permutation of both rows and columns. A numerically recomputed linear gap nevertheless changes the free optimal bill on 32 of 40 comparisons and the cyclic gap on 24. Independent within-pool shuffles change the common optimum in 32 of 40 and the informed pair optimum in two. Identity versus reverse switches strictly in 24 of 40 in each family.

The prediction that a frozen purchase could lose to a common order depends on which order is meant. **No** frozen paid rule loses against the frozen common rule. Among the 16 previously profitable scan transfers per family, nine lose against the refitted common rule under common relabelling and eight under independent shuffles. With refitting, a scan wins strictly in 16 of 40 per family. At $(9,5)$ for seed 54108 and independent shuffles, the old scan pays 93,083, the new common order 95,149 and the new scan 91,510. These are new alignments of existing observations. Extrapolation to new candidate records remains open.

Next test whether transmitting one coarse class before a receiver scan strictly improves on either pure rule after charging the shared decision table. Keep the two small oracle gaps separate from the cost of disclosing the pair.
