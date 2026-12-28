# Which angular scales contribute the cumulative improvement?

[Reverse trial](campaign56_waveblind.md) · [Panel](fiftysix/wavearcs.py) · [Four orthogonal contributions](../artifacts/campaign56/wavearcs.json) · [Checks](../test_composition56_wavearcs.py)

The [LV centring](campaign55_ulamfields.md#fields-and-controls) joins the four A arcs of a given ring and separately the four B arcs. A stronger control removes each of its **eight contiguous arc means**. Recompute the true panels by complex exponentials, use each sample's own baseline and compare every centring level on the same labels.

Let $P_0,P_1,P_2,P_3$ be the orthogonal projections onto the ring mean, the two A/B means, the eight contiguous means and all sites respectively. For odd observations use counts of odd sites as weights. These are nested. For $D_i=P_i-P_{i-1}$ with $P_{-1}=0$, the cost reduction on any suffix of the four components is
\[
  G_i=\frac{\sum_{j\ge i}(2\langle D_j y,D_j z\rangle-\|D_j z\|^2)}
             {\sum_{j\ge i}\|D_j y\|^2}.
\]
The sums include every ring. The archive records each component's baseline and numerator followed by the suffix baseline, numerator and gain. This decomposition identifies where success occurs while keeping predictors fixed. It is an additional diagnostic alongside the registered reverse decision.

| Band start and scale | Raw $G_0$ | Ring centred $G_1$ | A/B centred $G_2$ | Eight arcs centred $G_3$ |
|---|---:|---:|---:|---:|
|4096 fixed|0.533874|−0.000314|−0.000378|−0.000023|
|4096 scaled|0.000086|0.002242|0.002237|0.000520|
|5120 fixed|0.826463|0.000860|0.000954|0.000324|
|5120 scaled|−0.000013|−0.001066|−0.001126|−0.000146|

These entries use the cumulative prime-power field at centre one. The second centre has the same signs at every level. The two large gains at fixed frequencies reside almost entirely in the ring means. Among the scaled comparisons, the first band's within-ring gain falls by over three quarters when every contiguous arc mean is removed. The other band remains negative. Neither the prime-only nor the odd-centred residual after eight-arc projection reaches $4\,10^{-7}$ absolute gain in any of these eight tests. These are finite frequency comparisons at matched labels. In particular no special advantage of the square over the line is visible here.
