# When the first two lags recover a whole window

[Register](fiftysix/integer_contract.md) · [Prediction before retrieving labels](fiftysix/physical_contract.md) · [Code](fiftysix/lagjoint.py) · [All pairs](../artifacts/campaign56/lagjoint.json) · [Independent tests](../test_composition56_lagjoint.py)

The first two lags, read on one start, recover every missing integral direction on both new boards at the **earliest precision at which any number of lags can do so**. There is also a first failure at an intermediate precision. On fourteen slots with ten exposed digits, every pair misses a distinction visible jointly.

Use the [LV diagram basis](campaign55_oddmotion.md#integral-coordinates-for-the-odd-part) for signed differences on $N=2m$ sites with weight $m$, invariant by rotation, odd under reflection, with every marginal of order $m-1$ zero. The measurements in this note are linear combinations of exact counts on that lattice. Every tied start has to refer to the same word. Keeping two separate univariate histograms is worthless by the [reflection argument](campaign56_calibration.md#sharing-the-start-on-actual-prime-records).

## All lags and windows agree integrally

At precision $n=k+3$ use the normalized quadratic phase of [the closed wave](campaign56_calibration.md). Write $x=\sum_j2^jx_j$ and measure, for $s>0$,
\[
  L_s=\min(n,3+\min\{j:x_j=x_{j-s}=1,\ j\ge s\}).
\]
We compute the modular products as well as this combinatorial reading. The cutoff $j<k$ means that the entire joint histogram is determined by the prefix of length $k$. Conversely any prefix containing at least two ones is determined by the full lag tuple. If $b$ is its first one, each later one $j$ is found by lag $j-b$. For the remaining prefixes, the singleton at each bit is known from the one-site marginal after subtracting contributions from larger prefixes. The total mass gives the empty prefix. These are integer operations. Thus with the lower marginals supplied, **the two row lattices agree at every precision**, even when singleton words are indistinguishable as individual inputs.

Another equivalent description keeps only rows indexed by $m$-subsets lying entirely in the prefix. Their counts are already known from the window. Inclusion–exclusion expresses every exact prefix count from these and the supplied lower marginals. Counts of larger subsets vanish by weight. Under rotation one may therefore keep just those orbits whose unoccupied sites have a cyclic run of length at least $N-k$. This gives a quick upper bound for any family of shared-start lags. At $k=N-2$ the prefix is complete, since only the alternating orbit lacks two successive empty slots, and its coefficient is zero by reflection. At $k=m$ even the contiguous occupied block is reflection-symmetric, so no direction survives. The checker compares all three lattices by Hermite reduction.

## The price of limiting the number of readings

| Sites | Exposed prefix $k$ | All lags | Best pair |
|---|---|---|---|
| 12 | 6, 7, 8 | 0, 1, 2 | 0, 1, 2 |
| 14 | 7, 8, 9, 10, 11, 12 | 0, 3, 8, 17, 21, 22 | 0, 3, 8, 16, 21, 22 |

The entries are ranks. At every displayed size the maximizing pair can have all invariant factors one. We form each row by summing signed basis entries over masks in the same bin, then reduce over the integers. The archive has all 55 or 78 pairs at each cap through the full word. A lag $s\ge k$ reads a constant, so a pair containing such a lag contributes zero. Lower caps follow from the prefix proof. The first full window occurs at eight and twelve digits respectively. This refines the [initial prediction](fiftysix/integer_contract.md) of a loss at full rank. The loss is at ten digits on fourteen sites.

At full rank the lags $(1,2)$ require 22 or 30 raw bits per word for the two modular residues, at eleven or fifteen bits each. This prices the instrument with fixed multipliers, a supplied orientation and a common start. It does not bound how few bits can describe an already computed answer. The inverse needs only two or 22 bin counts. These counts attain the rank lower bound for scalar linear observations. In the first case bins $(5,10),(8,9)$ have rows $(0,1),(1,0)$. In the second the [unit minor and inverse](../artifacts/campaign56/lagjoint.json) use coefficients of absolute value at most 77. These are witnessed bounds for the chosen bins.

At eleven bits on twelve sites 12 pairs give the unit lattice. At fifteen on fourteen sites, 19 do. Four further pairs have full rational rank. Three have index two, while **$(2,8)$ has index 21**. Thus a detector built entirely from dyadic lengths can fail to reconstruct two odd-prime residues. The row test concerns signed populations with the named marginal constraints. The [fresh physical witnesses](campaign56_physicalodd.md) and [circle supplements](campaign56_radiallag.md) test these distinctions on actual integers.

A next question is whether short windows always admit two lags attaining full integral recovery at their first complete length. The fourteen-site intermediate failure prevents proving this by induction through all lower ranks. Reverse the comparison by prescribing a bin that repairs a missing residue and asking how much motion and retained start information it actually needs.
