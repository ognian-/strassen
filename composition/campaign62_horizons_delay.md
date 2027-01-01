# The exact deadline beyond four-column packing

> **Proof update in LXIII, 1 January 2027.** The [revised variation argument](campaign63_horizons_delay.md#three-menus-at-every-later-delay) repairs the use of balanced prefix columns in the earlier bound. The four-menu prices here stand.

[Predictions](campaign62_horizons_predictions.md) · [LXI lower bound](campaign61_horizons_delay.md) · [Constructor](sixtytwo/horizons_delay.py) · [Tests](../artifacts/campaign62/horizons_delay.json)

## Four menus, two chart bits, every delay

Four groups have four words each. Across groups the prefix alone must have distance $d$, within a group the entire word must have distance $d$. Test all pairs, including different chart choices in different groups. Let $d\ge7$, $N=\lceil3d/2\rceil$, $h\ge0$, with prefix length $N+h$. The least extra length is

\[
 s=\max(0,N-4h)+[d\bmod8\in\{5,6\},\ h=\lfloor N/4\rfloor].
\]

This also prices the reversed deadline on this square population, since relabelling exchanges the two indices. At $d=11,12,13,14$, delay four costs $1,2,4,5$. Delay five costs $0,0,1,2$. On the last two, the balanced-column lower bound first misses by one beyond its earlier range.

Here are the facts used from the variation argument. Summing distances over triples of representatives leaves at most $h$ monochrome positions per triple. Writing $p_i$ for the fraction of ones in group $i$, summed within-group variation $\sum4p_i(1-p_i)$ at a column is at most four times the expected number of monochrome triples. Thus prefix variation across groups is at most $16h$, proving $s\ge N-4h$. At equality each group has exactly $4h$ varying prefix positions, with two values of each sign on every such column. Every cross distance is independent of the two representatives. Consequently each of the three balanced chart partitions has even multiplicity in that group's prefix. Its signed indicator is a scaled difference of sums of chart rows and must be orthogonal to any row of any other group. No partition can occur more than $N-d$ times since some pair agrees on it. In fact their **total** multiplicities, prefix plus suffix, must be $m,u,u$ in some order, $m=\lfloor d/2\rfloor,u=\lceil d/2\rceil$, by the cap and their sum $N$. At $d=8t+5$ or $8t+6$ these permit at most $12t+6$ even prefix occurrences, two short of $4(3t+2)$. This proves the exceptional lower bounds.

**The new construction.** In eight columns indexed by four pairs take

\[
 C=\begin{pmatrix}
 0&1&1&1\\-1&0&1&-1\\-1&-1&0&1\\-1&1&-1&0
 \end{pmatrix}.
\]
In group $i$ use a balanced sign $a$ and a second independent one $b$ on its four charts. In pair $i$ give the two readings $(a,-a)$. In each other pair $j$ repeat $C_{ij}b$ twice. Two different groups have dot product zero on their two diagonal pairs. The other two contributions cancel since $CC^t=3I$. This costs two units of delay, giving cross distance four and allocating **two and six** columns of chart variation, in place of four and four. Two such blocks allocate $(4,6,6)$ using a common first chart partition and distinct second ones. This is how signed frame information improves a binary distance problem. Dropping the signs on the off-diagonal entries changes the dot product on the last two common pairs from zero to $\pm4$.

* For $h\le\lfloor m/4\rfloor+2\lfloor u/4\rfloor$ use the earlier four-column blocks. Each multiplies one chosen chart sign by the group's Walsh row. Every cross distance gains two. Allocate blocks within capacities $(m,u,u)$.
* Between that range and $\lfloor N/4\rfloor$ the only further cases with $d=8t+r$ have $r\in\{3,4,5,6\}$ and $h=3t+1$ or $3t+2$. Here $t\ge1$. At $3t+1$ allocate $(4t,4t+2,4t+2)$ via the two new blocks and $t-1$ ordinary blocks for each chart type. At $3t+2$ only $r=5,6$ occur. Add one ordinary block on the first chart type.
* Fill the remaining prefix with a plain four-group code of distance $d-2h$, with the three balanced cuts at multiplicities $\lfloor(d-2h)/2\rfloor,\lceil(d-2h)/2\rceil,\lceil(d-2h)/2\rceil$. Complete chart capacities $(m,u,u)$ in the suffix except at $3t+2$, where the total chart allocations are $(4t+4,4t+3,4t+2+[r=6])$. Their two smallest sum to $d$. For $h>\lfloor N/4\rfloor$ the [earlier ordinary 16-word construction](sixtyone/horizons_prices.py) fits wholly in the prefix. Its length for $d\ge7$ is $\lceil(15d+7[d\text{ odd}])/8\rceil\le N+\lfloor N/4\rfloor+1$.

The implementation checks all 120 word pairs at every delay through that first unrestricted deadline for $7\le d\le31$. A test with the chart required before the menu uses the transposed labelling. The three-menu problem has different capacities.

## Physical lags can disappear before inversion

Keep [the signed interval experiment](campaign61_horizons_cyclic.md) including the terminal and length zero. This argument uses physical offsets, before any Fourier transform. Let $n$ be even. In the prefix signs $a_i$, $a_{i+n}=\pm a_i$, a lag measurement on even lengths $j,k$ sums products on $0,j,t,t+k$ over translations. Reducing or reversing any offset by a whole period costs only the disclosed terminal sign. Thus any pairing of like-parity offsets, in either direction and either order of the pairs, supplies the same fourth correlation after the known sign correction. A repeated offset reduces to an even two-point correlation or a constant. Use a zero-length second interval at any retained lag.

For **all four distinct offsets of one parity**, retain the nonzero even lags divisible by $2q$, with $q\in\{1,2,3\}$ dividing $n/2$. Two offsets coincide modulo $2q$ by pigeonhole. These can be the two starting points. More generally one needs a graph on one parity with no four-clique of omitted distances. For **two offsets of each parity** the two starts must have opposite parity. Keep all odd lags except one pair $\pm t$ with $4t\ne0\bmod n$. If all four cross differences were $\pm t$, two distinct opposite-parity points would have the same two neighbors at distances $\pm t$. That forces $4t=0$. The self-opposite lag can itself be removed when odd, since it supplies just one neighbor. This argument also allows dropping one orientation of each retained opposite pair by swapping the two measured intervals. At any even length $n>4$ one can take $t=1$.

Hence the full [positive](campaign61_horizons_positive.md) and [negative](campaign61_horizons_dyadic.md) inverses, including sparse frequency orbits and the reduction to smaller periods, survive removal of lag zero, every even lag congruent to two modulo four, and $\pm1$ at every dyadic length from eight. At **30** the even survivors can be just $6,12,18,24$. This recovers the full data before applying the [odd half-period result](campaign60_horizons_cyclic.md). The archive checks all four-point configurations up to translation at 8,16,32,30. Both sectors still use their original terminal.

The elementary relabelling has a real limit. Dropping two distinct odd pairs $\pm u,\pm v$ with $u+v,u-v$ both nonzero leaves the rectangle with even positions $0,u+v$ and odd positions $u,v$ out of reach by this rule. This only defeats re-pairing. In the opposite direction the [four paid triples](campaign61_horizons_cyclic.md#the-labels-can-disappear-entirely-with-unknown-gain) on the 34 actual ties use lag sets $\{1,10,11\},\{1,4,5\},\{3,4,13\},\{9,10,13\}$. All 544 nuisance comparisons pass on each after doubling and taking a primitive sorted triple. Every **single directed lag** deletion leaves at least two of these designs available. Deleting the opposite pair $\pm1$ disables all four designs. The instrument in this second comparison records ordered signed octonion products, so a change of pairing of prefix signs does not furnish another purchase for it.

The [224 excluded placements and 96-change condition](campaign61_horizons_cyclic.md#joint-ownership-of-visible-sites) use different prices and the respective 288- and 625-site chronology. No name reassignment follows from deleting a lag.
