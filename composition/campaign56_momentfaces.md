# LVI · A sixth Hasse constraint that every five-row support test misses

[Fourth panel](campaign55_fourrow.md) · [Volume upper bound](campaign55_radialcap.md) · [Integer calculations](fiftysix/momentfaces.py) · [Witnesses and sampled frontiers](../artifacts/campaign56/momentfaces.json) · [Independent support checks](../test_composition56_momentfaces.py)

Use the strongest remaining panel. For positions $1\le j\le i$ put
$$
 R_j=\left(\binom j3,\binom j9,\binom j{26},\binom j{89},[j\text{ even}],[j\text{ odd}]\right).
$$
A signed difference of two words gives $a_j\in\{-1,0,1\}$. Bit zero is pinned. The two counts carry exactly the evaluations at $1$ and $-1$. Given a high suffix, the remaining positions must pay its negative residual. The real relaxation of this test is membership in the zonotope
$$
 Z_i=\left\{\sum_{j=1}^i a_jR_j:|a_j|\le1\right\}.
$$
Every exclusion from this larger body is a valid integer exclusion.

## A sharp need for all six rows

**For every $i\ge201$ there is an integer observation outside $Z_i$ whose projection on any five rows is inside their projected body.** It differs from an actual signed word observation by exactly one unit of the order-89 reading. The corrections on any five rows use five positions, each with a change smaller than $10^{-50}$.

Here is an explicit construction. Take $J=(31,88,89,149,201)$ and form the $6\times5$ matrix $A$ of those columns. Let $h_k=(-1)^k\det A_{\widehat k}$ using zero-based row indices. All components are nonzero and $h_3>0$. Put
$$
 a_j=\operatorname{sgn}(h^\top R_j),\qquad
 y=\sum_j a_jR_j+e_3,
$$
where $\operatorname{sgn}(0)=0$ and $e_3$ is the order-89 axis. Laplace expansion gives $h^\top A=0$, so $a_j=0$ on $J$. Every point of $Z_i$ has support value at most $\sum_j|h^\top R_j|$, attained before the increment and then exceeded by $h_3$. Even the increment alone is physically ordinary. Setting the two formerly zero coefficients at 89 and 31 to $+1,-1$ realizes that increment and preserves both counts, though it also changes lower moments.

Delete any row $k$. Solve $A_{\widehat k}t=(e_3)_{\widehat k}$ and replace the five zero coefficients on $J$ by $t$. The six denominator and numerator lists in the archive give exact witnesses. They satisfy the equations by integer multiplication, and $10^{50}\max |\mathrm{numerator}|<|\mathrm{denominator}|$ throughout. This uses only the five fixed columns, proving the result at every stated size. At $i=208$ the original counts are $7,-6$.

This construction is a sharp limit on support tests using subsets of the rows. It is also a reverse test for [information retained by an edit](campaign56_editchain.md). Any scheme relying solely on feasibility after one row is forgotten accepts this demand. It becomes impossible upon simultaneous retention. A successful five-row **integer** decoder would require more than the real witnesses here. Nor does the construction assert that this particular demand comes from an attainable high suffix.

## Exact support on two derivative rows with either count convention

For $a<b$ take the planar points $P_j=(\binom ja,\binom jb)$ in index order. They follow a convex chain. Where the horizontal increments are positive the slope on consecutive positions is $\binom{j}{b-1}/\binom{j}{a-1}$, nondecreasing. All zero horizontal increments also have zero vertical increment. Restricting to either parity preserves convexity.

Fix one parity of size $d$ and require signed count $t$. Start with every sign negative. The remaining allocation has mass $s=d+t$ and capacity two per point. Double every point to make unit capacities. For a real slope $q$, minimizing vertical coordinate minus $q$ times horizontal coordinate means selecting the $s$ cheapest entries. Their values first decrease and then increase. Thus **one contiguous window** of length $s$ attains the minimum, even with repeated points and ties. Sliding this window gives the lower boundary. Its steps from position $j$ are $P_{j+s}-P_j$ in the doubled list, with nondecreasing slopes by convexity. Discard zero steps. With no count constraint the steps from the all-negative origin are simply $2P_j$ for nonzero points. If only the total signed count is known, apply the window to the complete list instead.

For two prescribed counts add the starting points and merge the two lists of edge slopes in sorted order. This takes linear time and integer comparisons. It gives the lower boundary of the Minkowski sum, since each supporting functional is minimized separately on the summands. Binary search at the requested horizontal coordinate and cross multiply. Negating the observation and the counts checks the upper boundary. This decides the real two-moment projection exactly.

### A controlled shift of one count unit

On positions 1 through 208 take $a_j=+1$ on $2,\ldots,25$ and $129,\ldots,208$ and $-1$ elsewhere. The two counts vanish. Retain all four moments and change the demand to counts $(1,-1)$. The total remains zero. Each of the six moment pairs passes even with that total known. With separate counts **only the pair $(26,89)$ fails**. Hence even separate counts with every other pair, including all single moments, are insufficient.

For a direct proof of failure take a slope strictly between $\binom j{89}/\binom j{26}$ at $j=128,129$. The linear form $\binom j{89}-q\binom j{26}$ vanishes on the first 25 positions, is negative through 128 thereafter and is positive above it. The recorded moments maximize this form exactly. Thus every sign from 26 on is forced even in the continuous relaxation. The twelve remaining even positions already have sign $+1$. The extra even count is impossible. The other five passes follow from the exact window test.

## Returning to the five leading indices

Rebuild every LV surviving branch through **fourteen additional signed positions** from each of the five leading indices. These are endpoint tests at the resulting cut. The old guard uses all four absolute row bounds and the three adjacent shifts at each of the original offsets $0,2,6$ after each step. The first step also passes before branching on the LV root. Test all six exact planar projections at the cut.

| Highest position | LV survivors | Pair test | Plus total count | Plus both counts |
|---:|---:|---:|---:|---:|
| 220 | 491 | 452 | 452 | 452 |
| 221 | 496 | 478 | 478 | 478 |
| 222 | 588 | 535 | 535 | 535 |
| 223 | 609 | 562 | 562 | 562 |
| 224 | 658 | 608 | 608 | 608 |

The stronger geometry removes 207 of 2,842 reachable suffixes. At this cut the separate counts remove **no further suffixes**, despite the strict synthetic examples. Archive signs after the highest $+1$ run downward. Each first rejection gives its four sums and counts, then failed pairs by row index and orientation. These checks cover one cut of each tree. They do not replay entire exclusions or give a new bound on $N_4$. The previous certified interval remains 225–623. The fixed six-row normal suggests testing selected large integral facets jointly with the high-order guard at deeper cuts.
