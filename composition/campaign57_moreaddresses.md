# When an extra lower marginal buys less than a mixed count

[Predictions](fiftyseven/address.md) · [Earlier placements](campaign56_siteaddress.md) · [Bridge test](campaign56_splitdegree.md) · [Geometry](fiftyseven/moreaddresses.py) · [Profiles](../artifacts/campaign57/moreaddresses.json) · [Integer reduction](fiftyseven/_address.py) · [Selected layers](fiftyseven/readlayers.py) · [Readings](../artifacts/campaign57/readlayers.json) · [Tests](../test_composition57_address.py)

At twelve sites the remaining quotient has 49 nonunit factors. It takes exactly **52** additional individual lower marginal readings to recover the full table integrally. A sum of two readings can carry information at two primes which no single lower face can supply on its own.

On $n=2m$ sites keep one count per occupied $m$-set. A lower marginal at $S$ sums all counts on supersets of $S$. Supply the $(m-1)$-marginals and all bins classified by sum of indices and sum of address increments. The scales below separate these sums. Integral recovery here requires an integer linear left inverse on these observations.

## Choosing an address before looking at labels

With independent increments use the first failing partial-diagram degree on the unmoved set, descending from its greatest possible number of arcs, as in LVI. At ten sites all 45 choices moving two sites already fail at degree four, by 4–7 dimensions. At twelve all 495 choices moving four fail there as well, by 2–7. The first successes pass every required degree integrally. There are 20 of the 120 triples at ten and 320 of the 792 quintuples at twelve. Choose the lexicographically first of each. The archive removes each chosen address in turn and records the returning obstruction.

| Sites moved | Weights | Number of bins | Primitive defect | Raw nonunit factors | Extra individual readings |
|---|---|---:|---|---|---:|
|0,3,4|1,2,4|128|0|13 twos|13|
|0,3,4|1,2,3|118|0|16 twos|16|
|0,1,2,5,6|1,2,4,8,16|484|0|46 twos and 3 sixes|52|
|0,1,2,5,6|1,2,4,8,15|484|0|46 twos and 3 sixes|52|

A collision between the last increment and all the earlier ones together leaves a primitive unit at both sizes. At twelve it costs **no** bins. At ten the tie still works on 15 of the 20 triples. The four weaker patterns 111, 112, 113 and 122 never give primitive recovery on those triples. On the residue-restricted table every one of the six patterns gives integral recovery on all twenty. Both larger prescriptions work on that restricted table too.

## A price forced by disjoint degrees

The primitive basis tests variations with the lower marginals fixed. For clarity, if one supplies **every** lower marginal, primitive recovery and full-table recovery are integrally equivalent. Here is a direct proof. On a $k$-slice of $n$ positions numbered from **one**, take incidence rows for subsets $s_1<\cdots<s_j$ with $s_i\ge2i$ and $0\le j\le\min(k,n-k)$. These form an integer basis. For $k\le n/2$ split on the final position in both the row and column labels. Rows using it vanish on columns omitting it. The two diagonal blocks are the bases on the smaller slices by induction. At equality $n=2k$ no size-$k$ row can omit the last position. For $k>n/2$ complement the columns. Inclusion and exclusion on each row is unit triangular since all its subsets are again permitted. This proves the assertion, starting with the empty slice.

On the middle slice the last rows are the right endpoints of noncrossing matchings. Pair each closer to the latest available opener. In the signed matching columns, rows of degree below $m$ vanish by cancellation on an untouched pair. On degree $m$ the restricted matrix is triangular up to ordering by sum, with unit diagonal, because replacing a closer by its opener strictly decreases that sum. Thus the new coefficient rows fill the quotient by all lower rows precisely when their matching matrix has an integral left inverse.

In contrast, with only the next layer supplied, for a lower $j$-set $S$,
\[
 \sum_{\substack{R\supseteq S\\ |R|=m-1}} D_R=(m-j)D_S.
\]
Only primes dividing $m-j$ can benefit from adding $D_S$. The empty-set row is the total, already known. At twelve sites the binary deficit is 49, the ternary deficit three. Positive degrees $1,\ldots,4$ helping the first are 2 and 4, those helping the second consist of 3 alone. Therefore at least **49+3** individual readings are necessary. The panel buys 49 four-sets then three triples. The exact integer reduction verifies all the purchases together. If mixed sums are permitted, pair each of the three triples with a different four-set and take their sum in place of both. The new basis remains complete at two and three by the identity. No other prime had a deficit. This gives exactly **49** mixed readings. At ten, triples alone realize each displayed price. In both sizes the more demanding tied design provides a common optimal supplementary list since the independent bins refine its bins.

For each raw computation a representative in each bin contributes a unit. Subtract its marginal column from the rest. Apply sparse unit pivots to this residual. Uncontrolled coefficient growth stalled the first general Smith calculation and its Hermite replacement. For larger remaining blocks, fraction-free elimination now returns the rank $r$ and the absolute value $D$ of a nonzero $r$-minor. Every nonzero invariant factor divides $D$. Diagonalize by invertible row and column operations modulo $D$, using Euclidean remainders. Replace each isolated pivot by its gcd with $D$, fill any lost nonzero factors to rank $r$ with $D$, then use gcd and lcm on adjacent pairs to order their valuations simultaneously. This recovers the integer factors, including the case $D=1$. The tests compare random rectangular and singular examples against independent integer Smith calculations.

## Losing a record on real perimeters

[Physical counts](../artifacts/campaign57/erasedaddress.json) · [Census and bundle calculation](fiftyseven/erasedaddress.py) · [Common spectral optimum](campaign57_commonlist.md)

For every participating radius in 8704–8959 and 9216–9471 use the [two centres and first-half starts of LVI](campaign56_siteaddress.md), $h=4r/m$, with $\delta=6$ or $6\lfloor h/(12·2^s)\rfloor$ for $s$ moved sites. Both centres give the identical nonzero records shifted one place. At stride zero modulo six all masks of weight $m$ are allowed. Otherwise the occupied indices must miss a class modulo three. Charge band, scale, stride and mask separately. There are 480, 1,392 and 4,368 obligations at eight, ten and twelve. Each counted record has its own radius and start.

At eight sites thirteen of the sixteen individually integral pairs have no absence. **Only $(1,3)$ and $(4,7)$ survive every single erasure.** The two LVI selections pass intact but have these unique records on the larger move. The mask is low-bit first and the start is one-based at centre one.

| Pair | Radius | Start | Mask |
|---|---:|---:|---:|
|2,4|8,888|2,594|89|
|2,4|9,388|396|147|
|3,5|8,716|806|150|

Allow several pairs and let the reader select a placement for each mask. All 120 two-pair menus pass intact. Losing one reading leaves 118 successful, losing a whole common start leaves 108. For three placements the latter count is 555 of 560. At four only one of 1,820 still fails. The four placements $(3,5),(3,6),(0,5),(0,3)$ all owe mask 150 to that **same** start. Any five suffice. To count failures, list placements with no reading and group those with one by its start. A failing portfolio uses only empty placements and at most one such group. Count all subsets of each union, subtracting excess copies of the empty-placement subfamilies. The direct small-portfolio test uses no subset transform.

On the ten-site prescriptions, 703 and 720 obligations respectively are absent. Counting also singletons gives 1,187 and 1,182 vulnerable obligations. At twelve, the corresponding absence counts are 4,070 and 4,032, and the vulnerable counts are 4,357 and 4,355. Equal linear bins at twelve do not preserve which actual masks occur. Actual supply, the best spectral design for two prescribed pairs, and full integral recovery are separate tests.
