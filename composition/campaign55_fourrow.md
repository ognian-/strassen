# LV · A certified lower interval for four extra Hasse orders

[Panel definition and solved prefix](campaign54_jetspan.md) · [Native guard](fiftyfive/fourrow.cpp) · [Width checker](fiftyfive/fourrow.py) · [Archived runs](../artifacts/campaign55/fourrow.json) · [Independent integer controls](../test_composition55_fourrow.py) · [Upper bound](campaign55_radialcap.md)

**$225\le N_4\le623$.** The exact fourth optimum remains open. The ordinary replay certifies 223. The two supplementary leading-index checks below certify 225. Keep $F(0),F(1),F(-1)$ and Hasse orders $(3,9,26,89)$ at one for every binary word, including leading zeroes. This contract concerns exact whole readings, separate from the [paid digits of a reading](campaign55_momentreads.md).

## Ruling out five more leading indices

A collision gives coefficients $a_j\in\{-1,0,1\}$ with $a_0=0$. Swap the two words so the highest nonzero coefficient at index $m$ is positive. Write
$$V_j=\left(\binom j{89},\binom j{26},\binom j9,\binom j3\right).$$
The [LIV high-suffix exclusion](fiftyfour/longword.cpp) and lower prefix certificate cover all $m\le219$. Start the new recursion with residual $V_m$. With positions $1,\ldots,i$ still free, for any linear form $\phi$ on the four slots the residual $v$ must satisfy

$$|\phi(v)|\le\sum_{j=1}^i|\phi(V_j)|.$$

Apply the coordinate tests first, then test each ordered pair of adjacent slots with form $\phi(v)=v_l-2^h v_{l+1}$ when $h>0$. Use $h$ the difference of the two bit lengths at positions $i,i-2,i-6$ separately. No division or approximation enters this exclusion. The three children subtract $V_i$, add it, or do neither. Accept as an unresolved candidate **any** surviving residual below index 89, even before testing the count and alternating sum. No such candidate occurs. All five searches fully exhaust the leading-index cases.

| Leading index $m$ | Visited calls | Row-sum bit lengths in increasing order of Hasse order |
| ---: | ---: | --- |
| 220 | 1,001,364,520 | 27,56,115,212 |
| 221 | 1,746,204,973 | 27,56,115,213 |
| 222 | 3,043,504,450 | 27,56,116,213 |
| 223 | 3,782,279,521 | 27,56,116,214 |
| 224 | 7,252,276,528 | 27,57,116,215 |

Pascal addition builds the rows. The bit lengths above come independently from $\sum_{j=1}^m\binom ji=\binom{m+1}{i+1}$. The three shift bounds in increasing order are 41, 66 and 119. The smallest two sums fit signed 64 bits. Order 26 and the two smaller shifted difference bounds fit signed 128 bits, since the largest sum involved in those comparisons has fewer than $2^{124}$ units. The final row and largest shifted difference fit signed 256 bits, represented by a signed high half, unsigned low half and exact carry. Indeed the largest shifted sum has fewer than $2^{236}$ units. The control checks the shift widths down to index 83 and separately tabulates the last seven signed choices on every new leading index.

## Reproduction and limits

Use the usual panel driver for indices 220–222. The two slower checks were first completed during a wider exploratory run. That run was interrupted after 224 and gives no conclusion on subsequent indices. The following bounded replay from the same source independently reproduced both complete node counts. It changes only the endpoint and reporting range. From the repository root run

~~~sh
workdir=$(mktemp -d)
sed 's/N = 223/N = 225/;s/i >= 220/i >= 223/;s/i < 220/i < 223/' \
  composition/fiftyfive/fourrow.cpp > "$workdir/extension.cpp"
g++ -O3 -Wall -std=c++20 "$workdir/extension.cpp" -o "$workdir/extension"
"$workdir/extension"
~~~

The native program exits with failure at the first possible unresolved suffix. The bounded replay printed 223 56 27 3782279521 and 224 57 27 7252276528. It took about fifteen minutes under shared load. Time is a replay warning only. Over eleven billion calls were already needed for these last two indices. The radial bound at 624 does not tell us where the first collision occurs. A materially different lower certificate or an explicit collision and matching exclusion for the remaining panels is needed to close the gap. A promising test is to carry the even and odd counts and low-order feasibility through the high recursion jointly, testing the new pruning rule on all five exact cases first.
