# LX joint experiment 1 · What can the band controller learn?

[Joint plan](campaign60_plan.md) · [Predictions](sixty/receive.md) · [Population checks](../artifacts/campaign60/receive.json) · [Timing certificate](../artifacts/campaign60/receive_timing.json) · [Code](sixty/receive.py) · [Exact game](sixty/receive_timing.py) · [Tests](../test_composition60_receive.py)

A hidden reference can travel in three different ways here. If the instrument changes before a private request, randomizing the request lets a controller exploit even a **vanishing and unannounced** probability of sharing. If each threshold has its own gain, the rarely used fresh pair sets a second transition price. If the gain and the sharing probability both follow the threshold, one can cancel the physical change by the other. We can then need the fresh price even with frequent reuse.

These are results for a specified receiver. The [exact timing result](#a-gain-step-on-exact-reports) concerns entire positive reports. It gives six dates with one step, seven with one step and an omission, and **ten with one step and one false report** under adaptive requests. The last cost is twelve with a fixed schedule. The [Green return](#returning-the-paid-reference-to-green) tests the need for the same physical reference on another instrument.

## Keep the observations distinct

The [LIX hard pairs and band estimator](campaign59_shortbands.md) and [mixed receiver](campaign59_leak.md) fix the base experiment. Use squared threshold $y$, dimension $2b=4,5,6$, $\alpha=5/2$ and a hidden squared scale $S\in(0,1]$ with
\[
 F(y)=A y^\alpha(1-cy+O(y^2)).
\]
Keep the common positive validity interval, bounded remainder and coefficient, $A$ bounded above and away from zero, and constants broad enough for the two controls. The point has squared radius $S U^{1/b}$ for a fresh uniform $U$. Write
\[
 H=H_b(y)=\mathbb E\min(1,(y/S)^b),\qquad K=H_{2b}(y),\qquad Q=K-H^2.
\]
Request one thinned bit at a time. Thinning keeps a positive answer with probability $g\in[g_0,1]$, $0<g_0<1$, **once** for the whole answer. Each request starts anew.

| Request | Positive answer | Probability |
|---|---|---|
| $R$ | One hit, equivalently repeat the identical point | $gH$ |
| $T$ | Two hits after a guaranteed restart between the points | $gH^2$ |
| $J$ | Two hits, fresh points, entire scale shared with probability $\rho$ and otherwise restarted | $g(H^2+\rho Q)$ |

There is no latent rejection count, retained acceptance flag or cross-trial reuse. The disclosed-coin control reveals the branch of $J$ unthinned, retaining the same cost for each trial, including an unused one. Clock-only reuse will change $K$. Free simultaneous measurements and a pair with disclosed radii are different experiments.

Work at fixed high confidence. For small fixed error in $c$ allow all $y\le4h$ and put $E=h$. For error of order $h$ allow every $y$ and put $E=h^2$. Constants in the rates depend on the class and accuracy factors. Define
\[
 D=h^\alpha,\qquad P=P(h)=h^{\min(b,\alpha)}(1+\mathbf1_{b=\alpha}\log(1/h)),\qquad r_*=D/P.
\]
At settings comparable to $h$, $H\asymp P$ and $Q\asymp K\asymp D$. In particular $P^3=o(D^2)$ even in dimension four. Squared radius and scale have different small probabilities.

For a three-setting vector $V$ define $B_m(y)=(V(y)-2^{-m}V(2y))/y^\alpha$. When $V=H_m$, the identity $H_m(y)/y^m=1+m\int_y^1 F(s)s^{-m-1}\,ds$ gives
\[
 B_m(y)=m A(C_0-cy C_1+O(y^2)),\qquad C_j=\int_1^2 t^{\alpha+j-m-1}\,dt.
\]
Thus $C_0(B_m(h)-B_m(2h))/(h C_1(2B_m(h)-B_m(2h)))$ recovers $c$ to $O(h)$. The same holds for $V=Q$ with $m=2b$. At $b=2$ the subtracted $H^2$ has form $a y^4+O(y^{9/2})$, and at larger $b$ it is $O(y^{9/2})$. Any common positive multiple of $V$ works. Errors at most a sufficiently small multiple of $DE$ times that multiplier suffice.

## Learning without a promised frequency

At trial $t$ let $(g_t,\rho_t)$ be chosen from the past **before** the next private independent uniform choice among the nine combinations of $R,T,J$ and $h,2h,4h$. Count positives separately in each bin and multiply by nine. Their predictable cumulative means at date $n$ are
\[
 G_n H,\qquad G_n H^2,\qquad G_n H^2+B_n Q,\qquad
 G_n=\sum_{t\le n}g_t,\quad B_n=\sum_{t\le n}g_t\rho_t.
\]
In particular a contrast has one common multiplier across all settings, even if a past bit changed the future instrument. This compares cumulative means, without conditioning on a future stopping date.

Stop at the earlier of $L/E^2$ observed mixed positives across the three $J$ bins, or $N_0=\lceil L/(D r_* E^2)\rceil$ trials. Round the positive count up. Use the paired band on $J-T$ if it won strictly before the cap and the single band on $R$ otherwise. Here $L$ is a sufficiently large constant. With high probability at the stopping time $N$,
\[
 D E^2\left(Nr_*+\sum_{t\le N}\rho_t\right)\asymp L.
\]
In particular there is no need to test for positive sharing before attempting a purchase.

To justify stopping, a count $X_n$ with bounded nonnegative increments at most nine and predictable sum $\mu_n$ obeys, simultaneously at all dates with fixed high probability,
\[
 |X_n-\mu_n|\le C\lambda\mu_n+C'/\lambda,\qquad 0<\lambda\le1/9
\]
for each preset $\lambda$. Indeed $e^{\pm\lambda x}\le 1\pm\lambda x+C\lambda^2 x$ on this range. Multiply the resulting conditional bounds to obtain the two exponential supermartingales, then stop at first crossing. Use a union bound over the fixed list of bins and tilts. With $\lambda=\delta E$ for small fixed $\delta$, the background at the cap is $O(P^2 N_0)=o(L/E^2)$. At a mixed stop, bounded overshoot gives $B_N D\asymp L/E^2$ and each contrast error is at most a small multiple of $B_N D E$ by taking $\delta$ small and $L$ large. At the cap $B_N D=O(L/E^2)$ and $G_N P\asymp L/(r_*^2 E^2)$. Use $\lambda=\delta E r_*$ on the singles to meet the other tolerance. These estimates give the displayed pathwise bill. There is no comparison to a counterfactual path on which a different controller would have changed the instrument.

For constant $\rho$, the expected bill is bounded by the cap and by $O(L/(\rho D E^2))$ when $\rho>0$, since the conditional mixed-positive probability per trial is at least a constant times $\rho D$. Thus up to constants
\[
 N_{\rm calendar}(\rho)=\frac{1}{D E^2(\rho+r_*)}.
\]
This matches the [LIX lower bound](campaign59_leak.md#paying-for-both-measurements) even against an observer told the coin and supplied both radii, censored at $4h$ in the fixed-accuracy comparison. Take constant unit gain and sharing, and the two LIX alternatives for the desired accuracy. Expected-cost lower bounds follow by truncating at a sufficiently large multiple of the alleged expected cost, leaving a fixed confidence gap. Disclosure by itself does not change this coefficient order.

**Detection has a different bill.** With settings restricted to $y\le4h$, distinguishing zero sharing from fixed $\rho=C r_*\le1$ at fixed confidence needs $\Theta(1/(D r_*))$ trials for hidden coins and $\Theta(1/r_*)$ for disclosed coins. In the first case count any mixed positive at $h$. Under zero sharing the union bound tends to zero since $P^2/(D r_*)\to0$, and under the alternative use the positive lower bound. Conversely couple the same base law with the two locks. The per-request bit laws differ by at most $O(D r_*)$ even at adaptive requests. With disclosure couple until the first reuse. This test assumes a separated alternative. There is no finite certificate for zero versus an arbitrarily small positive frequency.

### Public alternation and damaged bits

Under at most $s$ joint changes a public nine-request cycle works at completed cycles. Replace the parameters within each cycle by the parameters at its start for the compensator comparison. There are at most $s$ affected cycles, each costing $O(P)$ on a single bin or $O(D)$ on a mixed or fresh bin. Apply the same concentration to the true predictable sums, now with at most nine positives of overshoot. With $d$ silent reports at known dates and $e$ wrong sampled bits, use zero for silence. Sufficient error budgets, with a small constant depending on $L$, are
\[
 sD+d+e\lesssim 1/E,\qquad sP+d+e\lesssim 1/(r_*E).
\]
In particular one change, one lost bit and one wrong bit together cost no change of order. An omitted trial is still charged. The same bounded offsets apply to the stopping count even if damage controls subsequent choices. These sufficient bounds need no stochastic law for the damaged values. If an arbitrary calendar can predict the public request, it can also implement the adverse setting-specific gains below. The private choice prevents this alignment.


## A second transition when the threshold carries its own gain

Suppose now that $g=g(y)$ can be any admissible function of threshold, held common to its three requests. Sharing $\rho$ is fixed, unknown and independent of all draws. Keep one threshold common to both points in each trial. The order for the full class is
\[
 \boxed{\quad N_{\rm hidden}\asymp
 \frac{1}{E^2\left[D^2+(\rho D)^2/(\rho D+P^2)\right]},\qquad
 N_{\rm disclosed}\asymp \frac{1}{E^2(D^2+\rho D)}.\quad}
\]
As in the calendar result these are attainable expected costs at each $\rho$ with no input lower bound. The lower bounds are worst-case costs at fixed $\rho$, even if supplied. For hidden coins there are **two scales**. The first improvement on the fresh-pair order occurs for $\rho$ above order $P$. The direct shared order $1/(\rho D E^2)$ takes over at order $P^2/D$. For $b=3$ these coincide up to constants. Coin disclosure brings the crossover down to $D$ in all three dimensions.

### A four-setting inverse

The reliable but expensive backup is $T/R=H$. Sample $R,T$ with cost of order $1/(D^2 E^2)$ to recover each marginal to small absolute error $DE$. The $T$ numerator has standard error $O(P/\sqrt n)$ and its divisor is comparable to $P$. No hit means no empirical division, so treat an invalid denominator as a failed estimate. The budget makes that event rare.

To exploit reuse, measure $Z=R/(J-T)=H/(\rho Q)$ at $y=th$, $t=1,2,3,4$. For disclosure, replace $J-T$ by the frequency of a shared branch **and** a positive bit, of mean $g\rho K$. Using $K$ in place of $Q$ changes only a nuisance coefficient. Relative errors of order $E$ in $Z$ cost, up to constants,
\[
 \frac{\rho D+P^2}{(\rho D)^2 E^2}\quad\text{or}\quad
 \frac{1}{\rho D E^2}
\]
respectively. This follows by the variance bound for the difference and the smaller marginal price since $\rho D\lesssim P$. A constant number of settings and the union bound suffice.

Here is the algebra, with $a$ and $\ell$ denoting nuisance constants local to each row. The second coefficient carried by the joint band is denoted by $c'$ and is $c$ for full sharing. Terms shown are inside a common positive scale for each column.

| $b$ | $H$ up to its leading multiplier | $Q$ or $K$ up to its leading multiplier |
|---|---|---|
| $2$ | $y^2(1+\ell\sqrt y+a y^{3/2}+O(y^2))$ | $y^\alpha(1-3c'y+a' y^{3/2}+O(y^2))$ |
| $5/2$ | $y^\alpha(\log(1/y)+\ell+cy+O(y^2))$ | $y^\alpha(1-5c'y/3+O(y^2))$ |
| $3$ | $y^\alpha(1+\ell\sqrt y+cy+O(y^2))$ | $y^\alpha(1-7c'y/5+O(y^2))$ |

These follow by integrating the marginal formula above. For instance $H_2=a_0 y^2-4A y^{5/2}+(4/3)Ac y^{7/2}+O(y^{9/2})$. The leading constants and their reciprocals are bounded on the stated class. In dimension four $H_2^2$ changes $a'$.

* At $b=2$ fit $\sqrt t Z$, and at $b=3$ fit $Z$, to $u+v\sqrt t+w t+x t^{3/2}$. The Vandermonde system is invertible. The estimate $w/(hu)$ targets $3c'$ and $c+7c'/5$, respectively.
* At $b=5/2$ fit $Z$ to $u+v\log t+w t+x t\log t$. The second derivative of any such combination has a linear numerator after multiplication by $t^2$. Four distinct zeros would force two zeros of that numerator and hence a zero function. Now $w/h$ targets $5c'u/3-cv$. At full sharing use $w/[h(5u/3-v)]$.

All fits have residual $O(h^2)$ relative to the leading amplitude, including the logarithmic row where products with the growing logarithm have been retained. The denominator in the logarithmic formula has the size of that amplitude. Thus the combined coefficient error is $O(h+E/h)$ with a tunable constant on the stochastic term.

### Acquiring the right arm

A short independent pilot makes the choice without knowing $\rho$. Write $\mu=g(h)\rho Q(h)\asymp\rho D$. At geometric batch sizes $n$ up to a constant times $\Lambda/D^2$, $\Lambda=C\log(1/h)$, test whether the empirical $J-T$ at $h$ exceeds a sufficiently large multiple of
\[
 P\sqrt{\Lambda/n}+\Lambda/n .
\]
Bernstein's inequality bounds the error by a fixed multiple of $\sqrt{(\mu+P^2)\Lambda/n}+\Lambda/n$ at all checkpoints except with probability $O(h^a)$ for any prescribed $a$ by increasing $C$. Absorb $\sqrt{\mu\Lambda/n}$ into $\mu/4+C'\Lambda/n$. On this event a trigger gives a constant-factor estimate of $\mu$. It occurs by order $\Lambda(\mu+P^2)/\mu^2$ if this is below the cap with enough slack. At the cap without a trigger $\mu\lesssim PD$. Use a fresh final batch at the cheaper estimated price, always capped by a large multiple of the backup price. The pilot costs at most order $\Lambda/[D^2+\mu^2/(\mu+P^2)]$ on the good event. Its relative overhead tends to zero as $\Lambda E^2\to0$, and the rare failure times the capped budget is negligible upon increasing $a$. With disclosure replace the difference by the joint branch-positive count, drop the $P$ term in the trigger and use the same argument. This is a fixed-confidence guarantee with an expected bill. The unknown instrument cannot promise the shorter deterministic deadline before learning the arm.

### How to hide all the singles

Use the [two LIX alternatives](campaign59_shortbands.md#can-another-measurement-strategy-improve-the-orders) indexed by $i=0,1$. For fixed error the compensating mass on $[1/16,1/8)$ gives $\Delta H=O(y^{\alpha+1})$ and $\Delta K=O(y^{\alpha+1})$ on the allowed range. For shrinking error the change $-A s^{\alpha+1}(h-s)_+$ gives $\Delta H=O(h^{\alpha+2-b}y^b)$ and $\Delta K=O(h^2 y^\alpha)$ below $h$ by the same integral, with no change above. In particular
\[
 |\Delta H|\lesssim DE,\qquad |\Delta H|/H_0\lesssim E r_*,\qquad
 |\Delta K|\lesssim E y^\alpha .
\]
Take gain $\gamma$ in the interior for the first law, and $\gamma H_0/H_1$ for the second at each informative threshold, with common gains elsewhere. The $R$ laws coincide. The $T$ difference has size $O(P(y)DE)$ and contributes $O(D^2 E^2)$ chi-square divergence. The extra difference in $J$ is $O(\rho E y^\alpha)$ because $\Delta Q$ and the gain perturbation on $Q$ have that order before multiplication by $\rho$. Consequently the extra divergence is bounded up to constants by
\[
 \frac{\rho^2 E^2 y^{2\alpha}}{\rho y^\alpha+P(y)^2}
 \lesssim \frac{(\rho D)^2 E^2}{\rho D+P^2}.
\]
Divide through by $y^{2\alpha}$ to check monotonicity at small $y$. With disclosure averaging the conditional divergences instead gives $O(\rho D E^2)$ for the shared branch. The bounds hold conditional on any adaptive choice of the arm and setting. If $v$ bounds each divergence, the squared likelihood ratio has second moment at most $(1+v)^n$ by iterated conditioning. The usual two-point test and truncation give the lower prices. The class lower bounds do not assert these prices for classification among three specified clock laws.

**Loss on varying the lock as well.** With the coin hidden let $\rho_0$ be fixed in the interior and at small thresholds choose
\[
 \rho_1(y)=\rho_0\,\frac{\gamma Q_0(y)}{g_1(y)Q_1(y)}.
\]
It stays within a relative $O(E)$ of $\rho_0$, and keeps $J-T$ identical under the two alternatives. Elsewhere use the original lock where the laws agree. Only the fresh price remains even though sharing is frequent. This explains the timing requirement on the private calendar. If each arm could also have its own unobserved gain, match the three positive probabilities separately by the corresponding ratios, making even the backup impossible. These obstructions require that the adverse instrument can condition on the respective request.


## Clock-only reuse and the four-ball endpoint

For the actual time and selection laws let $S=X/(X+E_1)$ with $E_1$ a fresh unit exponential independent of the positive clock $X$. Reuse only $X$ on the locked branch, drawing $E_2$ independently. A weighting by $S$ may change the conditional exponential law and is excluded here. For $T_i=U_i^{1/b}$ and the Laplace transform $\mathcal L$ of $X$,
\[
 K_X(y)=\mathbb E\,\mathcal L\!\left((T_1/y-1)_++(T_2/y-1)_+\right),\qquad
 F(y)=\mathcal L(1/y-1).
\]
The [previous expansion](campaign59_leak.md#which-part-of-the-clock-stayed-fixed) directly integrated its second-order remainder for $2b>\alpha+2$. At $b=2$ this would fail. Instead **subtract the two placements before expanding**.

Set $r=\max(T_i)$, $x=\min(T_i)/r$. Their density is $2b^2r^{2b-1}x^{b-1}$. In $K_X(y)-2^{-2b}K_X(2y)$ the part $0<r<1/2$ cancels by dilation. On the surviving shell the integrand is $F(y/(r(1+x)-y))$ except when $x\le y/r$, where it is $F(y/r)$. Replacing the clipped value by the displayed expansion argument costs $O(y^{\alpha+1+b})$ after integration. Indeed their arguments differ relatively by $O(y)$ there, and the two-term expansion bounds the difference by $O(y^{\alpha+1})$. On the whole shell the resulting expansion is
\[
 A y^\alpha(r(1+x))^{-\alpha}
 \left[1-\frac{(c-\alpha)y}{r(1+x)}+O(y^2)\right].
\]
Write $I_p=\int_0^1 x^{b-1}(1+x)^{-p}\,dx$. The $r$ moments are exactly $C_0,C_1$ for $m=2b$ by $t=1/r$. The paired band therefore recovers
\[
 c'=(c-\alpha)\eta,\qquad \eta=I_{\alpha+1}/I_\alpha
\]
with $O(h)$ error in **all three dimensions**. Subtracting $H^2$ still preserves the conclusion. In dimension four the conversion $\eta$ is about .656722 and the time and selection coefficients become 1.09454 and 1.91544.

For the four-setting inverse one also needs the uncut expansion. Integrate first in $x$ and denote the resulting kernel as a function of $v=y/r$ by $f(v)$, including $x^{b-1}$. Then
\[
 K_X(y)=2b^2 y^{2b}\int_y^\infty f(v)v^{-2b-1}\,dv,
\quad f(v)=A v^\alpha (I_\alpha-(c-\alpha)v I_{\alpha+1}+O(v^2)).
\]
The first formula follows by changing variables, the second by the shell calculation at $r=1$. The kernel is bounded at infinity. Integrate the two leading powers explicitly to a fixed small cutoff. For $b=2$ the remainder integral converges at zero, leaving a constant times $y^4$ and a controlled $O(y^{\alpha+2})$ error. For larger $b$ the remainder contributes $O(y^{\alpha+2})$ directly. This proves the joint column of the inverse with the new $c'$. Use
\[
 \widehat c=
 \begin{cases}
 \alpha+w/(3\eta hu),& b=2,\\
 (w/h+5\alpha\eta u/3)/(5\eta u/3-v),& b=5/2,\\
 (w/(hu)+7\alpha\eta/5)/(1+7\eta/5),& b=3 .
 \end{cases}
\]
The upper prices use the same moment orders. The broad LIX lower alternatives need not be exponential clocks.

### A charged unequal pair identifies what was locked

At the second placement also permit $zy$ for fixed $0<z<1$. Measure a fresh pair at the same ordered thresholds to remove $H(y)H(zy)$. Assume the kind of lock is fixed, with a common nonzero probability across the two comparisons. Divide the new contrast by the old one. If the gain can depend on the ordered pair, pay for $R$ at the first threshold under each pair setting and divide by it before comparing. If the sharing probability can also follow the pair, this cancellation can fail. The extra menu is used here to classify the mechanism. It was excluded from the preceding common-threshold lower bounds.

To leading order the ratios for full and clock-only sharing are
\[
 L_F(z)=z^b+\frac{b}{B}\frac{z^\alpha-z^b}{b-\alpha},\quad
 B=\frac{2b}{2b-\alpha},\qquad
 L_X(z)=\frac{\mathbb E(T_1+T_2/z)^{-\alpha}}{\mathbb E(T_1+T_2)^{-\alpha}} .
\]
Use the logarithmic limit when $b=\alpha$. For full sharing integrate the two conditional probabilities against $\alpha r^{\alpha-1}\,dr$ on $r=S/y$ split at $z,1$. This limiting integral follows by CDF convergence on bounded intervals and an integrable tail of order $r^{\alpha-1-2b}$ by partial integration. For clock sharing the Laplace argument with the two thresholds gives the stated limit by domination by a constant times $(T_1+T_2/z)^{-\alpha}$ after dividing by $y^\alpha$. For both, the independent product is lower order.

**The strict inequality $L_X(z)>L_F(z)$ holds at every unequal ratio.** Put $u=\alpha/2,\ v=b-u,\ d=\log(1/z)$. The function
\[
 f_0(r)=e^{ur}\min(1,e^{-br})
\]
has normalized autocorrelation
\[
 C(d)=\frac{v e^{-u|d|}-u e^{-v|d|}}{v-u}
\]
by separate integration on its two exponential sides, with the limit $(1+u|d|)e^{-u|d|}$ when $u=v$. The full ratio is $z^u C(d)$. To express the clock ratio, integrate the product of $\Pr(T_i e^r\le E_i)$ at log arguments $r,r+d$ against $e^{\alpha r}dr$. Integrating in $r$ first after conditioning on $T_i$ gives $\Gamma(\alpha)\mathbb E(T_1+T_2/z)^{-\alpha}$. Conditioning on the exponentials instead gives a correlation of translated copies of $f_0$, each weighted by $E_i^u$. Thus the clock ratio is $z^u\mathbb E C(d+W)/\mathbb E C(W)$, with $W$ the difference of two independent log exponentials under this tilt.

For $s,d>0$,
\[
 \frac{C(d+s)+C(d-s)}2>C(d)C(s).
\]
At $s=d$ the difference is the squared norm of the average of the two opposite translates of $f_0$ minus $C(s)f_0$, divided by $\|f_0\|_2^2$. It is positive because the average has corners at $\pm s$. By symmetry take $d\ge s$ and relabel to $v>u$ when unequal. Multiply the difference by $(v-u)e^{ud}$. The result
\[
 v(\cosh(us)-C(s))-u e^{-(v-u)d}(\cosh(vs)-C(s))
\]
increases with $d$. For equal rates multiply instead by $e^{ud}$ to get $(1+ud)(\cosh(us)-C(s))-us\sinh(us)$, also increasing. Average over the symmetric non-atomic $W$ to prove the claim.

| Dimension | Full ratio at $z=1/2$ | Clock ratio |
|---|---:|---:|
| 4 | .359835 | .392198 |
| 5 | .329942 | .382786 |
| 6 | .306218 | .376998 |

At fixed confidence and sufficiently small $h$, the positive gap costs order at most $(\rho D+P^2)/(\rho D)^2$ trials by the same variance bound, given a constant-factor lock estimate. This is cheaper than estimating the coefficient by the contrast. If only the coefficient matters when sharing is too rare, use the singles or the fresh backup as appropriate. Never infer the branch type at zero sharing.


## A gain step on exact reports

An exact date now returns $g_t x_i$ at a chosen coordinate $i$ of an arbitrary positive $k$-vector. Recover it up to a single positive factor. The unrestricted $x$ may be confined to an open box, and gain changes may be arbitrarily small. This is a timing comparison for calibration of a whole set of reports. It does not assert these minima for the smaller target $c$ on a specified clock family, or for Bernoulli samples.

**Fixed queries.** With at most $s$ gain changes, $d$ marked omissions and $e$ wrong reports the sharp cost for $k\ge2$ is
\[
 k(s+d+2e+1).
\]
Repeat a cycle of all $k$ labels $m=s+d+2e+1$ times. Two explanations agree off at most $d+2e$ dates. On the common dates the ratio of their profiles at the queried labels must be the ratio of their gains in reverse order. Thus that sequence has at most $2s$ changes. If the profile ratio is nonconstant, its cyclic list changes at least twice per round. Unroll the list losing at most one transition, delete the disputed dates losing at most two each, and at least $2m-1-2(d+2e)>2s$ remain.

Conversely, in any shorter fixed schedule a label occurs at most $s+d+2e$ times. Discard up to $d+2e$ of its dates, leaving at most $s$. Take two profiles with ratio identical except for this label. Along the retained dates the ratio changes at most $2s$ times. Assign successive changes alternately to the two gain paths to realize that ratio exactly, using an interior starting value and a ratio sufficiently close to one. Extend the gains over discarded dates without further changes. Mark up to $d$ omissions and distribute the remaining reports to disagree with at most $e$ from each explanation. This accounts for a shared deletion and two different alleged error sets.

### The adaptive optimum for three reports

Assume one gain change. For deterministic, exact, worst-case adaptive schedules the results are

| Damage | Fixed | Adaptive |
|---|---:|---:|
| None | 6 | 6 |
| One marked omission | 9 | 7 |
| One false report | 12 | 10 |
| Both | 15 | 11 |

An omission can always be repeated, and an adversary can spend it at the very first date. Restrict for the other lower bounds to profiles whose coordinate exponents are $0,1$ with minimum zero, and gain exponents $0,1$, in a known common base greater than one. Known positive multipliers per coordinate and a common initial gain scale put this game inside any open box. The two profiles $(0,0,0)$ and $(1,1,1)$ would be proportional so only the first is retained. The [finite verifier](sixty/receive_timing.py) keeps all pairs (profile, current gain) in masks indexed by changes and lies spent. At a requested coordinate and reported exponent $r=0,1,2$ it intersects with the pairs giving $r$ or moves any pair to the next lie count. It then admits either gain on spending the change. The stopping predicate is at most one surviving profile. Recursion requires some request succeeding for every report. This grants no extra power to the adversary beyond paths consistent with the final transcript. Restricting false reports to this alphabet suffices for the lower bound. Five dates without a lie and nine with a lie fail, in 109 and 1,258 memoized states respectively. Success at ten on this finite alphabet motivates the following upper bound on the entire positive domain.

Use labels $0,1,2$ and let $a_t$ denote the actual report at one-based date $t$. Start with $0120120$. Check these conditions in order.

1. If $a_3\ne a_6$, $a_2=a_5$ and $a_1=a_4=a_7$, finish with $212$.
2. Otherwise ask $1$ at date eight. If $a_4\ne a_7$, $a_2=a_5=a_8$ and $a_3=a_6$, finish with $02$.
3. Otherwise ask $2$ at date nine. If two explanations with different projective profiles remain, ask the unique exceptional label defined below at date ten.

For exact decoding one may enumerate alleged switch and error locations. After discarding an alleged error, take logs of the positive readings and solve the linear equations for profile and segment log gains, retaining feasible solutions. Nonpositive honest readings are excluded. This test determines whether all compatible profiles are proportional. No precision bound for taking logarithms is implicit.

Here is the certificate for all three branches. Delete the alleged lie of each explanation. If ratios on the remaining labels are nonconstant, at most two transitions imply exactly two ratio values, with one label exceptional. Both deletions must remove occurrences of that label, leaving precisely one occurrence in common. The table gives every possible surviving date by exceptional label before checking the actual values.

| Query word | 0 | 1 | 2 |
|---|---|---|---|
| $0120120212$ | 1,4,7 | 2,5,9 | none |
| $0120120102$ | none | 2,5,8 | 3,6,10 |
| $012012012$ | 1,4,7 | 2,5,8 | 3,6,9 |

The [certificate](../artifacts/campaign60/receive_timing.json) simply deletes zero, one or two positions, tests that all labels remain and three different colors would give more than two changes, then counts changes for each one-versus-two coloring. At an interior surviving date the ratio changes twice. Each history must switch on one of the two sides. In the table its two immediate neighbors are common dates, so the two gains switch immediately around it. Consequently a nonexceptional label read before and after that date must change value, and two reads on the same side must agree.

* In the first branch, $a_3\ne a_6$ forces the surviving exceptional date to be four or five. Date four forces $a_2\ne a_5$, and date five forces $a_4\ne a_7$. Both contradict the branch.
* In the second branch, $a_4\ne a_7$ forces date five or six. Date five forces $a_3\ne a_6$, and date six forces $a_5\ne a_8$.
* In the last branch a surviving endpoint at nine would require the first branch, and one at one would require the second. Indeed at an endpoint both gains are constant over the other eight dates. Their ratio must change next to the endpoint and any further change would also change that ratio there. The two deleted exceptional observations in those eight dates must differ because each is truthful in one history and the profiles have different relative value there. At an interior survivor both histories have spent their change and lie. A final request for the exceptional label distinguishes them because a later common observation of another label fixed the ratio of their last gains.

Finally all pairs with different profiles in the last branch have the **same** exceptional label. Fix one explanation. Its single lie must be on that label against every explanation with a different profile. Compare any remaining pair through a member of a different profile if needed. This proves the ten-date guarantee without assuming the location of either fault. The gain step must be counted as a change of state. Treating every disrupted reading as an independent fixed-address loss misses the gain from adapting the order.


### Buying a simultaneous reference

Allow a public choice of **two** distinct coordinates per date at the same gain. Charge both reports, and allow even a fresh unknown gain per date. A damaged or missing date can affect the whole pair. The ratio gives one edge on a three-vertex graph. Write $w=2e+d+1$. The sharp fixed price is $\lceil 3w/2\rceil$ dates and the adaptive price is $3e+2+d$. Each costs twice as many scalar reports. Thus one lie now costs five dates, ten reports. On the one-change instrument this guaranteed construction uses as many reports as the adaptive single-query optimum while halving elapsed dates. The lower bound here allows unrestricted changes.

Indeed for two candidate profiles the ratios differ on all edges crossing a cut of unequal coordinate ratios. Every cut must have multiplicity at least $w$, since otherwise gains align the agreeing pairs exactly and the remaining dates split into $d$ omissions and two lie sets. Use profiles sufficiently near each other to keep gains interior. Summing the three cut conditions gives the lower price. Balanced multiplicities on the triangle attain it. Repeating erasures gives the adaptive upper bound. For the lower bound erase the first $d$ pairs, and take candidate triples
\[
 (1,1,1),\qquad (a,1,1),\qquad (1,1/a,1)
\]
with $a$ close to one and distinct from it. Each edge has two candidates with the same ratio. Normalize the first reported coordinate by the free gain. Until a candidate falls, the majority reply spends one lie across the three. Two survivors then need the sum of their remaining lie allowances plus one further date, by dividing contrary answers between them. The initial sum of allowances plus one per candidate decreases by at most one per date through the majority stage, giving $3(e+1)-1$ dates. This is the same three-candidate lower mechanism as on the [braid with freshly purchased suffixes](campaign60_movement_phase.md#exact-payment-with-an-independently-installed-suffix-each-time). The physical controls differ, one using a second coordinate and one a zero.

Conversely, the single-query timing proof for **arbitrary nonzero triples** works also on the phase exponents in $\mathbb F_{13}^{\times}$. It uses only multiplicative equality and a base with three distinct powers for the lower game. Enumerate field elements in place of solving real log equations. Quadratic values on $(0,1),(1,0),(1,1)$ determine a binary quadratic form by subtraction. If those three values may be any nonzero triple and only these directions are permitted, the same dates recover the whole projective form. The actual four marked knots constrain the profiles and allow more directions. Their [six-date result for one change and one lie](campaign60_movement_phase.md#keeping-the-original-four-braids) shows why the ten-date universal guarantee cannot be used as their lower bound.

## Return to the recorded signals and finite actuators

All numbers here are population calculations, with no simulation at the large sample budgets. The [archive replay](sixty/receive.py) uses the [three single readings](../artifacts/campaign59/shortbands.json) and [full pair](../artifacts/campaign59/doubleball.json) at every old setting, multiplying the middle gain by $1+10^{-5}$ relative to the other two. At any setting $R^2/T=g$. In the five-ball time example at $h=2^{-16}$ the paired estimate moves from 4.163150 to **3.447557**, changing the nearest intervention from time to weight. Gain repair restores 4.163150. The classification boundaries near zero drift lie at about $-8.783425$ and $+8.268988$ ppm by bisection. The estimate is fractional linear in that one multiplier with nonzero denominator in the bracket. A one-step fault on the final two readings of a single pass admits another explanation in which those two coordinates themselves changed. The six-date path resolves that ambiguity for arbitrary positive triples.

For an unknown mixed branch subtract the fresh baseline and divide by the local gain. Applying the paired band to this quantity gives 4.163152 at both $\rho=1$ and $1/256$ on that example. The small change from 4.163150 is the subtracted $H^2$. Full gain estimation is unnecessary under the four-setting prescription. Adding only $3h$ by the actual [clock quadrature](fiftyeight/radial.py) gives

| Dimension | Time at $h=2^{-8}$ | Selection at $2^{-8}$ | Time at $2^{-16}$ | Selection at $2^{-16}$ |
|---|---:|---:|---:|---:|
| 4 | 2.38309 | 2.80751 | 4.14478 | 5.38034 |
| 5 | 4.16577 | 4.66889 | 4.18920 | 5.44419 |
| 6 | 4.13335 | 4.63061 | 4.17449 | 5.42653 |

Time and selection target $25/6$ and $65/12$ respectively. The two interior-node quadratures differ by less than $2.4\cdot10^{-6}$ in the final estimates with the outer readings kept fixed. The coarse failures are real for this decision rule. The additional compact control uses $F(s)=s^\alpha(1-cs)/2$ up to $1/16$, constant until the remaining unit atom, at all three target coefficients. It checks the new inverse against four different gains and three lock frequencies down to $\sqrt h$. At $h=2^{-20}$ all nine errors are below .0013. No rigorous quadrature error certificate for the intervention laws is claimed.

**Moving the actuator.** In the same five-ball time example keep the old gain checks but actually move the middle squared threshold on every arm by $+10$ ppm. After gain repair the result is **2.374261**. The sensitivity is about $5/2$ times the effect of the same relative recording drift. The reference cannot repair a threshold it never measured.

For worst-case relative setting errors $\xi$ on the nominal bands, $|\Delta H_m|\lesssim m\xi H_m$ by the conditional power law. Thus $\xi\lesssim r_* E$ suffices for the singles and $\xi\lesssim E$ for a full pair with an adequately small constant. With a common shifted threshold for the three arms at a setting, $|\Delta Q|\lesssim \xi D$ and the same latter tolerance works for the mixed contrast and four-setting fit. Clock-only pairs obey the same bound at this order since conditional on the two scales the product has log slope at most $2b$. If the mixed and fresh arms have separately displaced settings, the residual fresh term can be $O(\xi P^2)$ even as $\rho$ vanishes. Sufficient for the contrast then is $\xi\lesssim E\min(1,\rho D/P^2)$. These are upper requirements, with exact gain matching and the same error convention on squared thresholds. On an absolute uniform grid rounding to nearest, spacing a small constant times $h\xi$ suffices. For example $h=2^{-k}$ requires at most $k+\lceil\log_2(1/\xi)\rceil+O(1)$ fractional bits by this bound. Exactly representable dyadic settings can of course use their own exact grid.

## Returning the paid reference to Green

The [ellipse and displaced disk](campaign59_spiralgreen.md#which-scale-was-held-fixed) give literal competing histories. Keep the untransported round gauge on $\operatorname{diag}(1,1/2)$ of the disk. Its squared observation is $Y=U a(\Theta)$ with $a=5/8+(3/8)\cos(2\Theta)$, $\Theta$ the original direction. An independent renewal of a radial squared scale with exactly this distribution has the same unmarked single observation. Their independent sequences agree. On a calibrated two-point request with fresh directions, true renewal with a locked scale adds
\[
 \rho\operatorname{Var}\big(\min(1,y/a)\big)
\]
to the joint hit probability at threshold $y$. For example at $y=1/2$ the variance is strictly positive. A fixed ellipse with independent directions has zero such contrast. Sharing the **direction** instead of the radius in the ellipse gives exactly the same unmarked law as sharing scale in the renewal, even with separate thresholds and an arbitrary number of radial draws on each selected direction. Thus a reference flag for reuse alone cannot identify the mechanism. With no lower bound on frequency even distinguishing independent points from rare reuse has no finite uniform deadline.

At one independent uniform squared threshold on $[0,1]$ keep the miss bit times the preimage angular mark $\cos(2\Theta)$. Its mean is $\mathbb E[Y\cos(2\Theta)]=3/32$ for the ellipse and zero for the independent radial renewal. Transporting both gauge and chart removes this mark. At a displacement $j$ along the first coordinate in the original disk,
\[
 Y=(j^2-2jR\cos\Theta+R^2)/(1+j)^2,\qquad
 \mathbb E[Y\cos\Theta]=-\frac{2j}{3(1+j)^2}
\]
since $\mathbb E R=2/3$. Thus the unit displacement imitating scale motion gives $-1/6$, and the three-radius negative movement control gives $-1/8$. The first and second harmonics separate the two geometric errors. Two quadratures tolerate an unknown fixed angular origin. Independent origin redraw destroys this mean. If gain is fixed before sampling the mark and the uniform threshold and is bounded below, the magnitude remains bounded away from zero under these alternatives. A selector allowed to condition on the mark could manufacture an angular response.

### What survives on the paid inverse?

Use the [LIX five-state comparisons](campaign59_rayscan.md#a-paid-bit-reduces-the-number-of-slopes-and-the-precision-loss) and [LX physical heat menu](campaign60_measured_heat.md#a-physical-heat-inverse-on-the-green-receiver). First collapse each request to a **single** double-miss bit and allow an unknown gain at each setting. For any strictly positive table $P_0$ with the known margins, perturb within the margins to nearby $P_1$ with $|P_1-P_0|\le\delta P_0$ entrywise. Every nonnegative joint-event kernel then has readings $M_i$ with the same relative closeness. At all positive readings gain $\gamma M_0/M_1$ on the second table gives exactly the first thinned history, with interior $\gamma$ and small enough $\delta$. Zero readings coincide. This works even on every slope or heat setting and under adaptive requests. The [rational check](../artifacts/campaign60/receive.json) uses the uniform table and a $1/400$ alternating perturbation on its upper two-by-two block, gain $3/4$ on the control, on the four-by-four sixteenths heat grid. Every compensating gain lies strictly between $2/3$ and one.

One same-setting marginal event of known positive probability $V\ge M$ restores the reading via $V(gM)/(gV)$. With absolute errors $\epsilon\le g_0 V/2$ on the two probabilities, direct subtraction bounds the error by $4\epsilon/g_0$. If only a thinned success bit is offered per trial this requires a charged extra request held at the same gain. If the original two answer bits are retained under **one common gate**, a marginal can already be read from them. Individual independent gates on the two answers have different products. For the paid threshold-bin bit apply the ratio to each direct bin probability with the corresponding direct marginal, requiring a gain held through the relevant bin. Any structurally zero event needs no correction.

Thus on a fixed menu with positive reference minimum $V_{\min}$ and direct inverse multiplier $L$, it suffices to take
\[
 \epsilon\le\min(g_0 V_{\min}/2,\ .01\,g_0/(4L))
\]
for entry error .01. With $m$ scalar probabilities including the charged references, $\lceil\log(2m/.05)/(2\epsilon^2)\rceil$ independent trials per probability suffice for .95 simultaneous confidence by the bounded-variable inequality. The latent multipliers remain very different, 256 for installed rectangles, about 10,710 on the eight-setting uniform menu with its additional bit and about 991,935 even on the optimal heat grid. Calibration cannot improve the heat obstruction since unit gains and exact marginal readings are allowed. Conversely, if only the one-date marginal and the joint event are unknown, matching to a guaranteed fresh repetition under the same gain restores that marginal as $T/R$, exactly the expensive fallback on the bands. A fresh repetition must actually restart the law.

## What travels and what remains open

The [marked braid comparison](campaign60_movement_phase.md) and this receiver both lose a reference. A zero of a positive-gain report survives any gain change, while distinguishing close positive reports can require a second measurement. Ordering is itself a resource in the ten-date experiment. Conversely, treating every observation as a fault independently discards the restriction on legal gain paths. The Green tests show why a timing flag is incomplete unless it names what was held fixed. The crossover with branch disclosure gives a quantitative difference between seeing a reference and being able to buy one.

For the next comparison, impose a bound on total variation of the setting gains and lock frequencies instead of a number of switches. The adverse matching above predicts the first obstruction at relative $E r_*$ in gain and $E$ in sharing on the small bands. Check simultaneous changes against a protected adjacent pair and a repeated positive marginal. For exact reports ask whether a deterministic adaptive controller still saves two dates with four coordinates or two changes. Return a candidate schedule to the paid Green bin inverse, charging actual near-zero marginals. The present results leave finite-precision exact timing, joint unknown margin estimation on arbitrary dependent paths, and an optimal unequal-threshold menu open.

Run from repository root with the usual dependencies.

~~~sh
python -B -m composition.sixty.receive --out /tmp/receive.json
python -B -m composition.sixty.receive_timing --out /tmp/receive_timing.json
python -B -m unittest test_composition60_receive
~~~
