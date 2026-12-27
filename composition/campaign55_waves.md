# Ulam positions and zeta frequencies

[Scope and interpretation](campaign55_ulam.md) · [Preliminary protocol](lv_pilot/ulam_protocol.md) · [Wave calculation](lv_pilot/waves.py) · [Site check](lv_pilot/sites.py) · [Tests](../test_lv_ulam.py)

## What do the first zeros actually locate?

The [historical spiral](https://mathshistory.st-andrews.ac.uk/Extras/Ulam_spiral/) puts consecutive integers in a square spiral and marks primes. Here the label at side $a=0,1,2,3$ and offset $1-r\le t\le r$ is $n=c+4r^2+(2a-3)r+t$. The starting site is $(r,t)$ rotated anticlockwise by $a$ quarter turns. Retain the unmarked integers. Compare $c=1$ with $c=2$. A logarithmic oscillation has phase $\gamma\log n$, hence its leading radial phase is $2\gamma\log(2r)$. Its entire phase variation **within** a large ring is only $O(|\gamma|/r)$.

For an observable with prescribed amplitudes use $\psi(x)=\sum_{p^j\le x}\log p$, where $j\ge1$. The [von Mangoldt explicit formula](https://kskedlaya.org/18.785/von-mangoldt.pdf#page=1) and [Strömbergsson's notes, §13](https://www2.math.uu.se/~ast10761/analtalt08/www_notes.pdf#page=200) motivate, at half-integers $x=n+1/2$,
\[
 Y(x)=\frac{\psi(x)-x+\log(2\pi)+\tfrac12\log(1-x^{-2})}{\sqrt x},
 \qquad
 Z_m(x)=-2\Re\sum_{j=1}^m\frac{\exp(i\gamma_j\log x)}{1/2+i\gamma_j}.
\]
Only the sampled zeros enter this finite prediction. Retain the truncation error as part of the measured discrepancy. The first 33 positive ordinates were computed with mpmath at 30 decimals and checked by substitution. The [LMFDB catalogue](https://www.lmfdb.org/zeros/zeta/) supplies an independent reference. The numerical work here supplies no certification of that catalogue or claim about unsampled zeros.

The [pinned comparisons](lv_pilot/ulam_protocol.md) cover 16,765,056 sites per centre. For any one linear observation $P$ use the no-fit score $1-\|P(Y-Z)\|^2/\|PY\|^2$. A negative value means the zero prediction does better. For means, repeat the mean at every position on the ring. For the residual, subtract that mean separately from observation and prediction. These energies add before division. Adjacent half-integer readings of $\psi$ share almost their entire history. These are deterministic comparisons of correlated data.

| Radii, centre 1 | Whole line, 32 pairs | Means, 8 | Means, 32 | Means, 32 midpoints | Within, 32 | Within, 32 midpoints |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 32–127 | .786945 | .771120 | .960768 | −.356519 | .231212 | −.214005 |
| 128–511 | .741002 | .577441 | .822550 | −1.107567 | .062222 | −.081532 |
| 512–2047 | .751255 | .589923 | .776562 | −.198342 | .007502 | −.008329 |

[All energies and controls](../artifacts/campaign55_pilot/waves.json) include midpoints between each ordinate and the next, changing the amplitude denominator as well. At centre 2 the three 32-pair mean scores are .960770, .822553, .776562. Replacing the whole ring with a single prediction at $4r^2$ gives .949348, .822461, .776563 against the centre-1 means. Using $\gamma\log(2r)$ instead gives −.714973, −.596396, −1.273156. On the outer band using only the correct radial phase still scores .751009 on the full line.

### Position along an edge

With $u=t/r$ project onto the unit-normalized repetitions on all four sides of $u(1-u^2)$ and $1-u^2$ minus its discrete mean. For the alignment control move the prediction by $\lfloor r/2\rfloor$ perimeter sites, one quarter of a side up to rounding. Shifting a whole side preserves both readings. Unrolling the ring onto the line gives identical projections by construction. The coordinate implementation is checked against the actual visited points at both ends of each band.

| Radii | Odd | Shifted odd | Even | Curvature |
| --- | ---: | ---: | ---: | ---: |
| 32–127 | .267105 | −.020549 | −.001993 | .003068 |
| 128–511 | .093886 | −.008997 | .000209 | .000062 |
| 512–2047 | .016419 | −.001779 | .000019 | −.000003 |

The last column was added after examining the registered contrasts. The discrete even contrast is reflection invariant but the one-sided corner convention gives first moment $-(4r^2-1)/(6r)$ per side before normalization against $t$. To remove this leakage use
\[
 (1-u^2)\left(u^2-\frac{r^2-1}{5r^2}\right).
\]
The ratio is $\sum u^2(1-u^2)/\sum(1-u^2)$ by sums of powers. The new contrast vanishes at both corners and annihilates both constant and affine functions on each side. The original columns reproduced unchanged. For fixed frequencies, Taylor expansion bounds the normalized odd response by $O(r^{-1/2})$ and the new curvature response by $O(r^{-3/2})$. The unit vector has one-norm at most $\sqrt{8r}$ and the corresponding pointwise remainders are $O(1/r)$ and $O(1/r^2)$. These statements bound the predicted amplitude alone.

### Do the individual marks agree?

As a supplementary test, difference the predicted $\psi$ across the two half-integers flanking each site. Compare the increment with both the actual von Mangoldt weight and the prime-only weight $\log n\,1_{\{n\ \mathrm{prime}\}}$. Subtract 1 from each field for the full-line score. The latter comparison deliberately retains the same predictor when removing higher powers. On odd sites only, double its intensity and remove each field's odd-site mean per ring. Also average this residual over the four corners and, separately, over four near-midpoints at side step $2\lfloor r/2\rfloor$. One corner is always the square $(2r+1)^2$.

| Radii, centre 1 | All sites, von Mangoldt | All sites, prime only | Odd within, prime only | Corners, prime only | Corners, midpoint frequencies |
| --- | ---: | ---: | ---: | ---: | ---: |
| 32–127 | .000339 | .000333 | .000317 | .001320 | .004273 |
| 128–511 | .0000132 | .0000132 | .00000308 | .0000651 | −.0000761 |
| 512–2047 | .000000754 | .000000758 | −.000000033 | .000000023 | −.00000523 |

The [site archive](../artifacts/campaign55_pilot/sites.json) includes both truncations. The large cumulative mean score gives no basis for claiming the first zeros select particular prime-rich rays. Each fixed conjugate pair contributes only $O(n^{-1/2})$ to an increment by differentiation. To probe a ring's internal structure, scale the frequency with its radius. To probe adjacent sites by direct phase variation would require a still higher scale of order $n$.

## Can waves measure the five unknown directions?

This is a second experiment. It uses **products** of waves on sets of three sites. The explicit formula above concerns a sum at each site. A good set of measuring functions need not describe the distribution it measures.

Write $n_i=b(1+d_i e)$ with $d=(-5,-3,-1,1,3,5)$. On a [six-site group](campaign55_ulam.md#six-sites-on-the-ring) $b=n_0+10k$ and $e=2k/b$. Use positive $1+d_ie$. Given a histogram $H$ on the twenty triples, measure $\sum_T H_T\prod_{i\in T}(1+d_i e)^s$. Given its pair marginals, subtract any reference with those marginals. The difference is in the [primitive lattice](campaign54_hodge.md#correcting-the-primitive-identification). On its five matching columns the row of this linear reading is exactly
\[
 F_M(s,e)=\prod_{(i,j)\in M}\left((1+d_i e)^s-(1+d_j e)^s\right).
\]
Use the ordered matchings $01\,23\,45$, $01\,25\,34$, $03\,12\,45$, $05\,12\,34$, $05\,14\,23$, smaller endpoint positive. Expanding one factor per pair proves the formula. Any sum of single-site or pair functions vanishes on the difference. Three separate operations must be distinguished.

### Vary the scale at fixed exponent

For a fixed unknown vector, the rows of Taylor coefficients first gain rank at orders **3, 5, 6, 7, 9** for $s\notin\{0,\pm1,\pm2\}$. To check exactly, for each matching multiply the series with coefficient $\binom{s}{q}(d_i^q-d_j^q)$ at $q\ge1$. There are no terms below order three. Order four vanishes because its common linear correction sums all six $d_i$ to zero. Reversing the six labels changes $e$ to $-e$, introduces three minus signs and exchanges columns two and three. Thus even rows occupy one line. The determinant at the five stated orders is
\[
 -2^{32}s^{15}(s^2-1)^5(s^2-4)^2.
\]
At $s=0,1,2$ the all-order ranks are $0,1,3$ by polynomial degree and the displayed calculation through degree six. Replacing $s$ by $-s$ multiplies the whole row by $-\prod_i(1+d_i e)^{-s}$, a unit series. After the six [cyclic offset readings](campaign55_interactions.md) only $A,Z$ remain. Their determinant at orders three and five is $-1280s^6(s^2-1)$. The [exact rows](../artifacts/campaign55_pilot/waveorders.json) are generated by [waveorders.py](lv_pilot/waveorders.py). Taylor data refer to repeatedly measuring the same unknown population. Moving from one actual ring to another generally changes it.

### Vary the exponent at one scale

For one exponent $s=i\gamma$, each factor is a common midpoint phase times $2i$ times a real sine. Every matching covers all six positions once. Therefore **one complex phase measurement gives at most one independent real reading** on this space. The statement holds at any six positive sites.

Here is a sharp converse near $e=0$. Fix any five nonzero exponents with distinct squares. Strip off the nonzero common row multiplier $\exp(s\sum_i l_i/2)$, where $l_i=\log(1+d_i e)$. A row then has entries $\prod_{ij\in M}2\sinh(s(l_i-l_j)/2)$. In the coefficient of $s^{3+2t}$ divide out $e^{3+2t}$. The resulting row has the expansion $R_t+eQ_t+O(e^2)$. Its entry is the sum over three nonnegative integers $a_{ij}$ adding to $t$ of
\[
 \prod_{ij\in M}\frac{(d_i-d_j)^{2a_{ij}+1}}{4^{a_{ij}}(2a_{ij}+1)!}
 \left[1-\frac e2\sum_{ij\in M}(2a_{ij}+1)(d_i+d_j)\right]+O(e^2).
\]
For $t=0,\ldots,4$, the determinant of $R+eQ$ is $-2^{35}e/105$. The first four rows of $R$ on columns 1, 2, 4, 5 have determinant $2^{24}$. These small rational calculations are in the archive. Expanding by multilinearity, only distinct $t$ contribute. The minimum degree sum is $3+5+7+9+11=35$ and the next possible sum is 37. The determinant of the five readings is therefore
\[
 -\frac{2^{35}}{105}\,e^{36}
 \prod_{j=1}^5 s_j^3 \prod_{i<j}(s_j^2-s_i^2)+O(e^{37}).
\]
Consequently five distinct positive frequencies suffice at every sufficiently small positive $e$. For $s=1/2+i\gamma$ and real populations, three distinct positive frequencies suffice by including conjugate rows and picking five of the six. Two complex readings could give at most four real measurements. This comparison uses both quadratures and omits the explicit formula's amplitude weights.

**Conditioning.** For $j=1,\ldots,4$ the norm of the $j$th exterior power has order $e^{3+5+\cdots+(2j+1)}$. The same expansion gives the upper bound. Independence of the first $j$ rows of $R$ and the Vandermonde determinant give a minor of the stated order. Together with degree 36 for the determinant this puts the singular values at orders $e^3,e^5,e^7,e^9,e^{12}$. Hence the condition number grows as $e^{-9}$, up to constants. Including the sixth conjugate row preserves these orders by the same minors. Passing between the conjugate stack and real and imaginary parts only introduces a fixed scale. Exact recovery by itself can be numerically uninformative.

### Vary frequency with radius and move one address

Take the five phase frequencies satisfying $e\gamma_j\to j\pi/8$, $1\le j\le5$. This grows on the scale of $r$ for the physical groups. The limiting site values are $X^{j d_i}$, $X=\exp(i\pi/8)$. On equally spaced sites reversal makes the second and third matching columns identical in the limit. The minor on the first four frequencies and columns 1, 2, 4, 5 reduces to $1024(X^2-X^6)$, so exactly four directions survive.

Now replace only $d_5=5$ by $4$, moving the last address back $2k$ integer steps. The new limiting determinant reduces modulo $X^8+1$ to
\[
 -1024(X^6+X^5+X^4+X^3)\ne0.
\]
Both reductions follow by expanding the determinant with entries $\prod(X^{j d_a}-X^{j d_b})$, reducing powers modulo 16 and using $X^8=-1$. Thus this move restores **bounded conditioning** as $e\to0$. This proof concerns measurements on each chart's own population. The underlying marks may change.

One can use actual zero ordinates for this experiment. The [Riemann–von Mangoldt counting estimate](https://www.math.nsysu.edu.tw/~pjwong/stuff/CountingRiemannZeros.pdf#page=2) gives $N(T)=(T/2\pi)\log(T/(2\pi e_{\rm Euler}))+O(\log T)$. For every fixed $\delta>0$ the interval $(T,(1+\delta)T]$ eventually contains many zeros. Thus the first ordinate above each target and the midpoint to the next both satisfy the required limit. Only the ordinates are used, with no hypothesis about the real parts.

[Scaled comparison](lv_pilot/scaled.py) · [Zero indices and singular values](../artifacts/campaign55_pilot/scaled.json) · [Fixed-frequency archive](../artifacts/campaign55_pilot/waveorders.json)

| $k$, start $j=1$, centre 1 | First five ordinates | Scaled ordinates | Scaled, moved | Scaled midpoints, moved | Exact grid, moved |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 11 | $2.06\cdot10^{12}$ | 33.20 | 6.57 | 6.38 | 6.74 |
| 43 | $5.19\cdot10^{17}$ | 130.11 | 7.21 | 7.18 | 7.23 |
| 171 | $1.31\cdot10^{23}$ | 518.33 | 7.37 | 7.37 | 7.38 |
| 682 | $3.36\cdot10^{28}$ | 2068.21 | 7.41 | 7.41 | 7.41 |

Entries are 2-norm condition numbers in the stated matching basis for the real and imaginary rows of $s=i\gamma$. No per-row normalization was applied. The sample $j=1$ deliberately uses a single set of labels for comparing the operators. All those labels are even. The separate [prime census](../artifacts/campaign55_pilot/move.json) includes the odd sites. Fixed-frequency singular values use 65 decimal working precision, scaled ones 60. The ordinates use 30 and 26 respectively. The midpoint controls share the improvement. The evidence supports a geometric explanation for the improved measurements. It leaves open whether the true ordinates have extra explanatory power for measured prime populations beyond a matched set of other frequencies.
