# Four dates, a change of sign and a priced route

[Predicted lags](fiftyseven/higher.md) · [Literal readings and trips](fiftyseven/fourmarks.py) · [Data](../artifacts/campaign57/fourmarks.json) · [All dwell lengths](fiftyseven/dwellwalk.py) · [Reduced certificates](../artifacts/campaign57/dwellwalk.json) · [Mean formula](campaign57_nocancel.md) · [Original fixed guard](campaign56_slotguard.md)

Repeat each sign of the [sixteen-site pair](campaign56_compasspairs.md#first-split-and-growing-windows) $d$ times consecutively. Its sign polynomial becomes $(1+z+\cdots+z^{d-1})S(z^d)$, so equal cyclic powers persist. Every neighboring product is one except on the block boundaries $di+d-1$, where it is the old product $\tau_i$. Therefore the only nonzero differences in product correlations are still $-16,16,16,-16$ at lags $3d,6d,10d,13d$. The first useful lag $3d$ requires the four addresses $t,t+1,t+3d,t+3d+1$. The first lag of the other sign is $6d$.

The angular mean has negative eighth difference at every $d$. For each of the four positive geometric bases the gap has sign opposite to
\[
             x^3-x^6-x^{10}+x^{13}=x^3(1-x^3)(1-x^7)
\]
at $x=2^{-jd}$. On the fixed seven-step strip, retain the two blocks, clock, forbidden transition and $\tau$-dependent slopes of LVI. The same expression enters with $x=(-\phi^{-2})^d$ and denominator $1-x^{16}$, by the [Fibonacci calculation](campaign56_slotguard.md#one-installation-with-a-known-price). Thus the sign reverses for odd $d$ and agrees for even $d$ whenever $7\nmid d$. The route result below needs no invertibility of seven. The two fresh strides test both signs.

| Length | First lag | Complex sign | Guard second-moment difference | Four-mark difference | One mark moved right | At double lag |
|---:|---:|---|---:|---:|---:|---:|
|16|3|$-$|4,160|$-16$|0|16|
|48|9|$-$|59,546,240|$-16$|$-16$|16|
|64|12|$-$|$-7,322,365,440$|$-16$|$-16$|16|
|24, original alternating control|4|$+$|34,560|8|$-8$|$-8$|

The four-mark column sums the products over all origins. The displacement control moves the last mark only. A common rotation preserves the sum and changes the addressed record. A global sign reversal changes the endpoint while retaining all four-mark readings. Replacing just the final negative step by a positive one breaks closure, so the resulting masks in the archive are perturbation controls only.

## Using the same addresses on three instruments

Put $H_t=\sigma_t\sigma_{t+1}\sigma_{t+h}\sigma_{t+h+1}$. On the phase-marked circle these are ordinary products on the cyclic list. On the interlaced ring put $\sigma_i+3$ at $2i$ and the constant 3 at odd sites, as in the dimension experiments. Subtracting three at the four even addresses gives exactly $H_t$. Every move on the original ring costs two in this physical convention. The code checks every product in the displayed cases.

Here is also a literal integer-jet implementation. To attach the word to integer dates use the entire cardinal functions
\[
 L_j(z)=\left(\frac{\sin\pi(z-j)}{n\sin(\pi(z-j)/n)}\right)^2,\qquad
 A_\sigma(z)=\sum_{j=0}^{n-1}\sigma_j L_j(z).
\]
The removable values give $A_\sigma(k)=\sigma_{k\bmod n}$ for all integers. Add $\sin^8(\pi z)A_\sigma(z)$ to the fixed interpolant. Every integer derivative through seven stays fixed, and the change in derivative eight divided by $8!\pi^8$ gives exactly the desired mark. To attach this readout also to the common strip test, subtract this new interpolant on the two disjoint strip neighborhoods and approximate the remaining branch corrections after division by $\sin^9(\pi z)$, then restore both factors. On the smaller neighborhoods away from the integers the same finite-list approximation argument as [LVI](campaign56_slotguard.md#entire-interpolation-and-limits-on-the-transfer) applies. To keep the unperturbed map identical over all clock phases use the **same** function $A_\sigma$ at each phase of that experiment. To keep a common unperturbed map across both histories as well, use one calendar of length $2n$ with the two records on disjoint named intervals, and pay the interval address. Reading either record then uses the same relative dates with offset 0 or $n$. An integer address is a label channel. Its sign is not inferred from the pressure calculation.

## Prices for every $d\ge2$

The home position is zero. Buy movement along unit edges of the circle. An observer can read visited sites, but only **complete** $H$ products are supplied for deciding which word was played. A site loss, where allowed, is reported after the fixed trip and invalidates every product using it. Repeated visits cannot restore it. With an unknown phase any independent rotation of each candidate is possible. With a known phase use the actual starts of `least(16)`. The two charges are stopping anywhere and returning home. The planner chooses the trip before the record is read.

| Lag | Loss | Known, open | Known, return | Hidden, open | Hidden, return |
|---:|---:|---:|---:|---:|---:|
|$3d$|none|$3d+1$|$6d+2$|$7d$|$14d$|
|$3d$|one|$5d+1$|$8d+2$|$11d$|$16d$|
|$6d$|none|$6d+2$|$12d+2$|$11d$|$16d$|
|$6d$|one|$7d+2$|$14d+2$|$12d$|$16d$|

On the line of dates starting at zero, without crossing its end, the first lag at $d=3,4$ costs 12 and 16 known, 18 and 24 with loss, 21 and 28 hidden, 33 and 44 hidden with loss. The [ledger](../artifacts/campaign57/fourmarks.json) records the route endpoints and the bit masks of measured products also for the old examples. A fixed return on the line doubles the furthest distance reached.

### Lower and upper certificates

Every non-covering trip visits an arc $[-a,b]$ about home. Visiting both extremes costs $a+b+\min(a,b)$, returning costs $2(a+b)$, and a complete returning lap costs $16d$. One may stop after $16d-1$ on a full open trip. For fixed phase a distinguishing start must cross the two edges immediately before boundaries $j$ and $j+h/d$, where $j$ is one more than an old differing index modulo sixteen. An arc containing $L$ consecutive nonpositive boundary edges and $R$ strictly positive ones has minimal extents
\[
       a=\begin{cases}(L-1)d+1&L>0\\0&L=0,\end{cases}
          \qquad b=Rd .
\]
The possible boundary indices are $1-L,\ldots,R$. Test all $L+R\le16$. For one loss every usable pair of boundary edges must not have a single common edge, since edges in one residue are disjoint for $d\ge2$. The computation tests both visiting orders. The listed winner is cheapest at two and has least slope, proving the minimum over the whole half-line. The initial reduction had put a boundary at the start of its old block. Physical replay at three caught the one-block offset. The quoted prices use the end of the block.

For hidden origins take the arc from zero to $kd$. Starts in a given residue that can be used as first or second neighboring pair occur at exactly $k$ successive old block indices. If the two records have the same active residue, compare all $16^2$ relative placements of the old product strings, requiring a difference on two available edges at distance $h/d$. With loss, remove each one of the $k$ edges in turn. If the active residues differ it suffices to use the denser negative record against the all-positive string in its own residue. This works at $k=7,11$ for the first lag without and with loss, and $k=11,12$ for the second. At width $kd-1$ choose the same active residue $d-1$ for both histories. Only $k-1$ boundary edges are available and a stored pair of shifts defeats each test there. Shorter arcs cannot help. This proves sharpness, including the wrap of the second edge. A clockwise arc attains the open price. Return along the arc or complete the lap, whichever costs less.
