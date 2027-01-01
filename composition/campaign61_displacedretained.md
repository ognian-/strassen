# LXI · One retained gallery reaches the lower fixed price

[Forecast](sixtyone/displaced.md) · [Integer seeds and test](sixtyone/displacedretained.py) · [All receipts](../artifacts/campaign61/displacedretained.json) · [Independent chamber and dual checks](../test_composition61_displacedretained.py)

For the order-five path starting with $S$ at $t=11/10000$, with all thirteen pivot products on their original scales, **seventeen fixed purchases are necessary and sufficient for two losses**. The check covers every chamber. Each additional product can be factored with both coefficient maxima bounded by eleven. The total decoder gain is at most **98.128** under any pair of deletions. The comparison in [LX](campaign60_broken.md) left 17–18 here. The other path and the other amplitudes still have gaps.

## One successful design and controls

For a $p$-dimensional space of traceless responses, $b=13+p$ is the [clean price](campaign60_calibrations_localmetric.md#request-and-tariff) in the corresponding probe ranges. Losing the last two products therefore requires at least $b+2$ purchases. Use $p+2$ additions in [the retained trace chart](campaign60_broken.md#retained-tolerance-boundaries). Take the four entries of $X$ and then the weights of $Z$ from each row. Here $Z=z_0I+z_1D+z_2E$. The successful list is

| $X_{00}$ | $X_{01}$ | $X_{10}$ | $X_{11}$ | $z_0$ | $z_1$ | $z_2$ |
|---:|---:|---:|---:|---:|---:|---:|
| 4005082 | 3065383 | 3655166 | 6396194 | -1895456 | 3764528 | 1704619 |
| 6391463 | 5594711 | 583524 | 4421489 | 905705 | -2606738 | -90764 |
| -2918383 | -2921149 | -2164407 | -5260775 | 4595286 | 3823902 | 3938291 |
| 7270597 | 1606956 | -4039185 | -4292315 | -1340656 | -2502285 | 1611846 |

The new rank-one row is a positive multiple of $X\otimes[Z^\top\operatorname{adj}(X)]$, normalized by the exact earlier rule `scale(m,row,120)`. Its exterior trace is a multiple of $\det(X)Z$. Each new row has maximum absolute entry below 121 by an outward check. Balancing the factors makes both coefficient maxima less than eleven while preserving all old units.

The design was found by optimizing all pairs of lost addresses together. With the new rows written on the original thirteen and a complementary $p$-basis, deleting $k$ old rows leaves $p+k$ new rows. Invert just the submatrix of those rows on the $k$ lost coordinates and the $p$ trace coordinates. The remaining old corrections are then forced. The sum of absolute corrections on the old rows persists even if a coefficient of a new row becomes cheap. This criterion made a search over small trace matrices possible. An equivalent faster fit uses the two-dimensional space of dependencies. Given any decoding, add a linear combination of those two dependencies to cancel the two deleted entries. A near-zero determinant on those two entries can be expensive for some targets but irrelevant for others. Compare the readings before ranking a design by its worst determinant.

For the receipt, delete all $\binom{17}{2}=136$ pairs on the actual rows. Exactly decode the orthogonally projected requests at zero and the higher $0.004$ gain probe, as in [the outward integer correction of LX](campaign60_broken.md#verification-and-limits). The trace-plane error price is independent. The orthogonal projection residual in the actual interval is bounded by

$$
 |t|\sqrt{\frac{1-c^2}{1+c^2}}\cos(\pi/10),\qquad c=\cos(\pi/5).
$$

It lies below $10^{-3}$ at $11/10000$. Affine interpolation on each aligned chamber carries the gain to every intermediate amplitude. No error claim extends to the $0.004$ gain probe. The price seventeen is sharp whenever the clean price is fifteen inside this range.

## A certificate against optimistic decoding

For a surviving list $a_i$, physical target $y$ and test direction $v$,

$$
 \sum_i|\lambda_i|\ \ge\
 \frac{\langle y,v\rangle-10^{-3}\|v\|_2}{\max_i|\langle a_i,v\rangle|}
\quad\text{if}\quad
 \left\|y-\sum_i\lambda_i a_i\right\|_2\le10^{-3}.
$$

Find $v$ by pulling the signs of the largest nominal bill back through the survivor inverse. Round its coordinates to integers. The receipt includes $v$, the deleted addresses, the target index, the amplitude and an outward lower bound. Endpoint floors cost at most $\|v\|_1$ in numerator units for each dot product. The Euclidean length is rounded up. Thus a failed fit can sometimes exclude **every** permissible decoder of those very products.

The following numbers are lower and upper gain bounds for the same fixed products. The lower uses the physical amplitude shown. The upper pays for exact decoding of the corresponding projection including the higher endpoint when applicable. It therefore includes a possible adjustment to the cheaper decoder. For large numbers the computation decodes a common scaled-down target with an exact correction and multiplies the fee back. This never rescales the thirteen purchases.

| Order, path | Trace directions | Probe | Lower | Upper |
|---|---:|---:|---:|---:|
| 5, $S$ | 1 | $1/65536$ | 101.806 | 101.952 |
| 5, $S$ | 2 | 0.0011 | 97.782 | 98.128 |
| 5, $S$ | 3 | $1/16$ | 115.282 | 115.988 |
| 5, $T$ | 1 | $1/65536$ | 150.875 | 151.246 |
| 5, $T$ | 2 | 0.0011 | 150.916 | 151.640 |
| 5, $T$ | 3 | $1/16$ | 151.126 | 151.678 |
| 6, $S$ | 1 | $1/65536$ | 163.189 | 163.460 |
| 6, $S$ | 2 | 0.0011 | 215.861 | 219.000 |
| 6, $S$ | 3 | $1/16$ | 285.314 | 286.464 |
| 6, $T$ | 1 | $1/65536$ | 259.505 | 259.780 |
| 6, $T$ | 2 | 0.0011 | 155.349 | 155.860 |
| 6, $T$ | 3 | $1/16$ | 243.576 | 243.784 |

For the first line it suffices to erase addresses 14 and 15, counting from zero. Even at $t=0$ the lower bound is 101.805. Increasing that menu's tolerance within the contract cannot fix it. For the winner the test deletes addresses 8 and 13, one old and one new.

The signed triangles at six also have a revealing failure. Keep the same chart parameters for $p=2$ but use the signed trace planes at $0.0031$. On the $S$ path corresponding lower bounds are 904.489 and 3556.862, in sign order $-,+$. On the $T$ path they reach 8123.930 and 9292.015. Fitting different parameters to the signed planes brings the respective **upper** bounds to 226.944, 163.524, 229.060 and 222.892. The four physical lower bounds are still above 100. In the $p=1$ signed cases the same tests at zero, $1/65536$ and $0.0011$ all exclude the particular proposed lists. These statements concern 24 named designs. The successful $S$ panel does not prove a difference of optima between paths.

For a return experiment start with the [ordered scalar schedule](campaign61_displacedmoves.md) and ask whether a late sign can be used without choosing new weights on every trace axis. In reverse expose the harmful deleted pair first and test a change to only one new product. The dual witness rules out repairing a losing list by changing just the readout. A search with all pairs and a tighter width for the two-dimensional dependency directions remains open.
