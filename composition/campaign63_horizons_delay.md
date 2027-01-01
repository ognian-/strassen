# LXIII · A revised menu price and the effect of deleting a rectangle

[Predictions](campaign63_horizons_predictions.md) · [Earlier lower bounds](campaign61_horizons_delay.md) · [Code](sixtythree/horizons_menu.py) · [All prices and words through 32](../artifacts/campaign63/horizons_menu.json)

## Three menus at every later delay

> **Correction in LXIV, 1 January 2027.** The odd-distance exclusion at $R=1$ below counts some distance twice. A cross pair of equal full weight parity can get its extra disagreement in the suffix itself. The [balanced-cut construction](campaign64_horizons_delay.md#one-suffix-bit-can-suffice) realizes one suffix bit at distance nine, prefix seventeen, and at every subsequent increment of six. In the displayed formula replace $[R=1]$ by $[R=1,\ d\text{ even}]$ on the stated range. The even-distance exclusion, including the distance-ten correction, is unchanged.

Keep three indices with four chart values each, requiring binary distance at least $d$ between indices by the prefix deadline and within each index over the full word. Write $N=\lceil3d/2\rceil$, $m=\lfloor d/2\rfloor$, $h$ for delay after $N$ and $R=d+[d\text{ odd}]-3h$. For $d\ge7$ the **exact shortest suffix** is
\[
 \max(0,R) + [R=1] + [h=0,\ d\equiv2\pmod4] + [h=1,\ d\in\{8,12\}] .
\]

This corrects the former three-menu parity surcharge. For instance at **ten and delay two** the suffix is four. The old formula gave five. A distance-six code of length eleven on all twelve rows costs two units of delay and no suffix. Append the distance-four earliest three-menu construction, adding six prefix and four suffix coordinates. The error in [the earlier equality argument](campaign61_horizons_delay.md#lower-bounds-by-variation) was assuming that every varying prefix column must split each group two against two. Four singleton cuts, isolating each chart once, contribute three units of total variation within that group, and give every pair two disagreements. Equal pair distances permit this. The effect survives to every later delay through concatenation.

### Lower bounds and the last single bit

Use the [variation bound](campaign61_horizons_delay.md#lower-bounds-by-variation) without that equality assumption. For three uniform independent representatives, the expected number of monochrome prefix columns is at most $h$. In a column with fractions of ones $p_i$ in each group and monochrome probability $P$, total variation is
\[
  \sum_i4p_i(1-p_i)=1+8P-4(\textstyle\sum_i p_i-3/2)^2.
\]
The sum of the six within-group distances divided by four is at least $N$ per group by weight parity. Thus the prefix contributes at most $N+9h$ over all three, and a suffix of length $s$ at most $3s$. This gives $s\ge R$. At the earliest date the [original proof](campaign61_horizons_cyclic.md#the-earliest-menu-deadline) remains valid. With no monochrome column at most one group varies at each position. To achieve equality for even $d$ every group needs exactly $m$ varying positions, all its splits there balanced, and all cross distances are $d$. Common weight against a fixed other representative on those $m$ positions forces $m$ even.

For $R=1$ a suffix of length one always fails.

* At even distance equality would give all cross prefix distances and all internal full distances equal to $d$, and every suffix column balanced in each group. Since every pair of prefix rows from different groups has even distance, all prefix rows have the same weight parity. A balanced suffix of length one violates this on some internal pair.
* At odd distance $d=2m+1$ we have $3h=2m+1$ and prefix length $n$ with $3n=11m+7$. Sum over the 66 pairs on the prefix. Cross distances are at least $d$, and within each group one suffix column can remove at most four units. At least 30 full pairs have equal weight parity, requiring an extra unit. Hence $36n\ge66d-12+30=36n$. Every equality is forced, including a six-six split by full weight parity and a balanced suffix within each group. Every cross pair differing on that suffix must have full distance $d+1$, hence equal full weight parity. These cross pairs connect the twelve vertices because all three groups carry both suffix values. Contradiction.

This also repairs the reliance on balanced prefix columns in [the later four-menu proof](campaign62_horizons_delay.md#four-menus-two-chart-bits-every-delay) for $d\ge7$. Its exceptional lower bounds are at $8t+5$ with suffix zero, already excluded by the ordinary sixteen-row length $\lceil(15d+7)/8\rceil$, and $8t+6$ with suffix one. In the latter case the same even-distance parity argument applies using the four-group variation bound. The original signed constructions still attain both prices.

### Why just two distances pay extra at delay one above six

At $d=2m$, equality at $h=1$ forces every cross distance $2m$ and the six internal full distances in each group $2m$. Every triple of representatives must be monochrome exactly once. Every prefix column has six ones, every suffix column two ones per group. Up to complement, write a prefix column by its three four-bit masks. If no triple is monochrome, its populations are $0,2,4$ in some order. Call these columns ordinary. Every other column covers 4, 12 or 16 of the 64 triples, according as its populations up to order and complement are $(0,3,3),(1,2,3),(2,2,2)$. Their monochrome sets must partition the 64 triples.

Enumerate these partitions, putting a 12-set first if present, otherwise a 16-set if present, otherwise a 4-set. At that first step use transitivity under the three group permutations and independent chart permutations within groups. Thereafter take the least uncovered triple and try every allowed set containing it and disjoint from all previous sets. For each of the 390 columns with nonempty coverage the covered set determines the column up to complement, checked by direct insertion.

Here is the test for completion. In each group the number of singleton cuts isolating a chart is a common $p$ on the four charts, by subtracting distances of opposite pairs. Each of the three balanced partitions must then occur $m-p$ times in total there. In the chosen columns let their counts be $b_t$, $t=3,5,6$. Compare group $i$ to the next cyclic group. For each chart $y$ put
\[
  e_y=\sum_{a,z}(4-2|z|)a_y,
\]
summing the two masks on those groups and writing $|z|$ for the number of its ones. This is the sum of distances to the next group up to a constant independent of $y$. For each partition $t$, an ordinary varying column on that type contributes $\pm8$ to $\sum_y(-1)^{t_y} e_y$, and all other ordinary columns contribute zero. Thus at least the absolute value of this sum divided by eight must be used, with the indicated orientation. The quotient must be integral and any further columns of that type come in opposite pairs. The required total balanced prefix count is $m+3-3p$. Apply the per-type capacities $m-p$. Extra opposite pairs can fill the deficit greedily because they all cost two and have independent capacities. This gives necessary tests and the script verifies every returned word by all 66 distances.

| First set size | Partitions | Successful at $m=3,4,6$ | Successful at 8 |
|---:|---:|---:|---:|
|12|69|0 each|27|
|16|24|0 each|12|
|4|15|0 each|0|

Thus even the earlier distance-six special failure survives this correction. The distance-six four-menu case below the present theorem is not needed here.

### Attainment using two changes of scale

All concatenations concatenate prefix to prefix and suffix to suffix. The following two increments, both at even distance, preserve the formula for $R$ by addition.

1. $(d,h,s)=(6,2,0)$ uses the twelve rows of the earlier [order-twelve signed array](sixtyone/horizons_prices.py) after deleting its constant column. Every distance is six.
2. $(4,0,4)$ uses the earliest construction, giving two varying positions to each group in the prefix.

If $R\le0$ the ordinary twelve-row code there fits in the prefix by its length $\lceil(11d+5[d\text{ odd}])/6\rceil$. At $h=0$ use the earlier three-menu construction. For positive $R$ remove increments of the first kind as follows.

* At odd distance reduce to $h=0$ or 1. The residual distance is positive. At one unit of delay the [earlier constructions](campaign61_horizons_delay.md#matching-constructions) at five and above suffice. The residual case $d=3$ needs two suffix bits, with literal words in the replay. At $d=1,h=0$ use two prefix and two suffix bits.
* At even distance and $h=1$, the old construction gives $R$ if $m$ is odd from five up, and $R+1$ at $m=4,6$. From even $m=8$ up use the new signed seed just constructed at 8 and copies of the second increment.
* At positive even delay with even $d$, if $4\mid R$ reduce to delay zero. Otherwise reduce to delay two, starting at $(8,2,2)$ and adding copies of $(4,0,4)$. At odd delay at least three, $R=1,3$ reduce to $(10,3,2)$ and $(12,3,3)$ respectively. For $R\equiv1\pmod4$ from five up start at $(14,3,5)$ and add $(4,0,4)$. For $R\equiv3\pmod4$ from seven up reduce to delay one with odd $m\ge5$.

For the seeds at 8, 10 and 14 use one four-column Walsh block per unit of delay with a different balanced chart partition each time. These give cross distance two apiece. The remaining earliest prefix has distance $d-2h$. On each group supply its $m-h$ variable places by opposite pairs of chart columns where possible, using available capacity by type. At 8 the combined prefix multiplicities per group are $(4,4,2)$, at 10 they are $(6,4,4)$ and at 14 they are $(6,6,4)$. Complete to $(4,4,4),(6,5,5),(7,7,7)$ respectively.

At $(12,3,3)$, number groups consecutively and charts inside them. Use the twelve bits, least significant first, of each of these 21 integers as the prefix columns.
\[
119,187,221,238,287,497,559,754,1103,1268,1799,1904,
828,963,972,1641,1686,1689,1370,1445,1450.
\]
The prefix distances are ten within groups and twelve between. Append the three distinct balanced partitions within each group. The search for this seed used simultaneous square symmetries of the chart positions and cyclic rotation of the groups. Only its explicit distance table is needed.

## Two entire odd pairs can be absent, even with a genuine rectangle

[Physical lag checks](sixtythree/horizons_lags.py) · [Both terminal sectors](../artifacts/campaign63/horizons_lags.json) · [Re-pairing before Fourier inversion](campaign62_horizons_delay.md#physical-lags-can-disappear-before-inversion)

Take dyadic $n\ge16$ and remove two pairs of odd lags $D=\{\pm u,\pm v\}$, all distinct, **with no two antipodal**. Simultaneously remove lag zero and all even lags equal to two modulo four. At $n=30$ remove any two distinct odd pairs of size two and keep just $6,12,18,24$ among even lags. The full signed interval readings are still determined, including at a sparse spectrum. No spectral division is necessary for the new step.

As before let $a_{i+n}=\epsilon a_i$ be the prefix signs and write $M_j(i)=a_i a_{i+j}$. With both lengths even the fourth correlation is
\[
 C(j,k,t)=\sum_{i\bmod n} M_j(i) M_k(i+t).
\]
Lengths zero recover both marginal sums. Each $M$ is periodic in $i$ even for $\epsilon=-1$. Hence
\[
                \sum_{t\bmod n} C(j,k,t)=(\sum_i M_j(i))(\sum_i M_k(i)).
\]
Four offsets all of one parity and all repeated-offset cases are supplied by the [earlier argument](campaign62_horizons_delay.md#physical-lags-can-disappear-before-inversion). Otherwise, for even positions $0,j$ and odd $t,t+k$, re-pairing supplies the answer unless both $t,t+k$ lie in
$L_j=D\cap(D+j)$. The rectangle given by $j=u+v$, $t=u$, $k=v-u$ really is missed.

For nonzero even $j$, the directed differences $x\to x+j$ in $D$ form paths. A cycle of length two or four contains antipodes. At 30 only length three also needs attention. A full coset of order three in a symmetric set of size four would equal its negative and contain a self-opposite point. This is excluded. Thus $|L_j|\le3$. At size two at most one $t$ works for any nonzero even $k$, since the two points cannot be antipodes. At size three $D$ must be a four-term progression starting at $a$ with step $j$. Reversal under negation gives $2a+3j=0$ modulo $n$. Two choices of $t$ can occur only for $k=\pm j$. In the order-five case at 30 the differences $2j$ and $-2j$ are still distinct.

Reverse the second interval if necessary to take $k=j$ at the known sign cost. The two missing terms are at $a+j$ and $a+2j$, opposite lags. An autocorrelation is even. Therefore the difference between the product of the marginal sums and all known terms gives either the unique missing value or twice that value. This restores the full table, so the positive, negative and shorter-period inverse tests apply unchanged. It answers a question left by the rectangle obstruction. The operation required here is summation over **all translates** after applying incidence to the columns.

At eight the two lost odd pairs remove every odd lag. Rotate just the odd subsequence of the prefix signs by two with the prescribed terminal twist. This preserves all even-lag readings because the even and odd summands never mix. For both terminals the replay supplies examples inequivalent under shift and common sign of the recovered word. Antipodal omissions above eight remain outside the argument. In the separate [unknown-gain purchase](campaign61_horizons_cyclic.md#the-labels-can-disappear-entirely-with-unknown-gain) removing $\pm1$ already disables the four installed signed triples. The 544 physical comparisons are rechecked. This does not change the [224 exclusions or the 38 to 42 cost interval](campaign61_horizons_cyclic.md#joint-ownership-of-visible-sites) under their independent chronology.
