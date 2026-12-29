# A one-site change of seam distinguishes equal integer jets

[Rule fixed before measuring](fiftyseven/radial.md) · [Selection](fiftyseven/seampick.py) · [Complete tree and forecasts](../artifacts/campaign57/seampick.json) · [Endpoints](fiftyseven/displaced.py) · [Actual measurements](../artifacts/campaign57/displaced.json) · [Independent check](../test_composition57_displaced.py)

On the three entire maps from the [previous ring trial](campaign55_ringtrace.md#holding-integer-jets-fixed), anchor the inverse derivative at 5. On the full 256 eight-bit addresses, the fraction removed by guard 70 is 0.02224, 0.02998 and **0.04281** for perturbations −1,0,1. Outward bounds select the last one uniquely. All three have identical integer jets through order seven.

Put $N=2^k$, $k=8,12,16,20,24$. Use two consecutive windows of $(N-1)/5$ addresses starting one site after the original seam. The first, middle and last boundaries at centre one are
\[
  (N/4-1)^2+2+j(N-1)/5
   \equiv 3-j/5+N(j/5-1/2)\pmod N .
\]
Changing to centre two removes each left boundary and adds the corresponding right one. Therefore the entire difference is determined by the three boundary histories. Their rational controls $3-j/5$ have the same first $k-1$ letters and the opposite final bit, because the correction has exact binary valuation $k-1$. The physical parity computations agree with this prediction throughout.

| Boundary | First failing rational prefix at 70 | At 94 | Last passing physical $k$ at 70 | At 94 |
|---|---:|---:|---:|---:|
|Left|17|19|12|16|
|Middle|55|64|52|64|
|Right|53|62|52|56|

These last two columns hold on all positive tests $k\ge8$ divisible by four. Once a rational prefix fails, longer addresses retaining that prefix cannot restore it. The finite remaining cases include the last-bit correction. Thus the loss of the left address is separated from the other two losses by at least forty bits. With two more 01 laps the left address already fails at eight under 70, and survives only eight under 94. The other answers can return after failing at smaller $k$. For example the middle at 70 fails at 36, then passes at 40 and 44. The four-letter extension changes with $k$ through the last-bit correction.

## What changes at the same endpoint?

Compute differences in the order centre two minus one. At $k=8$, guard 70, both count changes are zero. With the linear inverse slopes $1/6$ and $-1/5$ the differences multiplied by $30^8$ are 297,000 and 194,400. The new absolute slopes 7 and 4 also give two positive changes. The measured changes for the three nonlinear maps are

| Sign | First window | Second window |
|---|---:|---:|
|−1|$7.274·10^{-10}$|$2.799·10^{-9}$|
|0|$7.750·10^{-10}$|$2.265·10^{-9}$|
|1|$-5.209·10^{-9}$|$-8.006·10^{-9}$|

The sign selected by full-tree loss reverses both comparisons. At twelve it gives two positive differences, while the unperturbed map gives a negative and a positive. Of the 40 comparisons on the two windows, five sizes, two caps and two endings, 14 have a count gain of one, always with positive derivative gain. Of the 26 count ties, **24** have opposing signs across the three interpolations. The identical jets permit no ordering rule for these clipped changes.

For the two extra laps the integration reuses the same base words and composes their inverse branches with the 0101 suffix before the common terminal 5. For each extended endpoint the archive gives the actual positive integer lift in the same progression modulo $2^k$. That lift need not lie on the original ring. The continuation is an attached address, with its own guard. At eight bits we also replay both entire clipped windows and compare their zero-count heat, fixed-mean binary control and exponential mean bound. The nonlinear derivatives use directed inversion and reciprocal enclosures from [LIV](campaign54_dimension.md), with sums and products outward in units of $10^{-60}$.
