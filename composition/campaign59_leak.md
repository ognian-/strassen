# How rarely can the second point share its scale?

[Prediction](fiftynine/leak.md) · [Paired measurement and proof](campaign59_shortbands.md) · [Green intervention](campaign59_greencal.md) · [Populations](../artifacts/campaign59/leak.json) · [Calculation](fiftynine/leak.py) · [Tests](../test_composition59_leak.py) · [Interactive controls](context/driver/bands.html)

The [three-threshold method](campaign59_shortbands.md) measures the second coefficient $c$ of a hidden distribution
\[
 F(y)=A y^\alpha(1-cy+O(y^2)),\qquad \alpha=5/2.
\]
Use the same class and the same two accuracy contracts. Put $b=2,5/2,3$ for ball dimensions four through six. One observation at squared threshold $y$ has success probability $H_b(y)=\mathbb E\min(1,(y/S)^b)$.

A trial may now take two points. With a fixed unknown probability $\rho$ the points have the same hidden squared scale $S$. Otherwise they have independent scales. In either case place the points independently within their balls. The choice of reuse is independent of all scales and draws and refreshed every trial. A single bit reports both hits at a common threshold. Allow single-point trials and fully restarted pairs too. No trial gives access to another trial's latent variables.

**The first improvement in dimension four occurs on the scale $\sqrt h$ of the probability of sharing. In dimension five the scale is $1/(1+\log(1/h))$. In dimension six no improvement in order is possible.** More precisely, for a known guarantee $\rho\ge r\ge0$, let $P(h)=h^{\min(b,\alpha)}(1+\mathbf1_{b=\alpha}\log(1/h))$. The sharp worst-case numbers of trials up to constants are

| Desired accuracy at fixed confidence | Cost |
|---|---|
| Small constant error, all settings at most $4h$ | $\displaystyle\frac{h^{-\alpha-2}}{r+h^\alpha/P(h)}$ |
| Error of order $h$, settings unrestricted | $\displaystyle\frac{h^{-\alpha-4}}{r+h^\alpha/P(h)}$ |

The two experiments use at most two points apiece, so counting points instead changes only constants. To improve the order the guarantee must dominate the transition scale. Any fixed positive lower bound already buys the direct-scale order in all three dimensions. The result is uniform over the allowed remaining laws. In particular it uses no supplied rejection counts.

## What to subtract

The joint probability is $J=\rho H_{2b}+(1-\rho)H_b^2$. Measure an independent pair with a guaranteed restart to obtain the baseline $H_b^2$. The population difference is $\rho(H_{2b}-H_b^2)$. Apply the three-setting formula for exponent $2b$ to that difference.

* In dimensions five and six, $H_b^2=O(y^5(1+|\log y|)^2)=o(y^{\alpha+2})$.
* In dimension four, direct integration gives $H_2(y)=K y^2-4A y^{5/2}+O(y^{7/2})$. Consequently $H_2^2=K^2y^4+O(y^{9/2})$. The difference at $y,2y$ with multiplier $2^{-4}$ **annihilates the entire first term**. This cancellation is necessary for the uniform shrinking-error conclusion from this argument.

In all three cases the residual bias in $c$ is $O(h)$, uniformly after canceling $\rho$. For fixed positive $\rho$ bounded away from zero the same argument works on $J$ alone. The extra subtraction is useful for vanishing guarantees.

## Paying for both measurements

Use the single-point estimator if $r\le h^\alpha/P(h)$. Otherwise estimate the contrast at each setting, paying equally for the mixed trials and the fresh comparison. At $h,2h,4h$ each difference of sample means has variance at most
\[
                 O((\rho h^\alpha+P(h)^2)/n)=O(\rho h^\alpha/n).
\]
Indeed $P(h)^3=O(h^{2\alpha})$ in the three dimensions. At the second price in the table a sufficiently large constant therefore suffices for error a small constant times $\rho h^{\alpha+2}$ with fixed high probability. Use the first price for $\rho h^{\alpha+1}$. These are exactly the tolerances of the band ratio. Shrinking the probe scale by a constant permits any desired constant in the shrinking accuracy bound. The actual probability $\rho$ need never be estimated.

For the converse take $\rho=r$. Even reveal the coin and supply both complete radii, censored at $4h$ for the first contract. Use exactly the [same two alternatives for the single and paired bounds](campaign59_shortbands.md#can-another-measurement-strategy-improve-the-orders) at the given $b$. For the fixed contract a shared trial costs the two hypotheses at most $O(h^{\alpha+2})$ chi-square divergence. In a fresh pair the divergence is at most $O(h^{2\alpha+2}/P(h))$ by the product rule. With the coin disclosed the divergences average. For the shrinking contract both bounds gain the same factor $h^2$. Any choice of trial has this uniform conditional bound up to constants. Iterating conditional expectation on the squared likelihood ratio gives at most $(1+v)^n$ for $n$ adaptive trials if $v$ bounds each divergence. The same two-law test proves both lower bounds.

## Which part of the clock stayed fixed?

A different physical rule shares just the positive clock value $X$, drawing two independent exponentials $E_i$ to give scales $X/(X+E_i)$. This applies to the time and selected laws with fresh exponentials. The estimator then sees a **different coefficient**. To see it let $T_i=U_i^{1/b}$ for independent uniforms, $F$ the single latent CDF and $\mathcal L$ the Laplace transform of $X$. Conditional independence gives joint probability
\[
  \mathbb E\,\mathcal L\!\left((T_1/y-1)_++(T_2/y-1)_+\right).
\]
For $b=5/2,3$ set $W=T_1+T_2$. On $W\ge4y$ with both $T_i>y$ the integrand is $F(y/(W-y))$. Expansion gives
\[
       A y^\alpha \left(M_\alpha-(c-\alpha)y M_{\alpha+1}+O(y^2)\right),\qquad
       M_p=\mathbb E W^{-p}
           =\frac{2b^2}{2b-p}\int_0^1\frac{t^{b-1}}{(1+t)^p}\,dt .
\]
For the last identity order the two $T_i$ and divide the smaller by the larger. The expansion is integrable since $2b>\alpha+2$. The thin region $W<4y$ contributes $O(y^{2b})$, also for the integrated leading terms. If one $T_i\le y$ while the other is $s\ge3y$, the CDF argument becomes $y/s$ instead. For these actual smooth Laplace laws the density near zero is $O(s^{\alpha-1})$ in its own argument. Indeed $-\mathcal L'(t)\le C\mathcal L(t/2)/t$ by bounding $u e^{-u/2}$, then differentiate $F(y)=\mathcal L(1/y-1)$. Thus clipping changes the integral by at most
\[
 O\left(y^{\alpha+1+b}\int_{3y}^1 s^{b-\alpha-2}\,ds\right)=O(y^{2b}).
\]
Insert the two powers into the $2b$ band ratio. Calling the integral in $M_p$ above $I_p$, the limiting answer is $(c-\alpha)I_{\alpha+1}/I_\alpha$. It lies strictly between $(c-\alpha)/2$ and $c-\alpha$ for both shifts. Intermittent sharing of the whole scale and consistent sharing of just the clock can therefore be separated by these observations. This last result is analytical and assumes the exponential mechanism.

## Return to actual readings

The [108 population comparisons](../artifacts/campaign59/leak.json) reuse the two earlier quadratures with weights $1/2,1/4,1/16,1/256$. At $h=2^{-12}$, four-ball selection at $1/256$ is the only missed classification of 36 before subtraction. The raw estimate 4.74417 selects the time shift. Subtraction gives 5.33527 and correctly selects the intervention. All 36 finer cases pass with or without subtraction. The contrast changes by less than $10^{-7}$ when just the weight changes. The six errors per weight at $2^{-8}$ persist. The control that repeats the same point on the other branch gets just three of nine correct per weight at each finer setting. In the five-ball time example at the finest spacing and probability one half it reports a coefficient over 2,200. The leading marginal contamination is different from the squared marginal of the independent comparison.

The [interactive comparison](context/driver/bands.html) also allows the instrument gain itself to drift. When the same gain $g$ acts at a given setting on a repeated point and an independent fresh pair, the two readings are $R=gH_b$ and $T=gH_b^2$. Thus $R^2/T$ identifies the local gain even if it changes before the next setting. Matching this reference has its own cost. In particular with no observed joint hits the empirical ratio is undefined.
