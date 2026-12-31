# Can we tell which clock shift happened without a reference scale?

[Prediction](fiftynine/shortbands.md) · [Earlier height test](campaign59_taps.md#which-shift-occurred) · [Computation](fiftynine/shortbands.py) · [Thresholds for all three dimensions](../artifacts/campaign59/shortbands.json) · [Tests](../test_composition59_shortbands.py)

**Three settings of the radius suffice. At the matching dimension, losing direct access to the scale costs a logarithmic factor in samples. One bit from each fresh ball still attains the best possible order even against the full radius.**

The three clock interventions have the same exponent $\alpha=5/2$ near zero. Write $F(s)=\Pr(S\le s)=A s^\alpha(1-cs+R(s))$ with $R=O(s^2)$. Weighting by $S$, increasing time and selecting with a fresh radius give $c=125/42,25/6,65/12$ respectively. Assume the exponent is known. The receiver has no normalization $A$, count of rejections or calibration of the law away from zero.

## Two ways of eliminating the unknown amplitude

By the [beta identity](campaign59_taps.md#which-shift-occurred), for $a_j=(\alpha+1)/(j+\alpha+1)$ the normalized height $Q_j=\mathbb E[(1-S)^j]/(jB(\alpha+1,j))$ equals $A(1-ca_j+O(j^{-2}))$. So
\[
             \frac{1-Q_j/Q_{16j}}{a_j-a_{16j}}=c+O(j^{-1}).
\]
Absolute error $o(j^{-\alpha-1})$ in each raw moment suffices. Applying this retrospectively to the two largest [height columns](../artifacts/campaign59/taps.json) uses their ratios, in which the known normalizers of that pilot cancel.

The second method works directly with the spherical measurement $V=S U^{1/b}$ for independent uniform $U$ on $[0,1]$ in dimension $2b$. Write $H(y)=\Pr(V\le y)$. Conditioning on $S$ or integrating by parts gives
\[
 \frac{H(y)}{y^b}=1+b\int_y^1 F(s)s^{-b-1}\,ds.
\]
Let $C_i=\int_1^2 u^{\alpha+i-b-1}\,du$. Subtraction **before** fitting removes every unknown contribution from $s>2y$,
\[
 D(y)=\frac{H(y)-2^{-b}H(2y)}{y^\alpha}
     = b A(C_0-cy C_1+O(y^2)).
\]
Two adjacent bands share the middle setting. Their linear extrapolation $2D(h)-D(2h)$ estimates $b A C_0$ with error $O(h^2)$ and is bounded away from zero for small $h$. Hence
\[
 \widehat c=\frac{C_0[D(h)-D(2h)]}{h C_1[2D(h)-D(2h)]}=c+O(h).
\]
A common multiplier on the three probabilities cancels exactly. A different multiplier at each setting generally contaminates the answer. Unlike the two moment readings, these settings are directly available with the same ball instrument. Each draw uses one threshold on the squared radius.

## Sharp cost of small thresholds

Take $b=2,5/2,3$ and set $d=\min(b,\alpha)$, $L(h)=1+\mathbf1_{b=\alpha}\log(1/h)$. Use the class above with a common validity interval, $A$ bounded above and away from zero, bounded $c$ and $|R(s)|\le C s^2$. Constants in the class are fixed and broad enough for the controls below. Under these assumptions $H(h)$ has order $h^d L(h)$ by the integral identity. For a fixed small error in $c$, a sufficiently small constant times $h^{\alpha+1}$ error on each of the three probabilities suffices. The sample mean variance is at most $H(y)/n$ with $n$ independent trials at each setting. Chebyshev and a union bound give any fixed success probability below one with order
\[
                h^{-(2\alpha+2-d)} L(h)
\]
draws. This is the price at shrinking settings $y\le4h$ for **fixed** accuracy. For target error of order $h$ itself, use errors of order $h^{\alpha+2}$ instead. Multiply the draw count by $h^{-2}$.

| Observation | Fixed accuracy at small settings | Accuracy of order $h$ |
|---|---|---|
| Four-ball | $h^{-5}$ | $h^{-7}$ |
| Five-ball | $h^{-9/2}L(h)$ | $h^{-13/2}L(h)$ |
| Six-ball | $h^{-9/2}$ | $h^{-13/2}$ |
| Direct $S$ | $h^{-9/2}$ | $h^{-13/2}$ |

For the direct control use the two readings of $F(y)/y^\alpha$ in place of $D(y)$ with $C_0=C_1=1$. The settings assume exact actuation. For example relative setting errors bounded by $\eta$ perturb each ball probability by $O(\eta h^d L(h))$ since $0\le y H'(y)\le b H(y)$ almost everywhere. Setting $\eta=o(h^{\alpha+1-d}/L(h))$ suffices for vanishing error with exact population readings. This is a sufficient worst-case bound. A single common rescaling $y\mapsto(1+\eta)y$ has the much simpler effect of changing $c$ to $(1+\eta)c$ to first order in the band calculation.

## Can another measurement strategy improve the orders?

For the fixed-accuracy column allow **all** thresholds $y\le4h$ and even disclose $V$ itself there with a single overflow symbol above $4h$. For shrinking error allow the full $V$ without censoring and thresholds of every size. Use independent latent and ball draws. Several angles of the same point would convey no extra information under independent uniform directions. Repeated ball draws at a shared latent $S$ would be a different instrument.

Here are two pairs of distributions showing the orders cannot improve. For fixed accuracy take $q=1/16$, $A=1/2$ and
\[
 F_0(s)=A s^\alpha+(1-A)\mathbf1_{s\ge2q},\qquad 0\le s\le1 .
\]
On $[0,q)$ subtract $A s^{\alpha+1}$ from $F_0$. On $[q,2q)$ instead add
\[
 T=\frac{bA q^{\alpha+1}}{(\alpha+1-b)(1-2^{-b})}.
\]
Leave the rest unchanged. This is a CDF. The first piece increases, the jump at $q$ is positive, and $0<T<1-A$. The coefficients are zero and one. The moved mass cancels the constant part of the tail integral exactly. For $0<y<q$ the difference of the observed CDFs is
\[
                   H_1(y)-H_0(y)=\frac{b A}{\alpha+1-b}y^{\alpha+1}.
\]
Thus the low-radius densities differ by $O(y^\alpha)$. The baseline density is comparable to $y^{d-1} L(y)$ by integrating $b y^{b-1}s^{-b}$ against $dF_0(s)$ over $s>y$. The chi-square divergence of the censored observation from its baseline is at most
\[
 O\left(\int_0^{4h}\frac{y^{2\alpha+1-d}}{L(y)}\,dy+h^{2\alpha+2}\right)
   = O(h^{2\alpha+2-d}/L(h)).
\]
The added term pays for the overflow event. For direct observation of $S$ use its own density on the same interval, giving $d=\alpha$ with no logarithm. This fixed pair can of course be distinguished at a constant cost by probing away from zero.

For shrinking error use the same baseline but now change it **only below $h$** by
\[
                F_1(s)-F_0(s)=-A s^{\alpha+1}(h-s)_+ .
\]
The derivative stays positive on that interval for small $h$. The coefficient difference is $h$, with a uniform remainder bound $s^2$ even above $h$. The two ball laws agree from $h$ upwards. For $y<h$ the density difference is bounded by
\[
 b y^{b-1}\int_y^h s^{-b} O(hs^\alpha)\,ds
       =O(h^{\alpha+2-b} y^{b-1}).
\]
Here $b<\alpha+1$ in all three dimensions. Squaring, dividing by the baseline and integrating to $h$ gives $O(h^{2\alpha+4-d}/L(h))$ since $2b>d$. Direct observation gives $O(h^{\alpha+4})$ instead. For $n$ draws with one-draw divergence $v$, integrating the square of the product likelihood ratio gives $(1+v)^n-1$. Total variation is at most half the square root of that number by Cauchy–Schwarz. With a sufficiently small constant times the tabulated budget even the better informed observer cannot separate the pair with probability $3/4$ under equal priors. Adaptive threshold bits are functions of this experiment and independent random coins. Estimation to less than half the coefficient gap would separate the two by the nearest coefficient. This proves matching orders for fixed confidence and the indicated accuracies, including a minimax bound when the target accuracy chooses the scale.

These are class bounds, allowing other laws with the same expansion. They say nothing about the minimum cost of classifying just three fully specified clocks. A higher-order common expansion or a known law away from zero can also change the price.

## Return to the three actual interventions

| Shift | Heights 4096 and 65536 | Five-ball $2^{-8}$ | Five-ball $2^{-12}$ | Five-ball $2^{-16}$ | Target |
|---|---:|---:|---:|---:|---:|
| Weight | 2.93019 | 2.43734 | 2.93193 | 2.97336 | 2.97619 |
| Time | 4.10381 | 3.42280 | 4.10597 | 4.16279 | 4.16667 |
| Selection | 5.32526 | 4.38005 | 5.32802 | 5.41097 | 5.41667 |

At $2^{-8}$ the nearest-coefficient rule mistakes time for weighting and selection for time in **each** dimension. Both smaller spacings classify all nine combinations correctly. The largest disagreement in the estimated coefficient between 64 and 96 quadrature nodes is below $6.1\cdot10^{-6}$. These are numerical population checks. No samples at these tiny probabilities or rigorous quadrature bounds are claimed.

The [mixed-chart inverse](campaign59_rayscan.md) supplies a return question. Apply this same two-band cancellation on each coordinate of a scale rectangle, then normalize by its leading cell before comparing mixed entries. An unknown multiplier common to the rectangle cancels. Row-dependent multipliers survive vertical differencing, so transporting the same gain between settings is itself a measurable hypothesis.

## Remove the penalty by moving the restart

[Second intervention](fiftynine/doubleball.py) · [Paired and fresh probabilities](../artifacts/campaign59/doubleball.json)

**Two independent points inside the same hidden ball attain the direct observation rates in every row.** Keep one bit, that both squared radii fall below $y$. Conditional on $S$ this has probability $\min(1,(y/S)^{2b})$. Thus all the upper proofs apply with $2b$ in place of $b$. Now the receiver exponent strictly exceeds $\alpha$ in each case. The cost per trial is one fresh latent draw and two fresh ball placements. Reusing the point as well gives the old probability. Restarting both draws gives $H(y)^2$ and no improvement over seeing the two independent answers. This distinction also applies to [the selection controls](campaign59_greencal.md).

For shrinking error, complete knowledge of the latent variable lets the observer simulate the entire pair. The direct lower bound therefore applies. For fixed error at small settings, grant the two actual censored radii up to $z=4h$. Use the first lower-bound pair with compensation for **one** exponent $b$. Among outcomes with both radii small, the maximum has distribution function $H_{2b}$ up to $z$. Its index is uniform and the smaller divided by the maximum has distribution function $v^b$ independently. Conditional rescaling gives these facts for every $S$, so mixing over $S$ preserves both. For the two laws, density differences of the maximum at $y<z$ are bounded by
\[
 O\left(y^{2b-1}\left(1+\int_y^q s^{\alpha-2b}\,ds\right)\right)=O(y^\alpha)
\]
because $2b>\alpha+1$. The baseline density is comparable to $y^{\alpha-1}$. This part contributes $O(h^{\alpha+2})$ divergence.

For either specified index alone small, its value divided by $z$ has the same conditional power law $v^b$ since $S>z$. Each such cell has mass $H_b(z)-H_{2b}(z)$, bounded below by a constant times $z^\alpha$ by taking $2z<S<3z$. Its change is $O(z^{\alpha+1})$ by the compensated single and the maximum calculations. The remaining cell tends to mass one. Together the cells give the matching bound even if two different thresholds are chosen adaptively within each pair. The improvement at dimension five comes from a second conditional placement before restart. Charging an extra bit at a fixed point cannot buy it.

The paired five-ball estimates at $2^{-8}$ are 2.47721, 3.47809 and 4.45408. The same six coarse failures remain across dimensions, and all eighteen finer classifications are correct. Two quadrature orders differ by under $6\cdot10^{-10}$. Applying an independent common gain of 0.73 changes no coefficient by as much as $10^{-8}$. The change of sampling rate does not remove a finite-spacing bias.
