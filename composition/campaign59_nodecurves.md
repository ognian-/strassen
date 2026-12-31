# Rational sextics that spend their entire disagreement on the nodes

[Interactive experiment](context/driver/nodes.html) · [Forecast](fiftynine/nodecurves.md) · [Quadratic starting example and proof of the masking law](campaign59_maskednodes.md) · [Sharp one-bit threshold](campaign59_local.md#a-different-single-bit-recovers-the-optimal-seven-eighths-threshold) · [Point counts](fiftynine/nodecurves.py) · [Numerical record](../artifacts/campaign59/nodecurves.json) · [Checks](../test_composition59_nodecurves.py)

## Two equations

For each of the two pairs $(a,b)=(45,29)$ and $(251,177)$ take the smooth projective curve with equation
\[
  Y^2=(X^2-2)\bigl(aX^4+8bX^3+12aX^2+16bX+4a\bigr).
\]
These genus-two curves over $\mathbb Q$ have **the same smooth Kummer counts over every extension** at every prime away from 2 and 7. Yet the number $f$ of rational two-torsion points of their Jacobians, equivalently rational nodes before resolution, distinguishes them at precisely
\[
                  p\equiv3\pmod8,\qquad
                  7\text{ a square modulo }p
\]
on the base residue field. The readings of $f$ there are 4 and 8 in some order. They disagree on odd powers and agree on even powers. The second Frobenius coefficients differ by $4p$ in absolute value at each of these primes. Thus the Jacobians are not isogenous over $\mathbb Q$ after any quadratic twist. The density $1/8$ realizes the [sharp threshold and both loss laws](campaign59_maskednodes.md#what-is-the-price-of-an-erased-reading) **already over the rationals**.

For instance write $B_p$ for the second coefficient. The variable part of the smooth count is $B_p+pf$. At 19 it is $42+19\cdot4=-34+19\cdot8=118$. The cover of the six branch points has cycles $(2,2,2)$ on the left and $(1,1,1,1,2)$ on the right. At 11 the two values of $B_p$ are both 8 and both node counts are 2.

## The family and its proof

Choose any odd $n\ge3$. Put $l=\sqrt2$, $A=n+l$, $B=n-l$, $P=AB=n^2-2$ and $w=1+l$. The coefficients for $t=0,1$ are
\[
                  a_t+b_t l=A^3w^{2t}.
\]
Thus $a_t^2-2b_t^2=P^3$. The displayed examples use $n=3$. The general test replaces 7 by $P$ and excludes primes dividing $2P$. The number $P$ is positive, odd and strictly between $(n-1)^2$ and $n^2$. The three square classes $-1,2,P$ are independent. In particular every triple of their signs occurs with density $1/8$.

### Branch coordinates

Set $C_t=-(A/B)^3 w^{4t}$. The quartic factor above divided by $a_t$ equals
\[
           \frac{ C_t(X+l)^4-(X-l)^4 }{C_t-1}.
\]
This follows from $C_t=-(a_t+b_t l)/(a_t-b_t l)$. Clearing the leading coefficient of the forecast by multiplying the equation by $a_t$ changes at most a quadratic twist, which preserves the exterior comparison and every node. In particular the integral equations also work when the reduction of that coefficient vanishes. Over the splitting field the quartic is the sum of $(X+l)^4$ and $(X-l)^4$ weighted by $(a_t\pm b_t l)/2$. The weights are units away from $2P$. These two linear forms are independent there. The four zeros are distinct and avoid the two additional branch points. This proves good reduction in the stated range, allowing a branch point at infinity.

Let $u^8=AB^3$, $\zeta=(1+i)/l$, $v_t=1+(-1)^t i$ and
\[
         b'_t=\frac{v_t A w^t}{il\, u^2},
     \qquad x=b'_t\frac{X+l}{X-l}.
\]
Since $(b'_t)^4=C_t$, this maps the six branch points to $0,\infty,\pm1,\pm i$ of the Bolza curve $y^2=x^5-x$. A lift uses $y=\sqrt{b'_t(C_t-1)/a_t}\,Y/(X-l)^3$. There are two lifts. All comparisons below are unchanged by this choice.

For an absolute Galois element $\sigma$, let $c,e$ record sign changes of $i,l$. The sign on $il$ is $d=c+e\bmod2$. Write
\[
                 \sigma u=\zeta^{j3^e}u^{3^e}/B^e.
\]
There is such a $j$ modulo eight because the eighth powers agree. Its parity records the sign change of $u^4/B=\pm\sqrt P$. Describing each element this way needs no independence of the full radical coordinates.

Transport the action to the six Bolza vertices. If $e=0$ it sends $x$ to $(b'_t/\sigma b'_t)\sigma x$. If $e=1$ the multiplier is $b'_t\sigma b'_t$ on $1/\sigma x$. Use $M:x\mapsto ix$ and $H:x\mapsto-1/x$ on branches. After removing central inversion raised to $c$, the two rotations are as follows.

| $c$ | $e$ | $t=0$ | $t=1$ |
|---:|---:|---|---|
| 0 | 0 | $M^j$ | $M^j$ |
| 0 | 1 | $M^{j+3}H$ | $M^{j+3}H$ |
| 1 | 0 | $M^{j-1}H$ | $M^{j+1}H$ |
| 1 | 1 | $M^j$ | $M^{j+2}$ |

For a direct sign check, with $a=1+2t$ the two multipliers for $e=0,1$ are respectively $(-1)^d i^{j+ac}$ and $(-1)^d i^{j-ac}(-i)$. In the second one use $w\bar w=-1$ together with $v_t^2=2(-1)^t i$. The raw action of $\sigma$ on the six vertices is inversion times $H$ if $c=1$ and the identity otherwise.

### What changes when the field action exchanges the two representations?

The first two rows agree. The third pair is conjugate by $M$. In the last row with $j$ odd the two rotations are conjugate by $H$. This is enough even when the field action exchanges the two simple summands in degree one. Indeed let $g_t=\phi_t\sigma(\phi_t)^{-1}$ for the two chosen isomorphisms to the Bolza curve. If an octahedral rotation conjugates the **combined** branch actions, take a lift $N$. Then
\[
                N g_0\,\sigma(N^{-1})\,g_1^{-1}
                  \in\{1,z\}
\]
where $z$ is the hyperelliptic involution. This follows by reducing to the action on the six vertices. The transported operators are therefore conjugate up to an overall sign, which disappears on the exterior square. Omitting $\sigma$ from this formula would leave a gap in the third row.

In the last row with $j$ even, $\sigma$ fixes $il=\sqrt{-2}$. The [two-summand calculation](campaign59_maskednodes.md#why-every-smooth-extension-count-agrees) applies. The two rotations are the identity and the coordinate half-turn about the vertical axis. They give rotation trace and node count $(3,4)$ and $(-1,8)$, with the two determinant terms unchanged. Thus their difference in $B_p$ cancels the node correction exactly. The same proof applies to every power. The exceptional row with even $j$ has signs $(-,-,+)$ on $-1,2,P$. Only odd powers keep those signs. This proves all assertions about the counts and the isogeny obstruction.

## A shared observation calendar and the union of requests

Suppose a scheduler must announce **one set of places** at which the node bit is measured, before being told which pair will be studied. The requirement is to obtain a genuine bit reading at every place that distinguishes the selected pair. Charge the fraction of places scheduled. This prices the right to make a measurement, independently of how the arithmetic signs are computed. If the task is simply to predict the set from the equations, the sign test already supplies it.

Take $r$ values with independent classes $P_i$ modulo squares and independent of $-1,2$. There are arbitrarily many. Having picked several, take the next odd $n$ divisible by their product. The new $n^2-2$ is relatively prime to each earlier one and is not a square. Thus the respective sign variables are independent on the Chebotarev population. All pairs require $p\equiv3\bmod8$. Within that one quarter of places, pair $i$ needs the bit exactly when sign $i$ is positive. Consequently the minimum scheduled density is
\[
                            \frac14(1-2^{-r}).
\]
The lower bound follows because each individual request must be included. Taking their union attains it. At one pair it is $1/8$, at the two checked pairs $3/16$, and for a calendar serving every odd $n$ it is **$1/4$**. For the last lower bound first take arbitrary finite families. This avoids inferring the density of an infinite union from finite additivity.

There is a sharp change when the last signs are billed separately. Give the scheduler the common residue class and $k$ fixed binary linear measurements of the remaining $r$ signs, using one for a negative sign. Require its decision to be a function of these measurements. Any rank below $r$ forces payment for the entire quarter. Indeed the only cell that can be skipped inside the quarter is the all-ones vector. Its fibre under the linear measurements contains another vector, which always requires payment. Full rank recovers the union price. One unrestricted Boolean question asking whether all signs are negative also recovers it. A sequential scheduler can instead stop at the first positive sign, spending $2(1-2^{-r})$ single-sign probes on average conditional on entering the quarter. This is optimal for individual sign tests since each negative answer leaves all remaining signs independent.

Here the [inclusion and exclusion question](campaign59_retirement.md#4-a-price-of-waiting-that-survives-the-whole-game) comes back to actual arithmetic. An exterior discrepancy can be exactly cancelled by a geometric correction at every extension. The union of the occasions to look inside that cancellation has an exact price. Changing the permissible questions from parities to one conjunction changes the cost of realizing the price.

## Computational controls

The [point counter](fiftynine/nodecurves.py) evaluates both integral models, including infinity, over the prime field and its quadratic extension. It reconstructs the higher coefficients by Newton identities and independently gets the branch cycles from the degrees of polynomial gcds with $X^{p^j}-X$. The smooth correction is $p^k f_k$ in extension degree $k$. We check both signs of that correction at every exceptional reading. For 3 and 5 a separate routine handles degree drop, including a zero leading term of the formal derivative in characteristic three. An initial direct use of the earlier large-prime routine failed on this input. The [checks](../test_composition59_nodecurves.py) compare both routines in their common range and enumerate all fixed linear menus through four signs.

For $n=3,5$ we tested all 29 allowed odd primes through 127 for each pair and twelve powers per prime, 696 comparisons. No smooth reading differs. The first pair separates on the nodes at $3,19,59,83$. The second separates at $11,19,43,67,83,107$. The intersection is $\{19,83\}$. In the [interactive example](context/driver/nodes.html) also try 163, an additional prime that meets the shared residue condition but needs neither purchase. These finite observations test the prediction without estimating the densities.
