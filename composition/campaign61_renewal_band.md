# LXI joint 6 · When drift can buy back its own secrecy

[Forecast](sixtyone/renewal.md) · [Code](sixtyone/renewal_band.py) · [Population checks](../artifacts/campaign61/renewal_band.json) · [Earlier experiment](campaign60_receive.md) · [Other references](campaign61_renewal.md)

The unit of drift matters. A simultaneous change of gain and sharing probability can be hidden behind the **posterior of a single sign**. In the original one-bit service that sign usually survives a request and costs little to renew. Reading an entire packet at once can expose two moments of the sign. Buying an extra unequal mixed bit privately can eliminate the need to track it altogether.

## Settings and price units

Use [the LX band](campaign60_receive.md#keep-the-observations-distinct), with the same uniform bounds, $b=2,5/2,3$, $\alpha=5/2$ and $F(y)=A y^\alpha(1-cy+O(y^2))$. For this comparison use **only** squared thresholds $y=ih$ for $i=1,2,3,4$. A positive response on a single, a fresh pair and a mixed pair has probability respectively
\[
 R=gH,\qquad T=gH^2,\qquad J=g(H^2+\rho Q),\quad
 H=\mathbb E\min(1,(y/S)^b),\quad Q=K-H^2 .
\]
For a full lock $K=H_{2b}(y)$ uses the same $S$ twice. Under [clock-only reuse](campaign60_receive.md#clock-only-reuse-and-the-four-ball-endpoint) use $S=X/(X+E_1)$, with independent fresh exponentials for the two points but the same $X$ on the locked branch. The coefficient is that of $F$, in both cases. In the matched experiment the kind of lock is given. The last experiment also hides this identity.

Take a known $0<s\le1/4$ with $s/2\le\rho_t\le2s$ and $g_0\le g_t\le1$ for fixed $0<g_0<1$. Bound total variation over the dates by
\[
 \sum |g_{t+1}-g_t|\le V_g,\qquad
 \sum |\rho_{t+1}-\rho_t|/s\le V.
\]
A free schedule may use its budget all at once. There is no smoothness penalty on the subject in calendar time. Its law stays fixed. An optional reference returns an independent thinned bit with known pre-thinning frequency $v$, thus mean $g_t v$. Use $0\le v\le P$ first, with $v=0$ excluding it. The joint budget result below also allows $v>P$. Each exposure costs one. On disclosure the mixed exposure also reveals its own reuse coin without thinning.

Use fixed high confidence, $E=h$ for sufficiently small fixed coefficient error or $E=h^2$ for error of order $h$. Constants can depend on the class and accuracy factors. Put
\[
 D=h^\alpha,\quad P=h^{\min(b,\alpha)}(1+\mathbf1_{b=\alpha}\log(1/h)),\quad r=D/P.
\]
At all four settings $H\asymp P$ and $K,Q\asymp D$. Define the following orders in exposures, with an unavailable arm at infinity.

| Quantity | Order | Source |
|---|---|---|
| $N_R$ | $P/(D^2 E^2)$ | Singles with one gain |
| $N_T$ | $1/(D^2 E^2)$ | Buy the fresh ratio $T/R$ |
| $N_v$ | $N_R(1+P/v)$ | One weak gain reference |
| $N_J$ | $(sD+P^2)/((sD)^2E^2)$ | Hidden reuse with one lock frequency |
| $N_C$ | $1/(sDE^2)$ | Disclosed joint hit |
| $N_B$ | $1/(s^2P^2 E^2)$ | Disclosed missing fresh mass |

## One public threshold, one private bit

Announce the next threshold, then let the instrument choose both nuisance values, seeing the past requests, past bits and announced threshold. Choose one arm privately after that choice. On disclosure the instrument also sees the past coins. This is the [original single-arm service](campaign60_receive.md#keep-the-observations-distinct) with the threshold visible before service. With unrestricted gain changes, or a gain budget at least a fixed positive fraction of the number of dates, the sharp costs are
\[
 \boxed{N_{\rm hidden}\asymp
   \min\left(N_T,N_v,\max\left(N_J,\frac{V}{EP}\right)\right)}
\]
and
\[
 \boxed{N_{\rm disclosed}\asymp
 \min\left(N_T,N_v,N_B,\max\left(N_C,\frac{V}{E(P+sE^2)}\right)\right).}
\]
A restriction $V_g\ge c_0 n$ means the class permits this much variation on the tested horizon $n$. Constants may depend on $c_0>0$. These orders are short-band minimax results over the full class including full sharing. The upper bounds apply to each stated mechanism. The broad lower alternatives need not be exponential clocks.

**Slow gain as a separate intervention.** For any $V_g$ also take the minimum with
$\max(N_R,V_g/(Er))$ for an upper bound. Cycle the four settings publicly using singles. Within a cycle the error from replacing each gain by the first is at most $O(P)$ times its variation. Average to meet the $DE$ tolerance of the [three-setting cancellation](campaign60_receive.md#keep-the-observations-distinct). Conversely without reuse the resulting minimum with $N_T,N_v$ is sharp. The lower proof below applies the gain mask only if $V_g$ permits it. Otherwise at $n\ll N_R$ even unmasked singles are too noisy. With both budgets small the same unmasked argument gives the universal lower $\min(N_R,N_J)$, or $\min(N_R,N_C)$ on disclosure. Thus the slow-gain and free-gain boundaries are controlled separately. The joint budget result below resolves both budgets for hidden reuse. If instead even the threshold stays private until both nuisance values are fixed, [LX's private calendar](campaign60_receive.md#learning-without-a-promised-frequency) already has order $1/[DE^2(s+r)]$ under arbitrary predictable changes.

### Upper prices and a calendar run on successful singles

Estimate different arms by choosing uniformly from the required list and weighting each occurrence by the list length. For any one threshold all predictable sums use the same path of $g_t,\rho_t$. Random endpoints of those sums need no conditioning. With bounded increments and deterministic variance bounds, the sum of the martingale errors is within a sufficiently large constant times its standard deviation bound with fixed high probability, by the second moment. Use a union bound over the fixed list of counters. In each ratio require its denominator to be within a small relative tolerance, charging failure to this same event. Increasing the budget constant makes the stochastic contribution to the coefficient error arbitrarily small on the target scale.

With the threshold fixed for a batch, $T/R$ estimates $H$ to order $DE$ at price $N_T$. Dividing $R$ by the pilot frequency and multiplying by $v$ gives the same accuracy at $N_v$. With disclosure, subtract the **unshared positive** count of $J$ from $T$. The compensator difference is $\sum g_t\rho_t H^2$. The shared positive count has compensator $\sum g_t\rho_t K$. Thus their ratio recovers $H^2/K$ to relative tolerance $E$ at $N_B$, since the numerator variance is $O(nP^2)$ and $P^2=O(D)$. This uses the branch labels even when the gain follows the reuse frequency.

To check the inverse, the [LX four-setting fit](campaign60_receive.md#a-four-setting-inverse) uses $Z=H/Q$ or $H/K$ up to a common factor. For the new ratio take $Z=H/\sqrt K$ and first multiply by $y^{-\alpha/2}$. The resulting fit is the same with the joint contribution to the coefficient of $y$ halved. Indeed after removing $y^\alpha$ from $K$, the joint factor $1-a c' y+O(y^{3/2})$ enters to power $-1/2$. Here $a=3,5/3,7/5$ in order and $c'=c$ for full sharing, $(c-\alpha)\eta$ for a clock with [known $\eta>0$](campaign60_receive.md#clock-only-reuse-and-the-four-ball-endpoint). Through the needed order only dimension four needs the extra $y^{3/2}$ joint term, which the fit retains. Thus with coefficients $u,v_1,w,x$ in LX's basis one reads $w/(hu)$ as $3c'/2$ in dimension four and $c+7c'/10$ in six, and $w/h$ as $5c'u/6-cv_1$ in five. The five-dimensional slope stays invertible since $v_1/u=O(1/\log(1/h))$. Coefficient error in all three is $O(h+E/h)$.

For the other prices, advancing settings at fixed dates can bias the answer. A gain that favors the early readings of one setting and the late readings of another assigns different weights to the same slow lock drift. Instead **advance cyclically to the next setting whenever a requested single succeeds**. Use uniformly random arms $R,T,J$ at the current setting. In $n$ dates the number of advances is of order $nP$ with high probability. The observed weights $\rho_t$ on the successes at any two settings have sums within $O(s(1+V))$ of one another, by cyclic order and the triangle inequality. These weights are used only in the proof.

For each setting $i$ let $A_i$ be the count of mixed positives minus fresh positives and $L_t$ the indicator that a single was requested and succeeded. The sum
\[
 A_i-\frac{Q_i}{H_i}\sum_{t:\ i_t=i}\rho_t L_t
\]
has mean zero and variance $O(n(sD+P^2))$, by the martingale difference identity and $(sD/P)^2P=O(sD)$. With disclosure take the shared-positive count instead of $A_i$ and put $K_i$ in place of $Q_i$, with variance $O(nsD)$. The weighted success sums are of order $nsP$. Their relative disagreement is $O((1+V)/(nP))$. The common unknown multiple now cancels in the four-setting inverse applied to the reciprocals of $A_i$. This gives the $V/(PE)$ penalty. The count signs are certified by the same variance bound.

On disclosure another estimator helps when $sE^2>P$. Use a deterministic cycle with private uniform arms. Estimate $\rho_t$ by the inverse-probability weighted coins of the previous $B=\lceil C/(sE^2)\rceil$ dates, clipped to $[s/2,2s]$. Ignore the first $B$ scoring dates. The average absolute error divided by $s$ is at most
\[
 O(1/\sqrt{sB}+BV/n)
\]
with high probability. The martingale error at each date obeys this first term in mean by Cauchy–Schwarz, so Markov's inequality controls its average. Each actual change affects at most $B$ subsequent windows. Multiply each successful single by its predictable estimate. This gives the same joint multiplier as the shared positives **within** each setting to relative tolerance $E$. Use their ratio at all four settings, at price $\max(N_C,V/(sE^3))$. Here $B=o(N_C)$ for fixed $C$. Together with the successful-single clock this proves the disclosed upper.

A fixed number of erased or altered bits, even before the reference, leaves these orders unchanged. For the successful-single calendar use the count that actually moved the calendar, with bounded additive disagreement from the undamaged count. For the sliding coin estimate one wrong bit costs $O(1/(ns))$ in average relative error. A marked deletion of an entire service is charged and filled with zero. The uniform lower bound on $g$ excludes loss of the instrument itself.

### Lower prices and the sign that often survives

Use [LX's alternatives](campaign60_receive.md#how-to-hide-all-the-singles), indexed by $a=0,1$. For shrinking error dilate the perturbation radius to $C h$ for a sufficiently large fixed $C$, so the changed coefficient is separated on the band. Uniformly at the four settings,
\[
 |\Delta H|\lesssim DE,\qquad |\Delta H|/H_0\lesssim rE,
 \qquad |\Delta Q|+|\Delta K|\lesssim DE .
\]
For a Bernoulli of small probability $p$ a change $\delta$ costs order $\delta^2/p$ in chi-square divergence. Conditional divergences bounded by $w$ give likelihood-ratio second moment at most $(1+w)^n$ by iterated conditioning, including adaptive public thresholds. Thus $n w$ sufficiently small prevents high-confidence distinction. The same test applies to prior mixtures of admissible nuisance strategies and still works after a small total variation error. Taking constant interior gain $\gamma$ in law zero and $\gamma H_0/H_1$ at the chosen setting in law one hides the singles. The gain budget needed is $O(nEr)$. When $v\le P$, this costs $O(1/N_v)$ per pilot and $O(1/N_T)$ per fresh trial. At constant $\rho=s$ the remaining divergence per trial is $O(1/N_J)$ or $O(1/N_C)$ in addition.

It remains to show why the variation term also delays learning when $v\le P$. With the coin hidden, law zero keeps $(\gamma,s)$. In law one use
\[
  g=\gamma(H_0/H_1)(1+a_i U),\qquad \rho=s(1+B E U),
 \qquad a_i=\frac{H_1 Q_0/(H_0 Q_1)-1}{B E},
\]
where $U=\pm1$ is uniform conditional on the public past. Take $B$ sufficiently large. All gains are admissible and the largest per-step gain change can be made smaller than any fixed allowed fraction. Marginalizing $U$ keeps $R$ and $J-T$ exactly equal across the two laws. Only the fresh and pilot costs remain. To restore the uniform prior after observing the chosen arm and bit, move just enough posterior mass from the heavier sign to the lighter one. With conditional success probabilities $p_+,p_-$ the probability of a switch averaged over that bit is precisely $|p_+-p_-|/2=O(P)$. This internal random repair can depend on the arm already taken. It does not depend on the next private draw. Consequently the expected relative lock variation is $O(nPE)$.

Under disclosure there are two changes to this construction. Track a shared posterior mean $m\in[-1/2,1/2]$, initially zero, of a latent sign in each of the two models. In both use $\rho=s(1+BEU)$ with sign mean $m$. Law zero has gain $\gamma$. In law one set
\[
 g=\gamma(H_0/H_1)(1+a_i(U-m)),\qquad
 a_i=\frac{(H_1 K_0/(H_0 K_1)-1)(1+BE m)}{BE(1-m^2)}.
\]
Both laws now agree on the coin, the single and the joint shared hit. The probability of an unshared positive is the fresh probability less $\mathbb E[g\rho]H^2$. The extra difference is $O(sEP^2)$, on mass comparable to $P^2$. Thus the extra divergence costs $O(1/N_B)$.

After each request first update the common $m$ by **only** the disclosed coin if one was issued. Given that coin, or without it for another arm, observing the positive bit moves the posterior by expected total variation $O(P)$. This follows by the same two-sign formula with an arbitrary prior, since positive probabilities conditional on either sign are bounded by $O(P)$. Couple the sign back to its coin-only posterior at that expected switch cost. This keeps both models synchronized in conditional sign law on every transcript. If the coin-only update took $|m|$ above $1/2$, instead refresh the sign and reset $m$ to zero. Before reset the coin update is a martingale step with conditional variance $O(sE^2)$, since the shifts are $O(E)$ on reuse and $O(sE)$ otherwise. Every reset removes at least $1/4$ of squared mean. Telescoping the expected changes of $m^2$ bounds the expected number of resets by $O(nsE^2)$. In total the expected relative lock variation is $O(nE(P+sE^2))$.

In both arguments stop making switches before the budget would be exceeded and freeze the sign. By Markov's inequality this alters the law on a small event when $n$ is a sufficiently small multiple of the corresponding variation term. Gains can thereafter be held admissible. Combining the constant-frequency and posterior lower tests gives exactly the two stated minima. A tester knowing the true sign would invalidate these lower mechanisms. The nuisance is hidden, the arm is chosen privately, and only the recorded data update its observable history.

## Full packets on an exogenous public calendar

Now cycle the four settings deterministically. Each visit buys all three matched bits independently, together with the optional pilot, against one common pair of nuisance values. Both paths are fixed in advance. Count one cycle as a constant number of exposures. With hidden coins, known lock kind and unrestricted gain changes the sharp price is
\[
 \boxed{\min\left(N_T,N_v,\max\left(N_J,\frac VE,
                 \sqrt{\frac{V N_J}{PE}}\right)\right).}
\]
This square-root interval is missed by simply replacing the number of switches by total variation in the estimate for slow gain. It belongs to this packet protocol. In particular it need not hold for an adversary seeing the previous positive bits.

Partition $n$ cycles into blocks of $k$ cycles. In one block write $C_i$ for the sum of $J-T$ and $R_i$ for single counts. For $i\ne1$, compare $\sum C_i R_1$ with $\sum C_1 R_i$ summed over blocks. With constant frequency within each block the ratio of expectations is $(Q_i/H_i)/(Q_1/H_1)$, regardless of the four cumulative gains per block or changes of frequency between blocks. Within-block variation gives relative bias $O(kV/n)$ by replacing each block's frequencies by its first. Round block lengths within a factor two. Each sum has expectation of order $nk sDP$. Its variance is bounded, up to constants, by
\[
 \frac nk\left[k^2(sD+P^2)P+
            k^3(sD+P^2)P^2+k^3(sD)^2P\right].
\]
Indeed the two factors in each product are independent on the fixed path. Dividing by the squared expectation shows that $n\gtrsim N_J(1+1/(kP))$ suffices for relative accuracy $E$ at fixed confidence, since $N_J\gtrsim 1/(PE^2)$. Choose the largest $k\le n$ allowed by $kV\lesssim nE$. Existence of even one cycle per block costs $V/E$. The inverse is the same four-setting fit.

For the converse use the same constant-frequency test first. If $nE\ll V$, track each threshold by setting $g_1=\gamma H_0/H_1$ and $\rho_1=s\gamma Q_0/(g_1Q_1)$, which costs $O(nE)$ and matches $R$ and $J-T$. For the intermediate regime take $k$ of order $nE/V$ with a large enough constant and use the hidden sign formula, holding a fresh independent fair sign over each entire block in **both** laws. In law zero now use $g=\gamma(1+a_iU)$, $\rho=s$. Law one uses the displayed sign formula unchanged. Thus conditional singles match, while unconditional singles and contrasts match. The lock budget suffices for every path. The case needing this argument satisfies $n\gtrsim N_J$, $n^2PE\ll V N_J$ and hence $kP=O(1)$.

Here are details on the information in one block. Compare the two mixture densities in the orthonormal product basis for independent Bernoulli bits with reference probabilities the minimum over both signs and laws for each coordinate. Omit a pilot identically zero. Each coordinate has a success probability at most $O(P)$ and at least a constant times its own maximum. Each conditional density dominates this reference by at least $\exp(-C kP)$ pointwise, by multiplying the bounds for zero answers. The squared norm of the density difference therefore controls chi-square up to constants. For a fixed sign, the coefficient on a subset of bits is the product over that subset of
\[
 \frac{p_{\rm sign}-p_{\min}}{\sqrt{p_{\min}(1-p_{\min})}} .
\]
Each factor is $O(\sqrt P)$ and the difference between corresponding factors across laws is $O(\sqrt{1/N_J+1/N_T+1/N_v})$. The constant term cancels. In degree one the sign average removes the $1/N_J$ contribution. In degree $d\ge2$ telescope one changed factor, square and sum using $\binom{Ck}d d^2(C'P)^{d-1}$. Since $kP=O(1)$, the block divergence is bounded by
\[
 O\left(k/N_T+k/N_v+k^2P/N_J\right).
\]
Independent blocks give the desired lower test. With disclosure this full packet admits a simpler comparison. Multiply the simultaneous single by the reuse indicator from $J$. Compare to shared positives. Both have common multiplier $g\rho$, giving the order $\min(N_T,N_v,N_C)$ together with the constant-frequency lower bound. This use of simultaneous arms is a genuine change of rights.

The [six-bit check](sixtyone/renewal_band.py) uses the first two settings of the LX local CDF $F(x)=x^\alpha(1-cx)/2$ for $x<d=1/16$, $c=2,3$, then a plateau to a unit endpoint atom. To align their singles' leading moments, raise the first plateau at $2d$ by $B=b d^{\alpha+1}/(2(\alpha+1-b)(1-2^{-b}))$, and raise the second at $d$ by $B+d^{\alpha+1}/2$. Reduce the endpoint masses accordingly. The one-coordinate equalities hold. A product of the other setting's single and the first contrast separates the mixtures in all six checks. The sign switch costs between 19 and 34 units of $hH(h)$ in maximum expected relative variation over arms, at $h=2^{-10},2^{-14}$. These finite calculations illustrate the sign construction. The price proof uses the uniform inequalities above.

## One new private mixed request identifies the lock and restores the slope

Return to one bit per date with arbitrary predictable changes of **both** nuisances. At an announced $y=2h,4h$ add one private possibility $J_z$ with second threshold $zy$, $z=1/2$, using the same gain and frequency law. Denote the joint probability under a lock by $K_z$ and put $Q_z=K_z-H(y)H(zy)$. Write bars for the predictable totals of the private, inverse-probability weighted counters at a setting. Then
\[
 Y(y)=
 \frac{\bar J_z(y)-\bar R(y)\bar T(zy)/\bar R(zy)}
      {\bar J(y)-\bar T(y)}
 =\frac{Q_z(y)}{Q_1(y)}.
\]
Only the partner **marginal** is imported from the other setting. Its local gain cancels there. This is cheaper in arm types than a separate unequal fresh request. Replacing the bars by counters costs order $N_J$ for accuracy $E$ in $Y$. The estimated partner marginal costs absolute error $O(1/\sqrt n)$ and enters multiplied by $O(P)$, within the noise of the mixed contrast. With disclosure take the ratio of shared positives directly for $K_z/K_1$ at $N_C$. These calibrations require neither the gain pilot nor the reuse frequency as a numerical multiplier.

For a real exponent $q=\alpha,\alpha+1$, set
\[
 \begin{split}
 \beta_q^{F}(z)&=\frac{2b z^b}{2b-q}
                  +b\frac{z^q-z^b}{b-q},\\
 \beta_q^{X}(z)&=\frac{b^2}{2b-q}
   \int_0^1 x^{b-1}\left((1+x/z)^{-q}+(x+1/z)^{-q}\right)dx .
 \end{split}
\]
Use the logarithmic limit at equality. For either kind write $L_q=\beta_q(z)/\beta_q(1)$ and
$M=(L_\alpha-L_{\alpha+1})\beta_{\alpha+1}(1)/\beta_\alpha(1)$. Then
\[
 Y(y)=L_\alpha+(c-\delta)M y+
       \mathbf1_{b=2}\,a\,y^{3/2}+O(y^2),\qquad
 \delta=0\text{ for full},\quad\delta=\alpha\text{ for clock only}.
\]
The same expansion with a possibly different nuisance $a$ holds for the disclosed ratio. For full reuse integrate $b(zy)^b F(t)t^{-b-1}$ over $[zy,y]$ and $2b z^b y^{2b} F(t)t^{-2b-1}$ over $[y,1]$, adding the endpoint $z^b y^{2b}$. For a clock set $r=\max(T_1,T_2)$, $x=\min(T_1,T_2)/r$ with $T_i=U_i^{1/b}$, and $v'=y/r$. The two Laplace arguments give the two displayed kernels after expanding $F$ at $v'/(1+x/z-v')$ and $v'/(x+1/z-v')$ at small $v'$. The clipping correction is $O((v')^{\alpha+1+b})$ after $x$ integration, since only $x=O(v')$ clips and the argument changes relatively by $O(v')$. Integrate against $b^2r^{2b-1}$ in each order as in [LX](campaign60_receive.md#clock-only-reuse-and-the-four-ball-endpoint). The integrated remainder gives an additional constant times $y^4$ only in dimension four before division. Here $H(y)H(zy)$ also has a $y^4$ term. In other dimensions the product is $O(y^{\alpha+2})$.

Both slopes are strictly positive. For full sharing the normalized ratio is an expectation under density proportional to $r^{q-1}\min(1,r^{-b})^2$ of the nonconstant decreasing function $\min(1,(z/r)^b)/\min(1,r^{-b})$. Increasing $q$ shifts the weight to larger radii. For a clock, change variables $T_2=zv$. Apart from $z^b$, the ratio compares integration in the rectangle $0<T_1<1,0<v<2$ to the unit square, with weight $(T_1v)^{b-1}(T_1+v)^{-q}$. At sum $w=T_1+v$ the angular coordinate $T_1/w$ has weight $[x(1-x)]^{b-1}$. On $1<w<2$ the extra region adds $[0,1-1/w]$ while the square occupies $[1-1/w,1/w]$. Their weighted ratio increases strictly. There is no addition below one and only extra mass above two. Tilting by $1/w$ therefore decreases the normalized rectangle integral strictly.

| Dimension | Full $L_\alpha$ | Full $M$ | Clock $L_\alpha$ | Clock $M$ |
|---|---:|---:|---:|---:|
| 4 | .359835 | .248699 | .392198 | .207781 |
| 5 | .329942 | .144790 | .382786 | .115542 |
| 6 | .306218 | .125565 | .376998 | .096468 |

The [strict LX gap](campaign60_receive.md#a-charged-unequal-pair-identifies-what-was-locked) chooses the lock for small $h$. Divide $Y(y)-L_\alpha$ by $My$ and add $\delta$. In dimension four first eliminate $y^{3/2}$ by taking $2^{3/2}$ times the first centered value minus the second and dividing by $(2^{3/2}-2)My$ at $y=2h$. The error is $O(h+E/h)$ as before.

Consequently, **for coefficient recovery** in the enlarged menu the sharp price with free gain changes is $\min(N_T,N_v,N_J)$ hidden or $\min(N_T,N_v,N_C)$ disclosed, even with arbitrary lock changes and unknown fixed identity. The old constant-frequency lower bound still applies. Under the hard alternatives the added full joint probability changes by $O(DE)$ by the preceding integral and the independent product changes by $O(PDE)$. Thus the extra arm contributes at most the same divergence as the original mixed request. In regimes where frequent reuse beats both backups, no extra arm can mean a strict loss under the preceding variation lower bounds. A single additional arm type suffices there. When the cheap plan buys only the marginal coefficient it does not certify the kind of lock. The unequal ratio still gives a fixed-confidence identity test at $O(E^2 N_J)$ or $O(E^2 N_C)$, paying only constant accuracy. At zero frequency identity is inaccessible. If an instrument sees which second threshold was requested before setting $\rho$, the common multiplier argument fails.

The [population panel](../artifacts/campaign61/renewal_band.json) returns the result to all applicable LX clocks. It integrates with clipped transformed radii, including the mass at zero Laplace argument, and applies two cycles of different gains and sharing frequencies. It checks full reuse on the weighted, time and selected laws, and clock-only reuse on time and selection, in all three dimensions. At $h=2^{-14}$ all fifteen recovered coefficients are within .038 of their stated limits, with the largest change from the second quadrature below .000001. For selected full reuse in dimension four the uncorrected 5.01545 becomes 5.38412, against $65/12$. The estimates are numerical population controls, separate from the sample-size proof. Arbitrarily many altered readings, different gains per arm after private choice and finite command grids require their own contracts.

## When both variation budgets bind

The balanced sign is convenient but spends too much gain variation. Replacing it by a rare excursion gives a more general statement. Now permit any $0\le v\le1$, with $W=\max(P,v)$. Let
\[
 R_*=\max(N_R,V_g/(Er)),\qquad J_*=\max(N_J,V_g/E,V/E).
\]
With the coin hidden and either budget allowed to vanish, the sharp prices are
\[
 \begin{aligned}
 \text{predictable one-bit}\quad&
 \min\left(N_T,N_v,R_*,J_*,
         \max\left(N_J,\frac V{EW}\right)\right),\\
 \text{exogenous packet}\quad&
 \min\left(N_T,N_v,R_*,J_*,
         \max\left(N_J,\frac VE,\sqrt{\frac{V N_J}{EW}}\right)\right).
 \end{aligned}
\]
The exogenous, disclosed packet has price $\min(N_T,N_v,R_*,N_C)$ by its simultaneous single and coin and the simple gain mask. These are fixed high-confidence orders, with both variations measured over the tested horizon.

For the additional $J_*$ upper use public cycles and a privately selected mixed or fresh request. The bias on $J-T$ from replacing both nuisances by their first values in each cycle is $O(sD(V_g+V)/n)$ after averaging. The compensators cancel the fresh background even if the gain changes, since the current arm is private. Apply the three-setting joint band inverse to the common multiple of $Q$. At $v>P$ advance the successful-single calendar on successful pilots instead. The martingale coefficient becomes $Q_i/v$ and the counts $A_i$ themselves are compared as a common multiple of $Q_i$. In the packet calculation use pilot counts instead of singles in the products, hence the same variance bound with $P$ replaced by $W$ **except** for the mixed-bit variance term $sD+P^2$. Both strategies again use the joint band inverse. The presence of a strong pilot therefore also moves a variation threshold.

For necessity take $n$ a small constant times the displayed minimum. Choose baseline gains $\gamma$ in law zero, $g^*_i=\gamma H_0/H_1$ in law one if $n$ is large enough that singles would be informative. In that case $V_g\gg nEr$ and $v\lesssim P$. Otherwise set $g^*_i=\gamma$. More precisely use the latter choice if $n\le c N_R$ for a sufficiently small test constant $c$. The first choice costs $O(1/N_v)$ per pilot and the second costs $O(1/N_R)$ per single. The base tests use this freedom throughout. If $n$ is a small multiple of $N_J$, a common $\rho=s$ suffices. Otherwise the condition on $J_*$ leaves two possibilities.

* If $V\gg nE$, set $\rho_1=s\gamma Q_0/(g_i^*Q_1)$ and keep $\rho_0=s$. The contrasts agree.
* In the remaining case $V_g\gg nE$. Choose a binary variable $U$ with probability $p=B E$ of being one, where $B$ is a sufficiently large constant. Let $Z=U-p$ and $d=1/4$. In law one set
\[
 \rho_1=s(1+d Z),\qquad g_1=g_i^*(1+a_i Z),\qquad
 a_i=\frac{\gamma Q_0/(g_i^*Q_1)-1}{d p(1-p)} .
\]
The expected contrast agrees with law zero. All $a_i$ can be made small and $\mathbb E|a_i Z|=O(E)$. Expected **total gain variation** is now only $O(nE)$, since each step can be charged its distance from $\gamma$ twice.

For the one-bit service keep law zero fixed. Restore the Bernoulli prior after each response by moving the excess posterior mass as before. The average switch probability is $2p(1-p)|p_+-p_-|=O(EW)$, so expected relative lock variation is $O(nEW)$. For the packet service choose a fresh $U$ per block, shared across all four settings, and give law zero gain $\gamma(1+a_i Z)$ as well. Expected lock variation is $O(nE/k)$. In both strategies, truncating **either** variation before exceeding budget changes the law by arbitrarily little by Markov's inequality. This is a distribution over permitted deterministic paths for the packet and over permitted feedback strategies for one-bit service.

Finally check the packet divergence for this unequal mixture. Take $k$ a sufficiently large multiple of $nE/V$ rounded up, in the intermediate case. The conditions on $n$ imply $kW=O(1)$ as before. Conditional on $Z$ the normalized differences in $J$ from the lock change can be large on the rare branch. Their **prior mean absolute value** is $O(1/\sqrt{N_J})$ beyond the baseline costs, since $\mathbb E|Z|=O(E)$. Each corresponding normalized factor in either product is bounded uniformly by $C\sqrt W$. For the pilot near frequency one the selected gains stay a fixed distance below one. Telescope and **average before squaring** in the degree-$d$ estimate above. The same proof gives block cost
\[
 O\left(k/N_T + k\,I_{\rm base}+k^2 W/N_J\right)
\]
where $I_{\rm base}$ is $1/N_v$ or $1/N_R$ according to the gain choice. Degree one has no joint surcharge. The product reference still has a uniform lower comparison since success probabilities are bounded away from one and $kW=O(1)$. This completes the interpolation. It explains why requiring a path to spend a separate gain change of constant size at every request gives an unnecessarily weak lower test.

For predictable one-bit service with **disclosure**, a rare jump can itself be detected through its coin. The earlier balanced posterior result holds at free gain and $v\le P$. For any $v$ and any finite gain budget one can still take $R_*$, the public-cycle upper $\max(N_C,V_g/E,V/E)$ and the disclosed upper formula with $W$ replacing $P$ in the variation term. The same posterior proof gives that latter price as a lower test at free gain after using the baseline gain choice above and bounding the expected posterior correction after an arm by $O(W)$. The [posterior calculation](campaign61_renewal_posterior.md) completes the disclosed interpolation by reversing the two nuisances and retaining a tail potential.
