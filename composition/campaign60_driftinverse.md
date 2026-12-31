# LX · Inverting a fractional shift with a persistent threshold

[Main comparison](campaign60_drift.md) · [Code](sixty/driftinverse.py) · [Quadratures, costs and samples](../artifacts/campaign60/driftinverse.json) · [Tests](../test_composition60_drift.py) · [LIX calibration](campaign59_calibration.md)

The result depends on what survives from one report to the next. With independently renewed binary readings the calibrated fractional inverse has a critical cost $(\log n)/\sqrt n$. Keeping the same hidden scale **and** uniform rank across the queried heights gives a sharp cost $\sqrt{(\log n)/n}$. The controller can recover the useful length by comparisons of finite expected cost. Returning this inverse to the three old clocks gives a second result. The first difference of two high moments is stable at a shift where each separately inverted high moment has infinite variance on a single stream.

## What is purchased?

Put $y=1-x$. The hidden law $\mu$ is a subprobability on $[0,1]$ with $\mu(y\le t)\le Kt^\alpha$ for fixed $K,\alpha>0$. Missing mass gives a cemetery outcome. The target is $f(1)=\int x\,d\mu$. At a renewal draw $x$ and an independent uniform $U$, both hidden. For any requested nonnegative integer $j$ the answer is
$$
 B_j=\mathbf1_{\{U\le y^s x^j\}},\qquad s>0,
$$
with all answers zero at the cemetery. Only the bits are disclosed. Their individual means are exactly the [old shifted heights](campaign59_calibration.md#binary-samples-instead-of-prescribed-errors). Charge each call. Separately buy up to $m$ independent calibration bits of mean $f(0)=\mu([0,1])$. Let $n$ cap the shifted calls, including the first at each renewal. Arbitrary adaptive queries, restarts and independent private coins are allowed. A shared uniform across different renewals would change this experiment.

### Sharp mean absolute error

For $k=0,1$ put
$$
 R_k(n)=
 \begin{cases}
 n^{-1/2} & s<\alpha+2k,\\
 \sqrt{\log(2+n)/n} & s=\alpha+2k,\\
 n^{-(\alpha+k)/(\alpha+s)} & s>\alpha+2k .
 \end{cases}
$$
Then the minimax order, for positive $n$, is
$$
 \boxed{\quad \min\{R_0(n),\ R_1(n)+m^{-1/2}\}.\quad}
$$
Take the second term infinite if there is no calibration. Exact knowledge of the mass removes $m^{-1/2}$. The lower bound with exact calibration applies to a fixed interior total, or to probability laws when the tail constant admits them, by putting common extra mass at $x=0$. At $s=\alpha+2$ one needs order $n/\log n$ reference bits to reach the best order, though they can come from the same overall linear budget. At $s=\alpha$ even this calibrated improvement from $\sqrt{\log n/n}$ to $1/\sqrt n$ requires order $n$ reference bits.

**Proof of attainment.** Write $L$ for the number of initial ones, so $B_j=\mathbf1_{L>j}$. With $\beta=\alpha+s$,
$$
 \Pr(L>j)=\int y^s x^j\,d\mu\lesssim (1+j)^{-\beta}.
$$
For example split into $y\le 1/(1+j)$ and successive doubling bands, using $x^j\le e^{-jy}$. Exponential search at $0,1,3,7,\ldots$ then bisection recovers a clipped $L$ in $O(1+\log(1+L))$ calls and $O(1+\log^2(1+L))$ summed address digits. The charges have uniformly bounded second moments. Use a sufficiently small fixed multiple of $n$ independent streams. By Chebyshev the chance that the total exceeds $n$ is $O(1/n)$. Truncate the procedure on overflow, and clip its estimate to $[0,1]$. This gives the hard cap. The same argument works if positive fixed costs for renewal and binary height digits are included. A protocol paying a fixed maximum address width on each report is different.

For $s>k$ expand $(1-z)^{-(s-k)}=\sum a_i z^i$. For $k=0$ estimate $f(1)$ with $\sum_{i<J}a_i B_{1+i}$. For $k=1$ estimate $f(0)-f(1)$ with $\sum_{i<J}a_i B_i$. The untruncated expectations follow immediately from the series. In either case the tail bias is $O(J^{-\alpha-k})$ since $a_i\lesssim(1+i)^{s-k-1}$. On one stream the sum is bounded by $C(\min(L,J))^{s-k}$. Thus the second moment is bounded by
$$
 C'\left(1+\sum_{j=1}^J j^{2(s-k)-1-\beta}\right).
$$
Take $J=\lceil n^{1/\beta}\rceil$. Averaging gives $R_k$. For $s\le k$ the power series for $(1-z)^{k-s}$ is absolutely summable, with just the constant for equality. Use the full finite run of ones and a bounded estimate. For $k=1$ subtract from the mean of the paid reference bits.

**Proof of necessity.** Give a stronger reply at every new stream. If $B_0=1$, reveal $y$ as well. If it is zero, return a failure. The success measure is $y^s d\mu$. This observation simulates *all* heights since conditional on success and $y$ the quotient $U/y^s$ is uniform. There are at most $n$ such observations, regardless of adaptivity.

Use one or several scales $t\le1/2$ separated by factors of four. For the $k=0$ test put positive base mass $c t^\alpha$ at $y=t/3$ and perturb it by $d_t$. For the $k=1$ test put this base at $t/3,2t/3$ and perturb by $d_t,-d_t$. Use a common fixed small mass at $y=1$, keeping the calibration mean uniformly inside $(0,1)$ and the stronger experiment's failure probability bounded below. Small fixed $c$ and $0\le d_t\le ct^\alpha/2$ meet the tail constraint by geometric summation. The $k=1$ total is unchanged. The target differences add with one sign and are comparable to $\sum t^k d_t$.

The one-stream chi-square divergence from the base is at most
$$
 C\sum t^{s-\alpha} d_t^2 .
$$
This follows by dividing squared success discrepancies by their base masses. Cauchy–Schwarz bounds the change in failure by the same order. For $s<\alpha+2k$ take one fixed scale and perturb by a small multiple of $n^{-1/2}$. Above the threshold take one scale comparable to $n^{-1/\beta}$ and a small multiple of $t^\alpha$. At equality use $M\asymp\log n$ scales down to $n^{-1/\beta}$ with
$$
 d_t=c'(nM)^{-1/2}t^{-k}.
$$
The sum of divergences over $n$ streams remains small and the target differences have order $R_k$. At $k=0$ scale all perturbations down together if necessary to make the mass change at most a small multiple of $m^{-1/2}$. This gives the second lower bound $\min(R_0,m^{-1/2})$ in addition to $R_1$. The product likelihood second moment is bounded by the exponential of the sum of the one-observation divergences. Choose constants small so the overlap stays uniformly positive, then apply the two-target absolute-error bound. The larger of the two lower bounds agrees with the displayed order up to constants.

### Actual comparisons with paid calibration

Use mass $3/4$ and $y=V^2$ for a uniform $V$, so $\alpha=1/2,s=5/2$. This gives $f(1)=1/2$ and
$$
 \Pr(L>j)=3/[4(j+1)(j+2)(j+3)].
$$
The generator implements the law of the whole answer vector by a single uniform **rank per stream**. It compares an upper endpoint on a $2^{52}$-cell grid to integer floors of these tails. No hidden rank is used in the estimator. This implements the correlated observation exactly up to the displayed grid. The positive inverse weights make the mean rounding allowance at most $\sum_{i<J}a_i/2^{52}$, below $10^{-12}$ in both rows. A separate independent Bernoulli reference is bought using the same sample budget convention.

| Streams | Clip $J$ | Shifted calls | Address digits | Reference calls | Estimate | Ideal bias | Ideal standard deviation |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 32,768 | 32 | 39,402 | 48,196 | 6,553 | .513547 | .002878 | .010096 |
| 262,144 | 64 | 315,014 | 384,906 | 43,690 | .500380 | .001058 | .004067 |

The digit count uses ordinary binary for $j+1$, with boundaries supplied by the call protocol. The two rows run a fixed number of streams and report the resulting bills. The cap argument above is separate. The ideal variances use the complete clipped length distribution, including off-diagonal covariance between heights. These random replays check implementation and scale. The theorem is independent of them.

## Returning the inverse to the original Gamma clock

Use $y=S=T^2$, $x=1-S$, with a fresh radial exponential after any selection. Keep the three [actual interventions](campaign59_taps.md#which-shift-occurred). Their small-$s$ probabilities have form
$$
 F(s)=A s^\alpha(1-cs+O(s^2)),\qquad
 \alpha=5/2,\qquad c\in\{125/42,\ 25/6,\ 65/12\}
$$
for weighting the time-three law by $S$, increasing time to five and selecting once at time three respectively. The letter $s$ here is the CDF argument. The shifted observation now has exponent $\alpha$ itself.

For the ordinary Gamma control $F(s)=s^d$ weighting by $S$ and renormalizing gives $s^{d+1}$ by integration, exactly the Pascal forward difference of the moments. For the original clock this substitution is false already in the second term. If the successful exponential is **reused** in forming $T$, then $S=X/(X+E)\ge1/2$ and $\mathbb E x^h\le 2^{-h}$. This case cannot obey the three-term comparison protocol.

### What changes when two heights share a rank?

Write $M_h=\mathbb E x^h$. Let $a_j$ now be the coefficients of $(1-z)^{-\alpha}$. One shifted stream estimates $M_h$ with $U_h=\sum_{j\ge0}a_j B_{h+j}$. It is unbiased but has infinite second moment. Indeed $\Pr(L>j)\asymp j^{-2\alpha}$ by the positive CDF leading term and $U_h\asymp L^\alpha$ for $L\gg h$.

Buy a single stream and compute $U_h-U_{2h}$ on it. If $h<L\le4h$ the difference is at most $C h^\alpha$. Above $4h$ only $h$ coefficients near $L$ remain and the bound is $ChL^{\alpha-1}$. Summing the tail gives
$$
 \sup_{h\ge1}\mathbb E (U_h-U_{2h})^2<\infty .
$$
The bound also holds when both sums are clipped to the same $J$ terms, by monotonicity of the cumulative sum in the available length. Independent copies would not cancel this tail in the individual inverses.

There is a reverse transfer. If only one shifted bit per stream can be bought, **subtract the coefficient lists before sampling**. The weight $w_j$ at height $j$ is $a_{j-h}-a_{j-2h}$, with negative indices giving zero. It is nonnegative here. Between $h$ and $4h$ it is $O(h^{\alpha-1})$. Afterwards $w_j=O(hj^{\alpha-2})$ by the coefficient recurrence. Hence $\sum w_j(1+j)^{-\alpha}=O(1)$. Randomize the height proportionally to these terms and divide the bit times $w_j$ by its sampling probability. Since $\mathbb E B_j=O((1+j)^{-2\alpha})$ the second moment is uniformly bounded. This is a one-bit price with a random address of order $\log h$ expected digits. One may use a dyadic envelope in place of exact probabilities. The log saving does not require persistent samples once the target itself is a band.

### Recovering the second coefficient without the amplitude

With $K_d(h)=d\,B(d,h+1)$ for Euler's beta function, define $A_h=K_\alpha(h)-K_\alpha(2h)$ and $C_h=K_{\alpha+1}(h)-K_{\alpha+1}(2h)$. Integrating the CDF gives
$$
 D_h=M_h-M_{2h}=A(A_h-cC_h+O(h^{-\alpha-2})).
$$
The ratio $r=D_h/D_{2h}$ cancels the leading amplitude, including a common recording gain. Use
$$
 \widehat c=\frac{A_h-r A_{2h}}{C_h-r C_{2h}}.
$$
The denominator has order $h^{-\alpha-1}$ since the two orders of the beta functions have different dyadic ratios. Thus the population error is $O(1/h)$ with full inversion. With bounded second moments, a sufficiently large multiple of $h^{2\alpha+2}$ streams suffices for fixed accuracy and fixed confidence when $A$ is bounded away from zero and $h$ is sufficiently large, by Chebyshev on each difference. This is an upper bound. It can be a very large number of calls.

For finite $J$ the negative-binomial sum gives
$$
 \sum_{j<J}a_j\,\mathbb E(S^\alpha x^{h+j})
        =\mathbb E[x^h I_S(\alpha,J)],
$$
where $I$ is the regularized incomplete beta function. This identity follows by differentiation of the finite sum after multiplication by $S^\alpha$. In a difference the discarded mean is $O(h J^{-\alpha-1})$. Indeed $x^h(1-x^h)\le hS$. Represent $1-I_S$ by an independent beta variable exceeding $S$, use the CDF upper bound and take its $(\alpha+1)$st moment. Use $J=\lceil h^{3/2}\rceil$ for **both** differences, giving a vanishing coefficient error $O(h^{-3/4})$ in addition to the expansion remainder.

### A paid gain test at the original heights

The following table uses shifted populations evaluated by quadrature. A common gain gives the same column as the truncated calculation. The separate errors multiply the two positive **recorded bands** independently by factors in $[1-10^{-5},1+10^{-5}]$. They do not model a displaced membership threshold or a different gain for every shifted height.

| $h$ | Law | Full inverse | Finite $J$ | Range under separate gains | Fractional bits for nearest limit |
|---:|---|---:|---:|---:|---:|
| 256 | Weight | 2.25030 | 1.39367 | 1.39106–1.39628 | 7 |
| | Time | 3.16250 | 2.31911 | 2.31655–2.32166 | Already wrong |
| | Select | 4.03981 | 3.20893 | 3.20643–3.21144 | Already wrong |
| 4,096 | Weight | 2.90792 | 2.71216 | 2.66999–2.75432 | 13 |
| | Time | 4.07299 | 3.87745 | 3.83536–3.91955 | 14 |
| | Select | 5.28036 | 5.08507 | 5.04305–5.12709 | 14 |
| 65,536 | Weight | 2.97174 | 2.94282 | 2.26656–3.61903 | 17 |
| | Time | 4.16057 | 4.13165 | 3.45546–4.80780 | 17 |
| | Select | 5.40772 | 5.37880 | 4.70269–6.05487 | 17 |

“Nearest limit” classifies by the closest of the three asymptotic $c$ values before seeing the intervention. For a boundary midpoint $c_*$ take $r_*=(A_h-c_* C_h)/(A_{2h}-c_* C_{2h})$. The critical relative tolerance is $|r-r_*|/(r+r_*)$ on the correct side. Use the nearer obstruction and require $2^{-b}$ strictly smaller. At 65,536 each law misses this test at some permitted separate gain.

A distinct question asks only to identify one of the three **finite** laws with an arbitrary unknown positive overall amplitude. Use the ratios $r_i$ predicted by the installed inverse. Independent gains of bound $\eta$ expand $r_i$ to the interval with factors $(1\pm\eta)/(1\mp\eta)$. Adjacent positive ratios $r_i>r_j$ meet at $(\sqrt{r_i}-\sqrt{r_j})/(\sqrt{r_i}+\sqrt{r_j})$. If one gain is bought exactly, the boundary becomes $(r_i-r_j)/(r_i+r_j)$ whether the first or the second is bought.

| Height | Both unknown, excluded endpoint in ppm | One unknown, excluded endpoint in ppm |
|---:|---:|---:|
| 256 | 1,758.54 | 3,517.07 |
| 4,096 | 138.30 | 276.61 |
| 65,536 | 8.79050 | 17.58099 |

Thus at the highest date **one ideal gain reference** changes the 10 ppm template decision. At the coarsest date all templates separate even though two estimates fail the nearest-limit test. The paid reference here applies to a band, whereas the paid Bernoulli calibration earlier observes the actual total of the input law. They answer different questions.

### Checks and limits

Run `python -B -m composition.sixty.driftinverse --out /tmp/driftinverse.json`. The positive comparisons use the [LVIII transform](campaign58_radial.md#inputs-and-source-checks) computed independently by integration by parts. With $z=\sqrt{3t/4}$ the exponent is
$$
 \Psi(t)=\gamma_E+\log z-\cos z\,\mathrm{Ci}(z)
               +\sin z\,(\pi/2-\mathrm{Si}(z)).
$$
Use $t=(1-S)/S$ for the CDF, the transform difference for fresh selection, and $S F_3(S)-\int_0^S F_3(v)\,dv$ for weighting. Common normalizations cancel. Integrate the CDF for a full moment at $S=1-\exp(-v/h)$. For the discarded band integrate by parts at $S=1-\exp(-v/J)$, differentiating both the band and the incomplete-beta tail. The 64- and 96-node outer quadratures on $v\in[0,60]$ differ by less than $6\cdot10^{-7}$ in the finite coefficient results. These are numerical checks with no certified quadrature remainder. The original-clock estimates use population probabilities. The paid stochastic records above use the exactly specified power-law control, not a claim to have acquired $h^7$ original-clock samples.
