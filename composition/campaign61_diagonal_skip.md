# LXI · When the third Pascal purchase jumps to the last height

[Explore the measurements](context/pascal/index.html) · [Forecast](sixtyone/diagonal.md#coming-back-from-high-noise) · [Convergence and minimax contract](campaign61_diagonal_pi.md) · [Calculations](sixtyone/diagonal_skip.py) · [Exact certificates](../artifacts/campaign61/diagonal_skip.json) · [Checks](../test_composition61_diagonal_skip.py)

**Give the reader access to 16 odd Pascal heights, with each moment perturbed by at most 13% of the hidden integral. Heights 1, 3 and 31 suffice for the best worst-case guarantee of all 16. Every optimal adaptive reader must request all three on some run.** In this example a context specifying the maximum height selects the first new height to buy, even when the cost of a probe is independent of its address.

Use the earlier moment experiment. The observer knows $m_j=\int t^j\,d\mu$ for an unknown positive law on $[0,1]$ only through noisy reports. Bound each noise by $\delta L$ where $L=\int(1+t)^{-1}d\mu>0$. Minimize the maximum relative error in $L$. A request at index $j$ costs the Pascal height $2j+1$ in the sense of an address on the tetrahedron. Here purchases are counted equally and no earlier address is prerequisite. The particular law $t=x^2$, $d\mu=x(1-x)^2dx$ gives $\pi=3+2L$. Knowing that law in advance is a different experiment.

## The high-noise boundary for any menu

Let $n=N-1\ge2$ be the largest allowed index, and write
\[
  \Delta_n(x)=\left(\frac32+\frac{2-x+2/(1+x)}{x-x^n}\right)^{-1},
  \qquad d_n=\Delta_n(1/2).
\]
**One can ignore every index above one exactly when $\delta\ge d_n$.** The sequence $d_n$ increases strictly to $6/43$. Consequently if $\delta\ge6/43$, even an unlimited choice of additional heights has no value beyond 1 and 3. Below $6/43$ some finite height gives strict improvement over those two, together with them.

Moving downward from $d_n$, there is an interval with optimal support exactly $\{0,1,n\}$. Define $x_n$ as the unique root on $(0,1/2)$ of
\[
 (2n-1)(1-2x)=2-D_n(x),\qquad D_n(x)=nx^{n-1}+(n+1)x^n .
\]
Then the entire open interval is guaranteed from $\Delta_n(x_n)$ to $d_n$. Both boundary formulas below also achieve the optimum at their endpoints. Here are representative noise fractions. Rational bisection in the record brackets $x_n$ to $2^{-53}$.

| Available heights | First new height | Lower end | Upper end |
|---:|---:|---:|---:|
| 3 | 5 | 0.06349206 | 0.07792208 |
| 4 | 7 | 0.08673294 | 0.11042945 |
| 8 | 15 | 0.11708918 | 0.13780532 |
| 16 | 31 | 0.12940169 | 0.13952815 |
| 32 | 63 | 0.13471424 | 0.13953488 |
| 256 | 511 | 0.13895690 | 0.13953488 |

For example at noise $1/8$, access to the four consecutive heights through 7 still gives the two-reading answer. Allow height 9 and the optimum strictly improves. Thus requiring a prefix before buying the next height can waste readings even at a fixed date.

## The three coefficients

Choose $x\in[x_n,1/2]$ with $\delta=\Delta_n(x)$. The numerator $2-x+2/(1+x)$ decreases strictly while $x-x^n$ increases. Also $D'_n(1/2)=n(3n-1)2^{1-n}\le6$ and is strictly less than $4n-2$ even at $n=2$. This proves uniqueness of $x_n$ by the endpoint signs. Put
\[
 \lambda=\frac{1-2x}{2-D_n(x)},\qquad
 F(t)=t(1-t)-\lambda(2t-t^n(1+t)),\qquad
 B=\frac2{4(1-\lambda)+F(x)}.
\]
Use the three coefficients
\[
             (q_0,q_1,q_n)=(2B(1-\lambda),-B,\lambda B).
\]
The far coefficient is **positive**, even for an odd index where the original alternating sum had a minus sign. In particular these laws need not be randomized stopping depths of the original series.

Indeed $0\le\lambda\le1/(2n-1)$, $F(0)=F(1)=0$, $F'(0)>0$, $F'(x)=0$ and $F'(1)\le0$. Convexity of $F'$ gives the maximum of $F$ at $x$ and nonnegativity on the interval. The residual is $E-BF(t)$ with $E=BF(x)/2$, hence has equal extrema $+E,-E,+E$ at $0,x,1$. Worst error is exactly
\[
                         V=E+\delta B(3-\lambda).
\]


## A pair that fools any receiver

It is convenient to give measures in units of $d\mu/(1+t)$ so their total mass is the target value. Use the positive-side measure $P$ on $0,1$ with masses $c_0,c_2/2$ and the negative-side measure $Q$ on $x$ with mass $c_1/(1+x)$, where
\[
 c_1=2\delta/(x-x^n),\quad c_2=xc_1-\delta,\quad
 c_0=\delta+c_1-c_2.
\]
These masses are positive and sum to one by the definition of $\Delta_n$. The true moment differences $m_j(P)-m_j(Q)$ are $\delta$ at zero and $c_2-c_1x^j$ for $j\ge1$. The latter increase strictly from $-\delta$ to $+\delta$ at $n$. Thus the allowed boxes meet in a common record. For any one answer the relative error on one of the two laws is at least their target difference, since the targets sum to one. Integrating the signed residual gives that difference exactly $V$. This proves optimality without restricting the decoder. The unused moments have strict slack. For a linear optimizer equality therefore forces zero coefficients there and the same three alternating extrema. The residual conditions at the endpoints and stationarity at $x$ give the coefficients above uniquely.

At $x=1/2$ the formula is the ordinary two-reading cosine optimum, $q=(16/17,-8/17)$. Up to noise $3/13$ interpolate the signed witness at this upper end with the [first two-reading threshold witness](campaign61_diagonal_pi.md#a-sharp-noise-threshold-with-no-restriction-on-the-decoder). At $3/13$ the latter has $c_2=0$, so all later moment gaps have magnitude at most $\delta$. Both the upper guarantee and these witnesses interpolate linearly. Thereafter the moving two-point certificate through $2/5$ has its negative mass at $b/2\le1$ and all later moment gaps are at most the first. The same holds for the one-reading regime through noise one, beyond which estimating zero suffices. At the limit $d_\infty=6/43$ the same witnesses work for all moments, using $x=1/2$ and replacing $x^n$ by zero. Every bound here holds simultaneously on the unused addresses.

Just below $d_n$ the optimal third coefficient is nonzero and the improvement strict. For every smaller noise the gain persists. Fix any strictly improving three-term law in the displayed interval at a higher noise. At $d_n$ it cannot beat the two-term law. The difference of their guarantees is affine in the noise, with the two-term law optimal among the first two readings throughout $[0,d_n]$. Thus the strict improvement extends down to zero.


## Even an adaptive reader has to visit those three heights

Fix a point in the open interval. We construct **one prospective record** such that omitting any one of the three named coordinates still allows two indistinguishable histories with risk strictly greater than $V$. Histories may differ between omissions. Use the record at the touching point on each of $0,1,n$ and midway inside the overlapping intervals on every other coordinate. Keep the point $x$ and laws $P,Q$ from above.

1. If zero is omitted, add a small amount of mass to $P$ at zero. The other moments stay fixed and their error allowances strictly grow. In $Q$ move a small amount of its mass to a mixture of the endpoints, with fraction $u$ at one satisfying $x^n(1+x)<2u<x(1+x)$. This lowers $m_1$ and raises $m_n$, giving strict feasibility at the formerly tight coordinates. The target ratio strictly increases.
2. If one is omitted, shift a small amount of $P$ from one to zero, reducing both remaining tight moments. Move $Q$ from $x$ to $x+\epsilon$ while reducing its mass by $\epsilon^2$. Both moments increase to first order since their derivatives are positive. Again the retained record lies strictly inside both boxes and the target ratio strictly increases.

Here the ratio means target difference over target sum. Thus both obstructions persist in a neighbourhood of the record. For the third omission **move the record** inside that neighbourhood. Choose $z$ slightly above $x$ but below $1/2$. Require just the same gaps $+\delta,-\delta$ at zero and one, holding the total target sum equal to one. The new negative mass on $z$ and the new positive mass at one are
\[
               W=\frac{2-3\delta}{4+z-z^2},\qquad
               P_1=\frac{(z+z^2)W-\delta}{2},
\]
with positive mass $1-W-P_1$ at zero. Use the new touching records at indices zero and one, leaving the rest unchanged. The inactive constraints remain feasible by continuity. Since $W$ has strictly decreased, the new risk lower bound $1-2W$ is strictly higher. This defeats any answer overlooking $n$.

Respond along this single record. Until all three required addresses have been requested there are compatible full histories. A procedure guaranteeing $V$ cannot yet stop. At the request of the last required address take any legal history matching the preceding replies and continue on it. This proves necessity on an actual run even if the full prospective record would have been impossible. The argument concerns guaranteed error and the recorded moments. Re-reading a coordinate can always return the same error. A randomized rule with only an expected guarantee is outside this conclusion.

The [script](sixtyone/diagonal_skip.py) constructs exact rational transcripts for seven menus through height 31, taking $x=1/2-1/(8n)$. It checks every retained coordinate in all three omission experiments. The strict lower margins and the value on the specific Pascal measure are archived separately.

## All noise levels for three available heights

For $n=2$ the endpoints are $x_2=1/3$ and $1/2$, and the noise thresholds are $4/63$ and $6/77$. At the first end the polynomial agrees with the three-reading stretch at $b=4/3$, whose extrema are $0,1/3,1$ on the measured interval. Both have a stationary right endpoint. Thus the [three-reading cosine regime and stretch](campaign61_diagonal_pi.md#the-first-change-of-shape) cover everything up to $4/63$, the present family goes to $6/77$, and the two- and one-reading laws cover the rest. The exact calibration diagram is complete at three heights.

For larger menus the intermediate regime between the low-noise stretch and the three-address law is open. The next test is to let the right endpoint move into the interval when $F'(1)$ reaches zero and predict which formerly slack moment becomes tight first. A numerical gain on the particular sequence for π and an improved worst guarantee for arbitrary measures should continue to be recorded separately.
