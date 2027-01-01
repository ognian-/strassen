# LXI joint 6 · A third variation price, paid by a posterior

[Band and base prices](campaign61_renewal_band.md#settings-and-price-units) · [Prediction log](sixtyone/renewal.md) · [Joint 6](campaign61_renewal.md)

The open comparison after the balanced-sign construction was how a disclosed coin helps when **both** variation budgets bind. A sparse gain change can carry enough covariance to hide a shift in the joint probability. But its associated lock change is relatively large. The coin then makes that covariance expensive to keep hiding. This gives a cube root where the [exogenous packet](campaign61_renewal_band.md#full-packets-on-an-exogenous-public-calendar) had a square root.

## Statement

Keep the same four thresholds, known lock mechanism, promised scale $s>0$, $g_0\le g_t\le 1$, $s/2\le\rho_t\le 2s$, independent fresh randomness, public threshold and **one** private arm per date. A mixed arm returns its unthinned coin as well as its bit. Permit any $0\le v\le1$. The controller can draw a public threshold independently at each date. It is revealed to the instrument before gain and lock are chosen. The private arm draw comes after both choices. The instrument may use the complete history of past settings, arms, bits and coins. The estimator can keep the history privately. No general computational limit is imposed on the final decision.

Let $V_g,V$ bound total variation in $g_t$ and $\rho_t/s$, respectively. In the [notation of the band study](campaign61_renewal_band.md#settings-and-price-units) put $W=\max(P,v)$ and $R_*=\max(N_R,V_g/(Er))$. The fixed-confidence minimax price in this short-band comparison is, up to constants,
\[
\begin{split}
 \min\Big\{ &N_T,N_v,N_B,R_*,\\
            &\max(N_C,V_g/E,V/E),\\
            &\max(N_C,V/[E(W+sE^2)]),\\
            &\max\big(N_C,V/E,(V V_g^2/(sE^3))^{1/3}\big),\\
            &\max(N_C,V_g/(sE)),\\
            &\max\big(N_C,V_g/E,(V_g V^2/(vE^3))^{1/3}\big)\Big\}.
\end{split}
\]
Omit the final term when $v=0$. As before, minimax includes the full-lock class for the hard pairs. The upper applies to the full and clock-only laws separately. The cube-root upper is an existence result for a decision rule with random public thresholds and private one-bit service. It does not assert an efficient posterior computation.

For instance in dimension four take coefficient error of order $h$, $E=h^2$, $s$ fixed, no pilot, $V_g=h^{-23/4}$, $V=h^{-17/4}$. The powers of $1/h$ in the three prices are

| Experiment | Exponent |
|---|---:|
| One arm, predictable instrument, coin hidden | $31/4$ |
| Full matched packet, exogenous calendar, coin hidden | $59/8$ |
| One arm, predictable instrument, coin disclosed | $29/4$ |

Here $N_C,N_R,N_B,N_T$ have exponents $13/2,7,8,9$. The other available disclosed bounds have exponent at least $31/4$. The new term improves the price strictly. A simultaneous single and disclosed coin would already have cost order $N_C$.

## Upper bound from weighted prediction errors

The earlier [one-arm bounds](campaign61_renewal_band.md#upper-prices-and-a-calendar-run-on-successful-singles) give the first three lines. The public-cycle comparison uses only joint disclosed positives, whose compensator is $g_t\rho_t K_i$ at setting $i$. For a stronger pilot advance on its successes and use the joint band directly. We prove the first cube-root term before reversing the measurement.

Test a horizon $n$ sufficiently large compared with the first maximum containing a cube root. We may assume $V_g>0$ since otherwise public cycles work. Write $p=\min(1,V_g/n)$, $X_t=\rho_t/s\in[1/2,2]$. Independently at each date draw a uniform setting, announce it, then draw a private fair choice of single or mixed arm. The instrument may react to the setting and to all past arm draws. The choice policy is the same in every argument below. Only the terminal estimator varies.

First give the subject and complete instrument strategy any finitely supported prior, including strategies which react to all past data. Write $\mathcal F_{t-1}$ for the entire observed history before the next setting. For $t\ge2$ let
\[
 m_t=\mathbb E[X_{t-1}\mid\mathcal F_{t-1}],\qquad
 d_t=\mathbb E[|g_t-g_{t-1}|\mid\mathcal F_{t-1}].
\]
This latter average includes the fresh public setting. Score a date only if $d_t\le C p$, using a large fixed $C$. Write $w_t$ for this indicator and $w_1=0$. Since $\sum\mathbb E d_t\le np$, with high prior-average probability at least half the dates are scored. These quantities are computed from the prior and the observed prefix. Neither $X_{t-1}$ nor $g_t$ is disclosed.

For a random variable $X$ in this interval with law $\pi$, let
\[
 T_p(\pi)=p^{-1}\sup_{0\le D'\le1,\ \mathbb E D'\le p}
                  \mathbb E[D'|X-\mathbb E X|].
\]
This permits randomized weights and therefore handles atoms. Additional hidden variables in the weight have no effect on the supremum by conditioning on $X$. Set $T_t=T_p(\mathcal L(X_{t-1}\mid\mathcal F_{t-1}))$. We will show
\[
                  s p\sum_{t=2}^n\mathbb E T_t^3\ \lesssim\ 1+V. \tag{1}
\]
It follows from the score criterion, the definition with $D'=|g_t-g_{t-1}|/C$ or $D'=p$, and Hölder's inequality that
\[
 \mathbb E\sum_t w_t\big(|g_t-g_{t-1}|+p\big)|X_{t-1}-m_t|
   \lesssim n\left(\frac{p^2(1+V)}{sn}\right)^{1/3} . \tag{2}
\]
Use the summand only at $t\ge2$. The right side is a small multiple of $nE$. For the term with $V$, use $p\le V_g/n$ and the cube-root price. For the constant use $n\gtrsim N_C$ and $D=o(E)$. Choose the budget constant large enough, then use Markov's inequality.

### Why a coin pays for the cube

For $0\le x\le1$ let
\[
 F_p(x)=p\log\frac{(p+x)(p+1-x)}{p(p+1)},\qquad
 \Phi(\pi)=\int_{1/2}^{2} F_p(\Pr_\pi(X>z))\,dz.
\]
The function $F_p$ is nonnegative, uniformly bounded, concave and 1-Lipschitz. Thus the potential cannot increase in expectation under conditioning on more data. For coupled $X,Y$, its difference in absolute value is at most $\mathbb E|X-Y|$ by integrating tail discrepancies. The same coupling gives
$|T_p(X)-T_p(Y)|\le 2\mathbb E|X-Y|/p$ by transporting a weight, then conditioning it on the new variable.

With $x=\Pr(X>z)$, $\mu=\mathbb E X$, $B(z)=\mathbb E[(X-\mu)\mathbf1_{X>z}]$, observe a coin of probability $sX$. On success the tail probability becomes $x+B(z)/\mu$. This new probability is at most $4x$, and the complementary probability at most $4(1-x)$. Since
\[
 -F_p''(x)=p/(p+x)^2+p/(p+1-x)^2 ,
\]
the expected Jensen gap is bounded below by
\[
 c_0 s p B(z)^2\big((p+x)^{-2}+(p+1-x)^{-2}\big)
\]
for a universal constant $c_0>0$. Indeed subtract the tangent at $x$, use Taylor's integral remainder on the successful outcome and discard the nonnegative gap on failure. The success probability is $s\mu$.

Write $T=T_p(\pi)$. On one side of $\mu$ the optimizing weight captures at least $pT/2$ of absolute deviation. Suppose it is the upper side. For $T/8\le z-\mu\le T/4$,
\[
 B(z)\ge pT/4,\qquad B(z)\ge xT/8 .
\]
The first follows by deleting the part of the selected weight below the cut, the second by the cut itself. This interval lies in the support bounds since there is upper deviation at least $T/2$. Integrating the Jensen gap over it gives at least $c_1 s p T^3$. On the lower side use $B(z)=\mathbb E[(\mu-X)\mathbf1_{X\le z}]$ and $1-x$ instead. For $T=0$ the inequality is automatic.

At a calendar date, condition on the fresh setting. The law of $X_{t-1}$ is unchanged by that draw. Passing to $X_t$ increases $\Phi$ by at most the conditional expected movement, and changes $s p T^3$ by at most a constant times that same movement by the coupling bound and bounded $T$. With probability $1/2$ the coin is now read. Additional data can only lower the conditional expected potential. Telescoping and using $\sum|X_t-X_{t-1}|\le V$ proves (1).

### Returning the bound to actual readings

Use
\[
 A_i=\sum_{t:i_t=i}w_t g_t m_t,\qquad
 B_i=\sum_{t:i_t=i}w_t g_t X_t,\qquad
 A=\sum_t w_t g_{t-1}m_t,\qquad
 Z=\sum_t w_t g_{t-1}(X_{t-1}-m_t),
\]
with sums starting at two. The public setting is fresh even conditional on the full latent past. Replacing the sum of any bounded past quantity times its setting indicator by a quarter of its total costs $O(\sqrt n)$ with fixed high probability by the martingale second moment. In particular
\[
 A_i=A/4+O(\sqrt n+np),\qquad
 B_i-A_i=Z/4+O\left(\sqrt n+V+
          \sum_t w_t |g_t-g_{t-1}||X_{t-1}-m_t|\right).
\]
On the high-probability event $A_i,B_i,A$ are of order $n$, using the scored counts in each setting directly even if $p$ is large. The potentially large common error $Z$ is multiplied only by the relative denominator disagreement. Equation (2) bounds $p|Z|$ by a small multiple of $nE$. Thus $B_i/A_i$ is $1+Z/A$ to small absolute tolerance $E$ simultaneously in all four settings. That common multiple is positive and bounded away from zero.

Sum successful single bits multiplied by $2w_t m_t$, and joint shared-positive indicators multiplied by $2w_t$. Conditional on the underlying subject their compensators are $H_i A_i$ and $s K_i B_i$. The variance bounds are $O(nP)$ and $O(nsD)$ since the private arm is drawn after the nuisance. At $n\gtrsim N_C$ the resulting ratio gives $H_i/K_i$ up to one common factor with relative error at most a small multiple of $E$. Use the [four-setting inverse](campaign60_receive.md#a-four-setting-inverse). This is a fixed-confidence guarantee averaged over the arbitrary prior.

Finally discretize the terminal coefficient estimate on a finite mesh much finer than the target tolerance, allowing a small fraction of that tolerance for rounding. The transcript set and decision alphabet at fixed $n$ are finite. A distribution over deterministic terminal rules belongs to a compact simplex. For any finite set of latent subjects and instrument strategies, the preceding result for every prior and the finite minimax theorem give a single randomized rule with the target error probability against the set. Closed constraints and compactness give one rule for all strategies. Randomized nuisance choices can also be pre-sampled as strategy trees, with the pathwise budget enforced. The prior-dependent scoring is entirely offline. Revealing a chosen terminal rule to the instrument would not be covered.

## Reversing the posterior comparison

A tempting shortcut when only the lock budget is large is to adjust the frequency at each setting to hide the joint positives. That exposes the change on the disclosed coins themselves. There are **two further upper bounds**.

First request only mixed bits, advancing the setting upon every disclosed reuse. The weighted sums of $g_t$ on the retained coins differ between settings by $O(1+V_g)$. With high probability the number of advances is of order $ns$. Subtract $K_i$ times the cumulative retained gain from the shared-positive count at $i$ to get a martingale of variance $O(nsD)$. The joint band therefore gives the price $\max(N_C,V_g/(sE))$. This comparison does not require a separate gain pilot.

When $v>0$ the two measurements can reverse roles. Put $p=\min(1,V/n)$, predict $g_{t-1}$ instead of $X_{t-1}$ and suppress dates with predictable motion of $X_t$ above $C p$. Draw a private choice of the pilot or mixed arm. The coin in the posterior proof is now **the pilot bit**, with success probability $v g_t$. On $[g_0,1]$ the same argument gives $v p\sum\mathbb E T_t^3\lesssim 1+V_g$ with constants depending on $g_0$. The single success branch suffices in the Jensen argument even at $v=1$. At each setting compare the joint shared positives to the count of **disclosed reuses weighted by the predicted gain**. After removing the common factor $s$ the compensators are $K_i\sum w_t X_t g_t$ and $\sum w_t X_t m_t$ with sums over the setting. The preceding calculation applies after interchanging $X_t$ and $g_t$, using their fixed upper and positive lower bounds. It gives $K_i$ up to a common factor. Denominator variance is $O(ns)$ before normalization and numerator variance $O(nsD)$. Thus the second cube-root price suffices. For $V_g\ge1$ absorb the initial potential constant into the movement bound. For $V_g<1$, the previous successful-coin calendar already works at $N_C$. If $p=0$, use the constant-frequency result.

For an example where the reverse price binds, take the same dimension and error as above but $s=h^{1/4}$, $v=1$, $V_g=h^{-24/5}$, $V=h^{-99/20}$. Then $N_C$ has exponent $27/4$. The new price has exponent $69/10$, compared with $139/20$ for the best preceding bound. A strong pilot moves even the power law of the transition.

## Matching lower bound with intermittent changes

Suppose along a sequence that $n$ is little-oh of the proposed minimum. We show that testing the [two hard alternatives](campaign61_renewal_band.md#lower-prices-and-the-sign-that-often-survives) is impossible at this horizon. Pass to subsequences so the ratios compared below converge in $[0,\infty]$. Write $x\gg y$ in this argument to mean $y=o(x)$. If $n=o(N_C)$ the constant-frequency argument suffices. Hence assume $n\gtrsim N_C$. Put $\gamma_0=\gamma$ in the interior. Use $\gamma_1=\gamma$ if $n=o(N_R)$, else $\gamma_1=\gamma H_0/H_1$ at the current setting. In the latter case $V_g\gg nEr$ and $v=o(P)$ since $n=o(R_*),o(N_v)$. The baseline gains satisfy
\[
 b_i=\gamma K_0/(\gamma_1 K_1)-1=O(E).
\]
Throughout the following mixtures require conditional effective means
\[
 \mathbb E g_0=\gamma A,\quad \mathbb E g_1=\gamma_1 A,\quad
 \mathbb E X_0=\mathbb E X_1,\qquad
 K_0\mathbb E[g_0 X_0]=K_1\mathbb E[g_1 X_1],
\]
where $A$ stays bounded above and below. Subscripts here indicate law, and the expectation is conditional on the public past and announced threshold. Conditional covariance in each law will be $O(E)$. The two experiments then agree on the coin and shared-positive probability. The discrepancy on unshared positives is $O(PDE+sP^2 E)$ by subtracting the shared-weighted fresh product. Its divergence is $O(1/N_T+1/N_B)$ because unshared positive probability is comparable to $P^2$. The same fresh bound, together with the [chosen single or pilot bound](campaign61_renewal_band.md#when-both-variation-budgets-bind), makes total divergence vanish. All pilot gains stay strictly below one.

In each case use a sign $U\in\{0,1\}$ with initial probability $p$ of one. Write $m$ for its conditional probability given the transcript so far in each of the two models. We maintain the **same** $m\in[p/2,3p/2]$. Freeze a small constant $\kappa>0$ and use a large fixed $B$. The slow variable will have modulation $1+d(U-p)$, $d=BE/p=o(1)$. The fast one will have modulation $1+a_i(U-m)$ in law one, with
\[
 A_0=1+d(m-p),\qquad a_i=\frac{A_0 b_i}{d m(1-m)} .
\]
Then the mean multiplier of the slow variable is $A_0$, the fast multiplier has mean one and their product has mean $A_0(1+b_i)$. A sufficiently large $B$, independent of $\kappa$, makes the fast modulation admissible. Expected fast movement apart from any baseline is at most $O(p)$ per date, by charging the distance to one twice.

### Slow lock

If $V_g\gg nE$ take $p=\kappa\min(1,V_g/n)$. In both laws set $X=1+d(U-p)$. Use $g=\gamma$ in law zero and $g=\gamma_1(1+a_i(U-m))$ in law one. The conditional equalities hold with $A=1$. Given a disclosed coin, update $m$ only from that coin. Given another arm do not update it. Restore the sign distribution to this target after the recorded bit, with the minimal expected number of switches. The coin-only posterior stays $O(p)$ before reset because the modulation is bounded. Conditional on it, or without it for another arm, observing a hit costs $O(pW)$ in expected switches. This is the binary prior times its complement times twice the difference in the two conditional success probabilities.

The coin update changes $m$ by $O(pd)$ on reuse and $O(spd)$ otherwise. Its conditional variance is $O(sp^2d^2)$. When $m$ would exit the stated interval, restore its target to $p$. Each such reset spends at least $p^2/4$ of squared deviation from $p$. The expected number is $O(nsd^2)$ by telescoping. Coupling to the reset prior costs only $O(p)$ additional switch probability on those dates. The expected total lock variation is therefore
\[
 O(ndp(W+sd^2))=O\left(nE(W+sE^2/p^2)\right)=o(V).
\]
For the last equality use $V\gg nE(W+sE^2)$. If $V_g/n$ tends to zero, also use the first cube-root comparison $V V_g^2\gg n^3sE^3$ unless $V\gg nE$. In that latter case $E/p=o(1)$ is enough. The gain budget has expected use $O(np)+O(nEr)$ and can be met outside an arbitrarily small event by taking $\kappa$ small.

### Slow gain

In the remaining case $V_g=O(nE)$ so $V\gg nE$ by the public-cycle bound. Set $p=\kappa\min(1,V/n)$. Put $g=\gamma_a(1+d(U-p))$ in law $a$. Keep $X=1$ in law zero and use $X=1+a_i(U-m)$ in law one. This time $A=A_0$. Expected lock variation is $O(np)$.

If $v>P$, the single means can differ below detection over $n$ trials because $n=o(N_v)=o(N_R)$. Use the same baseline gain in both laws. The two pilot means conditional on the sign are now identical. Update $m$ by the pilot bit only. The update has conditional variance $O(vp^2d^2)$ since $\gamma$ is interior. If $v\le P$ make no pilot update. Restore the other outcomes to the unchanged prior. Their expected switch cost is $O(p(P+s))$, including the coin response. For the mixed arm this follows by bounding total variation by the mass of all outcomes except an unshared miss, $O(s+P^2)$, for both signs. The same reset calculation gives expected gain variation, **in addition to** the baseline movement, at most
\[
 O\left(nE(P+s+\mathbf1_{v>P} vE^2/p^2)\right)=o(V_g).
\]
Indeed $V_g\gg nEs$ by the successful-coin calendar. For the $P$ term, either $V_g\gg nEr$ for the masked single, or $s\gg r$ from $N_C=o(N_R)$, and $P=o(r)$. When $v>P$ we have $s\gg r\gg E^2$. If $p$ stays fixed this handles the last term too. Otherwise the reverse cube-root bound gives $V_g V^2\gg n^3 v E^3$ unless $V_g\gg nE$, which was already covered.

In either case stop changing a nuisance before exceeding its allowed variation, retaining the last admissible pair thereafter. With $\kappa$ sufficiently small and then $h$ sufficiently small, truncation alters the laws with arbitrarily small probability by Markov's inequality. Up to that event the conditional divergences give the claimed impossibility of high-confidence testing. This proves the matching order.

### One loss before calibration

A fixed number $e$ of altered or missing recorded bits does not change these orders. The posterior calculation for a damaged prefix could itself be unreliable. Instead buy $2e+1$ successive blocks, starting the decision rule over in each. Give each block the full original upper bounds on variation. Require block failure probability below the overall allowance divided by $2e+1$ and take a median of the estimates. To see the guarantee even under selective loss, condition on the past at the start of a block and compare to a coupled run with its reports left undamaged. A clean block with a wrong estimate requires failure in this latter experiment. Extend the instrument strategy after a would-be alteration in any admissible way, keeping its past fixed. A union bound over fresh starts suffices. At most $e$ blocks contain a loss. This covers a failure before a reference exposure as well as a lost reference bit. It does not cover destruction of the right to make future reference requests.

An efficient explicit estimator attaining both cubic terms without a minimax step remains open. The reverse prediction to the [finite schedules](campaign61_renewal.md) is to tag both the outcome and the setting that can change quickly. Test whether a low-frequency gain pilot can replace the late authoritative label on only those dates whose histories still carry posterior dispersion.
