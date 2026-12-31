# LIX · A better approximation makes the walk harder to read

[Forecast](fiftynine/detune.md) · [Pascal receiver](lix_pilot/tetrahedral.md) · [Original walk](campaign56_sixthjet.md) · [Checker](fiftynine/detune.py) · [All heights and slopes](../artifacts/campaign59/detune.json) · [Octonion readout](campaign59_multiply.md)

**Every finite truncation, even height zero, lowers the worst separating order from six to three on the ordinary clock.** The 432 multiplier ties are all exact. At the 46 formerly requiring order six, a first variation of the cubic already separates every pair. A hidden terminal height makes the multiplier valuable again. It reports the context of the cubic.

## Use the actual walk

Keep $W=\text{EENDENENDDND}$ and $V=\text{EENDNDENDDEN}$. The displacements are $1,i,-1-i$. Compare every relative clock origin $b$ followed by every rotation of the resulting gain stream. The zero-based phase number is $12b+$ rotation. On the ordinary clock $m=1,4,2$ and on the shortcut clock $m=1,2$. Every chart still does **one shortcut step** on integer inputs. Only the gain changes. With $r=\log_2 m$, label $x+iy$ and $\delta=\gamma\log2-\pi$ put

$$
 p=(-1)^r(x\cos(r\delta)-y\sin(r\delta)),\qquad a=2^p.
$$

Use the LVI entire family with zero digit mark. Its quadratic vanishes. We read the log multiplier $S=\sum p$ and the **normalized** cubic

$$
 R=C\sum_j 2^{2s_j-p_j}-K\sum_j2^{2s_j},\qquad s_j=\sum_{i<j}p_i,
 \quad K=8+4\pi^2,\quad C=K(1+\pi/2)-\pi^3/12 .
$$

This sets the units of the precision calculation. There is no charge here for computing these two real functions of a perfect jet. Errors are applied in these coordinates.

The two exchanged blocks start six steps apart. Each position sees exactly the same total at every frequency. On the ordinary clock the sums of $(x,y)$ sorted by $r=0,1,2$ are

| $b$ | 0 | 1 | 2 | $S(0)$ |
| --- | --- | --- | --- | --- |
| 0 | $(0,-2)$ | $(-2,0)$ | $(2,2)$ | 4 |
| 1 | $(-2,0)$ | $(2,2)$ | $(0,-2)$ | $-4$ |
| 2 | $(2,2)$ | $(0,-2)$ | $(-2,0)$ | 0 |

All 46 cubic ties have $b=2$, where $S'(0)=-2$. The archive checks all 1,296 pairs, including the 386 other same-origin pairs, and the 576 shortcut comparisons. At resonance it also checks the first separating sixth term by the LVI ordered-sum formula. On the shortcut clock all 288 same-origin pairs separate at order three already.

## Two alternating tails and a cancellation

Use $a_H+i b_H=\sum_{j=0}^H 2 i^j/((j+1)(j+2)(j+3))$ and $\gamma_H=(3+2b_H)/(1-a_H)$. For $m=H+1$ the **exact** remainder is
$$
 i^m(U_m+iU_{m+1}),\qquad
 U_j=\int_0^1\frac{x^j(1-x)^2}{1+x^2}\,dx .
$$
This follows by subtracting the finite geometric sum before integration. Each tail is between half and all of the corresponding first omitted positive mass. More sharply
$$
 \frac1{(j+1)(j+2)(j+3)}\le U_j
 \le\frac1{j(j+1)(j+2)},\qquad
 \frac{U_{j+1}}{U_j}\ge\frac{j}{j+3}.
$$
The upper bound uses $1+x^2\ge2x$. For the ratio tilt $x^{j-1}(1-x)^2$ by the increasing $x/(1+x^2)$ and take its mean of $x$.

Write $L=\log 2$. If the remainder is $A+iB$, then
$$
 \delta_H=-\frac{\pi A+2L B}{1-a_H}.
$$
For even $H\ge2$ the two terms oppose, but $\pi U_{m+1}>2L U_m$ by the ratio bound. For odd $H$ they reinforce. Thus for $H\ge1$ the signs are positive at residues $0,1$ modulo four and negative at $2,3$. Height zero has negative sign. Since $a_H\le1/3$, $|\delta_H|<7/(H+1)^3$ and
$$
 H^3|\delta_H|\longrightarrow
 \begin{cases}\pi-2L & H\text{ even},\\ \pi+2L & H\text{ odd}.\end{cases}
$$
The separate signs explain why a one-term absolute error bound alone would have given a poor calibration. The reverse reading is partial. A signed shift gives a two-residue class, and at large known approximate scale the two limiting magnitudes resolve parity as well.

## The first certified change

For $|\delta|\le10^{-4}$ the checker bounds $S$ directly across different clock origins. It bounds $R$ directly on old cubic separations and $R'$ on every old tie. The respective ordinary lower bounds on absolute differences are $3.998$, $2.11$ and $89.95$. Consequently each tied pair has nonzero cubic gap at **every** nonzero detuning in this interval. At heights 0 through 41 it instead bounds the actual finite readouts for both $\delta_H$ and $-\delta_H$. Height 42 and up are inside the uniform interval. The change is already present at height zero, or at one if an imaginary channel is required. The shortcut order stays three.

All elementary functions are enclosed by 96-bit outward rounding. The calculation uses Machin bounds for $\pi$, the odd series at $1/3$ for $L$, and degree 24 Taylor sums on $[-1,1]$ with error at most $3/25!$. Powers are reduced by an integer binary shift and four squarings. A first, wider derivative enclosure at radius $1/3000$ included zero on a control. The finite prefix closes that gap. The **unrelated** frequency $2\pi/L-\gamma_H$ passes the same separation tests. Thus the split supplies no evidence for a distinguished zeta frequency.

## How much information does the multiplier return?

Classify $W$ versus $V$ from one unknown starting position. Define the separation as the least sup distance between competing pairs $(S,R)$. Independent errors bounded by less than half this distance permit a correct decision. At half, a common midpoint defeats it. Compare three ways of disclosing the context.

| Information available | Asymptotic least separation | Limiting pair |
| --- | --- | --- |
| Known small nonzero detuning of magnitude $q$ | $91.84763719\,q+o(q)$ | 30, 28 |
| Only the magnitude $q$ | $67.14355319\,q+o(q)$ | 30, 29 |
| Only $M\le H\le2M$ as $M$ grows | $0.055772478\,q_M+o(q_M)$ | 26, 34 |

Numbers are rounded. Here $q_M=(\pi-2L)/(2M)^3$. Each hypothesis may use its own permissible hidden height. This last distinction matters even with no statistical model of acquisition.

Only old ties can govern the limits. For such a pair write $u,v$ for the two derivatives of $R$ at zero. Then the displacement of competing records with detunings $x,y$ is
$$
 (-2(x-y), ux-vy) + O(x^2+y^2).
$$
The first two rows take the smallest $|u-v|$, or the smaller of this and $\max(4,|u+v|)$ respectively. For row three, opposite signs cost at least $(4-o(1))q_M$. For equal signs put $a=\min(|u|,|v|)$ and $b=\max(|u|,|v|)$. If the sup norm of the linear difference is $D$, the reverse triangle inequality gives $(b-a)\min(|x|,|y|)\le D+aD/2$. Minimize $2(b-a)/(a+2)$ across all 46 pairs. The minimum occurs with the two negative slopes $-39753.634069$ and $-40862.269182$. Give the smaller absolute slope $(b+2)/(a+2)$ times the other detuning. This attains the bound. The ratio is about 1.028, well inside the available factor eight. Even heights in a fixed residue class, rounding down from $2M$ and from $2M((a+2)/(b+2))^{1/3}$, realize both scaled limits. Uniform Taylor errors vanish after division by $q_M$. This proves the claimed integer-height asymptotic, including its lower bound.

With the **cubic alone**, an uncertainty ratio just above $1.027887642$ already allows exact confusion on a continuous, same-sign small interval. Both functions are locally invertible and the limiting matching ratio is $b/a$. The checker minimizes that ratio independently and finds the same pair. Below that limiting ratio every pair separates for sufficiently small intervals. In the discrete height window the closest allowed step in a fixed residue class is $O(M^{-4})$ in frequency by the integral bounds. Rounding the continuous solution gives a cubic gap at most $O(M^{-4})$. We do not infer equality or a lower bound of this order. Returning the multiplier restores the sharp $M^{-3}$ scale even though it never separates the pair at a common height. This is a distinction between an observation of the subject and a measurement of the law applied to it.

Three more bits per doubling suffice asymptotically in the joint measurement. The sixth derivative at the supplied resonance remains a different way to make the decision. There is no inference here from finite real precision to a price for sampling actual entire maps.
