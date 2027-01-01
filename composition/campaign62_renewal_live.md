# An unnamed pilot can earn its price with the first live reply

[Predictions](campaign62_renewal_predictions.md) · [Four-reply experiment](campaign62_renewal.md) · [New finite controls](sixtytwo/renewal_live.py) · [Exact and numerical receipts](../artifacts/campaign62/renewal_live.json)

## A second range of legal Green attenuations

Use the [actual sixteen direct Green readings](campaign61_renewal_references.md#green-with-two-unknown-multipliers), each with an independent pair $1/2\le g\le1$, $1/8\le\rho\le1/3$. For that bin let $T$ be the independent-table reading, $M$ the unknown joint reading, $v$ its known direct marginal and $Y=gT+g\rho(M-T)$ the measured channel. Retain the data channel and buy three pilots
\[
                  A=gv,\qquad B=g\rho v,\qquad C=s g(1-\rho)v,
                  \quad 0<s\le1 .
\]
Lose **one** pilot and its name. The exact surviving pair of names can always be identified precisely for
\[
                      0<s<1/7\qquad\text{or}\qquad 1/2<s<4/7.
\]

Indeed if $s<4/7$ then a pair containing $A$ has maximum at least $v/2$, and the other pair has smaller maximum. In the first range $C<B$, in the second $B<C$. The ratio of small to large for $AB$ runs through $[1/8,1/3]$, while $AC$ runs through $[2s/3,7s/8]$. The two ranges are disjoint precisely on these intervals below $4/7$. Throughout the gap, keeping $A$ fixed produces a common anonymous pair. At the two touching endpoints this can confuse the names even when the inferred multipliers agree. From $4/7$ on, use $BC$ with $(g,\rho)=(1,1/8)$ against $AB$ with $(g,\rho)=(7s/8,1/(7s))$. These give the very same pair $v(1/8,7s/8)$.

In the second range the **largest tolerance for recognizing names** is achieved at $s=5/9$. The distance in max norm between two differently named sorted pairs, divided by $v$, has minimum
\[
                         \min((2s-1)/8,(4-7s)/8).
\]
To see the first bound, compare $AC$ with larger coordinate $x\ge1/2$ against $AB$ with larger coordinate $y$. Their lower coordinates differ by at least $(2sx-y)/3$ in the indicated direction. Equating this with $y-x$ gives the optimum at $x=1/2$, $y=x+(2s-1)/8$ with both lock frequencies $1/3$. For $BC$ against any pair containing $A$ use the gap of their maxima, attained by $BC$ at $(1,1/8)$ against $AB$ at $(1/2,1/4)$. Inside $BC$ the smaller gap between individual names is at least $(2s-1)/6$. Thus bounded errors strictly below $v/144$ recover the names at the maximizer by finding a compatible pair. At equality the two balls touch. The low-$s$ regime can have larger name margins but amplifies additive error when solving for the missing multiplier.

**A working 26-bit certificate.** Put $a=A/v$ and $b=B/v$. Recover omitted pilots by $A=B+C/s$. For errors at most $\epsilon\le v/5000$ on all included channels, $|\Delta b|\le(14/5)\epsilon/v$ and the new $b$ exceeds $1/16.2$. Recover $M$ by $T+(Y-aT)/b$. The numerator of its error is
\[
                 \Delta Y-T\Delta a-(M-T)\Delta b.
\]
With $BC$ the last two terms combine to $-M\Delta B/v-T\Delta C/(sv)$. With $AC$ they combine to $-M\Delta A/v+(M-T)\Delta C/(sv)$. With $AB$ use direct substitution. As $T,M\in[0,v]$, all three numerators have magnitude at most $3.8\epsilon$. The reading error is below $62\epsilon$. The [earlier exact direct inverse](../artifacts/campaign61/renewal_references.json) has multiplier $L\approx10710$ and minimum $v=1/40$. For table tolerance .01, downward rounding at 26 bits is sufficient since $2^{-26}<\min(1/200000,1/(6200L))$. This improves on the previous 32-bit certificate, with no assertion of a least precision. The check uses all sixteen recorded bins, including the lowest marginal, at nine combinations of gain and lock, and each pilot deletion. All 432 exact inversions return the original readings.

**Clipping location matters.** Clipping the common gain first leaves the result intact if its effective value stays in range. Clipping $A$ alone at $3v/4$ after actuation can defeat recovery even at perfect measurement precision. With $C$ lost, $(g,\rho)=(4/5,1/4)$ and $(9/10,2/9)$ both give $(3v/4,v/5)$. For the full data-channel obstruction perturb $g$ by an arbitrarily small amount in this clipped interior leaving $g\rho$ fixed. Compensate that bin's $M$ by $-T\Delta g/(g\rho)$, using invertibility on the sixteen-dimensional zero-margin chart near an interior table. All other bins can stay fixed. The same data and pilots now admit distinct tables. This returns the common-gain assumption to [the changing band](campaign62_renewal_band.md).

## The first retained pass among 27 groups

Use the [two conjunction rules](campaign61_renewal_references.md#grouped-flags-and-the-price-of-an-unnamed-test). For occupancy $q\downarrow0$ the exposed pass probabilities are $p=q^{1/27}$ under A and $p_L=q^{1/52},p_H=q^{1/2}$ under B, with one fixed unknown heavy group. Put $b=(26p_L+p_H)/27$. Use fresh probes, one group per trial, with a preselected schedule which may be privately randomized. The receiver can use the schedule, but an erased answer has no name or timestamp. Give it only the resulting sequence. Price the deterministic trial cap needed to distinguish the rules with each error at most $1/10$, allowing a randomized terminal decision. Stop when a pass is returned. The following constants are sharp as leading terms even against one deliberately hidden pass.

| Allowed deletions | Limiting minimum trials times $b$ |
|---|---:|
|0|$\log9$|
|1|$\lambda=3.75679968\ldots$ where $(1+\lambda)e^{-\lambda}=1/9$|

For attainment draw each group independently uniformly. Under A the probability of any pass within $n\asymp1/b$ dates tends to zero. Report B on a returned pass, otherwise with probability just below $1/10$. Under B the all-miss probability after adversarial deletion is bounded by the probability of at most one pass. Its Poisson limit is the displayed function. Take the cap constant slightly larger than the threshold to absorb both margins.

For the converse condition on the whole proposed schedule. The adversary always deletes one pass if possible, otherwise one miss. An all-zero A transcript of the resulting length has probability $1-o(1)$, uniformly. The receiver's probability of reporting B on this transcript, averaged over schedules and private decisions, must be at most $1/10+o(1)$. For a fixed schedule average the B risk uniformly over heavy positions. The mean pass counts $x_j$ corresponding to these positions average to $nb$. Each all-miss probability after this erasure is
\[
                      F(x_j)+o(1),\qquad F(x)=(1+x)e^{-x},
\]
uniformly when $nb$ stays bounded, by multiplying the zero-hit probabilities and adding the one-hit term. At $\lambda$ the tangent to $F$ is a **global** lower bound on $x\ge0$. This follows from convexity for $x\ge1$, concavity below one and the tangent value $(1+\lambda+\lambda^2)e^{-\lambda}<1$ at zero. Thus when $nb$ is below $\lambda$ by any fixed amount the mean is strictly above $1/9$, independently of the schedule. Multiplying by the probability of returning A on its all-zero branch and averaging contradicts the B error bound. The clean proof uses the convex function $e^{-x}$.

This is a fixed-schedule and first-retained-pass comparison. It allows optional early termination, since a decoder seeing all replies can simulate that stop. It does not grant the location of a deliberately erased trial. Finite tests guard against taking the limit prematurely. For $q=t^{1404}$, $t=15/16,11/12$, the deterministic first-pass rule with uniform fresh groups and a deterministic A verdict on all misses requires caps at most two and nine respectively to keep false positives below .10. Even at the **next** caps the B miss probabilities under deletion exceed .92 and .76. No such deterministic threshold works there, despite the finite [multi-count tests](campaign61_renewal_references.md) on the clean menu.

## Timing as a second phase observation

[Physical readings and fixed deadlines](campaign61_renewal_marks.md) · [Clashes and assignment](sixtytwo/renewal_marks.py) · [All amplitudes and actual messages](../artifacts/campaign62/renewal_marks.json)

Retain the four 202-crossing knots at 13 and the eight links at 17, both traversal directions and every hidden origin. At 13 identify the knot using physical columns 4 and 5, with unscaled pairs $(3,10),(5,1),(11,9),(8,8)$ in the original order. At 17 locate the unique zero offset on input one from the repeated physical list $0,5,5,7,11$ on the 32 histories. On either plate add one pilot with known nonzero amplitude $a$ and common nonzero gain $g$. Erase at most one observation and scramble the remaining values anonymously.

The **first live response** is the named pilot $ag$ before damage. The sender can issue one reliable symbol then or wait until after damage. If it waits it can use only the surviving named pilot value or its absence. It cannot remember the gain after a loss. The receiver can see which deadline the sender used. Price the least common alphabet size $w$ **per deadline** for these fixed physical purchases. This gives up to $2w$ different timed symbols. In particular $w=1$ spends the timing bit alone. A sign-blind sender must behave identically at $g$ and $-g$, including the choice of deadline.

| Prime | Amplitude | Early only | Late only | Live choice | Live and sign-blind |
|---:|---:|---:|---:|---:|---:|
|13|1|3|4|2|2|
|13|2|6|2|2|2|
|13|5|4|3|2|3|
|13|12|6|4|3|4|
|17|2|6|5|3|Impossible|
|17|3, 14|2|3|1|1|
|17|5|6|3|3|3|
|17|7|8|7|4|4|

The adaptive alphabet strictly improves on **both** fixed dates at 10 of 12 amplitudes at 13 and 14 of 16 at 17. On these fixed physical lists the best price is two at 13 and one at 17. At 17 the sign-blind sender fails at every width exactly for amplitudes 2, 8 and 11. The reversal at 5 on the two plates also persists under the same loss model.

### A directed test on the gain ratios

List each surviving bag after exactly one deletion with its required answer and pilot status. A collision of two full bags would survive deleting a matched physical value on both sides, since the two pilot positions exclude at most two of at least three matches. Both pilot-absent bags already distinguish the answers across all gains. At 13 this follows from the four distinct ratio classes up to inversion. At 17 it is the clean comparison of the earlier five physical inputs.

For clashes with different required answers normalize the first gain to 1. Let $R$ be the ratios of the second gain to the first when both pilots survive, and $M$ the directed ratios from a survivor to an absence. Assign each gain one colour $c(g)$ below $2w$. Values below $w$ are early. Others are the delayed symbol on survival. By permuting late symbols take the unique delayed absence symbol to be $w$. The exact constraints are
\[
 c(g)\ne c(gr)\quad(r\in R),\qquad
 c(g)\ne\min(w,c(gm))\quad(m\in M).
\]
Indeed the delayed absence has no memory, while an early symbol is already sent even when the pilot is lost. Every conflict on the list occurs simultaneously at all common rescalings. The converse follows by assigning to each bag and timed symbol its unique possible answer. The receipt uses Boolean variables for one colour per gain and the displayed pair exclusions. For the blind comparison identify the two gain variables. Permuting interchangeable colours in first-use order independently at each date leaves every feasibility answer unchanged. Search widths upwards. Each adaptive witness is then replayed on the physical bags with all gains, both with and without damage.

Three deductions explain the exact changes.

* At width one the condition is precisely bipartiteness for the undirected gain graph generated by $R\cup M$. A multiplicative cycle group allows this exactly when the orders of the generators all have the same **positive** two-adic valuation, for a nonempty list. Indeed on the subgroup generated by the list, parity of the walk length is then the exponent parity, whereas differing valuations put an even exponent or an odd cycle in the list. At 17 amplitudes 3 and 14 work this way. Send immediately on squares and defer on nonsquares. The test is sign-blind here. Conversely no amplitude on the 13 plate passes this order test.
* A sign-blind sender cannot resolve $-1\in R$ at any cost. Otherwise with these lists one may always defer and distinguish every unordered sign pair plus absence. If $-1\in M$ any early sign-blind choice would clash with itself, forcing all gains to wait. Thus the loss of one orientation explains the entire jump at 13, amplitude 5.
* At 17 amplitude 5, $R=\{3,6\}$ and $M=\{4,6,11,16\}$. In exponents to base 3 these are $\{\pm1\}$ and $\{-4,-1,7,8\}$ modulo 16. Suppose two symbols per date suffice. Each early class has at most three gains by the [fixed early packing](campaign61_renewal_marks.md#where-to-put-the-extra-bit). So at least ten must wait and two adjacent exponents $k,k+1$ wait. A live $k+1$ clashes with an absent $k$, forcing $k+1$ to use the other late symbol. A live $k$ therefore uses the absence symbol. All its mixed neighbours must issue early. But the three exponents $k-1,k+7,k+8$ form a triangle of early conflicts. Thus the third symbol is still necessary even with the deadline choice.

This last obstruction can be read in reverse in the [proof-input comparison](campaign62_renewal_clients.md). There the surviving triangle forces four purchases because its weighted demand exceeds three binary cuts. Here the triangle only becomes compulsory **after** a decision about when silence must mean absence. Keeping the two orientations of a mixed loss separate is what lets the pricing argument find it.
