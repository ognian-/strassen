# When an angle survives every Pascal height

[Forecasts](sixtyone/diagonal.md) · [LIX](lix_pilot/tetrahedral.md) · [The 39,175 representatives](lxi_pilot/diagonal.py) · [Checks](sixtyone/diagonal.py) · [Certificates](../artifacts/campaign61/diagonal.json) · [Tests](../test_composition61_diagonal.py) · [π estimates](campaign61_diagonal_pi.md) · [Unit planes](campaign61_planes.md)

**On the supplied Gaussian angular family a single real reading distinguishes all folded directions at every positive integer height and every positive integer dimension.** The same map can fold an entire arc of the continuous circle. In dimension three this happens at exactly the even heights through 36. At 38 and afterwards the real part increases strictly with the cosine. No arithmetical restriction is then needed.

The proposition concerns exact readings with dimension and height public. It does not give a new uniform separation margin. In particular 33 bits at height one, 38 at height two and 33 at height three were for the reported one-visit census only.

## Which axes are we moving?

Integrate a Pascal site at height $h$ with the [beta normalization](lix_pilot/tetrahedral.md#1-which-pascal-observation-is-actually-being-made). For real $d>0$ put
\[
 b_d(h)=B(h+1,d),\qquad F_{d,H}(z)=\sum_{h=0}^H b_d(h) z^h.
\]
Only at $d=3$ is this exactly the old Euclidean tetrahedral mass. Write $c=\cos\theta$ and
\[
 P_{d,H}(c)=\Re F_{d,H}(e^{i\theta})=\sum_{h=0}^H b_d(h)T_h(c),\qquad
 I_{d,H}(c)=\sum_{h=1}^H b_d(h)U_{h-1}(c).
\]
Here $T_h$ is the cosine polynomial and $U_{h-1}(\cos\theta)=\sin(h\theta)/\sin\theta$. The imaginary coordinate is $\sin\theta\,I_{d,H}(c)$. Use $H\ge1$ throughout. A single real reading never distinguishes opposite signs of the same angle.

For the Gaussian experiment take the supplied split primes $p=u^2+v^2$, $u>v>0$, and $T_p=(u+iv)^8/p^4$. On the first visit $c=\Re T_p$ is a rational with denominator exactly $p^4$. On visit $j\ge1$ the denominator is $p^{4j}$. Indeed reduction modulo the Gaussian prime $u+iv$ kills its own positive powers and leaves the conjugate a unit. Thus the rational numerator of the real part, half the sum of the two powers, is prime to $p$. This distinguishes the labelled positive visits before applying the receiver. Conjugation of the Gaussian input remains an independent orientation choice.

## The continuous threshold

| Dimension | All the heights at which the real reading is noninjective |
|---:|---|
| 3 | $2,4,\ldots,36$ |
| 4 | $2,4,6$ |
| 5 | $2$ |
| 6 or higher | None |

For **all** heights simultaneously, the exact threshold for strict increase in $c$ is $d\ge6$. For a correct sign in the imaginary channel on the open semicircles the threshold is $d\ge2$. Both statements hold for real dimensions. Indeed at height two, the real derivative at $-1$ is $b_d(1)(1-8/(d+2))$, and the imaginary quotient there is $b_d(1)(1-4/(d+2))$. At $+1$ both are positive. Negative values force a failure already on the interior.

Here is a common proof of sufficiency. Use weights $a_h=h b_d(h)$ for the derivative or $a_h=b_d(h)$ for the imaginary quotient. Test $d=3,4,5,6$ for the derivative and $d=2$ for the quotient. Write $D_k=\sum_{h=1}^k U_{h-1}$, $A_k=\sum_{j=1}^kD_j$. For $H\ge2$ summing differences gives
\[
 \sum_{h=1}^{H}a_h U_{h-1}
 =\sum_{k=1}^{H-2}(a_k-2a_{k+1}+a_{k+2})A_k
 +(a_{H-1}-a_H)A_{H-1}+a_H D_H.
\]
The sequences decrease and are convex. For $h b_d(h)$ the second difference is
$B(h+1,d+1)((d-1)h-2)/(h+d+2)$, obtained by integration by parts. The second difference for $b_d(h)$ is $b_{d+2}(h)$.

For $c<1$ we have
\[
 2(1-c)D_H=1+U_{H-1}-U_H,\qquad
 2(1-c)A_k=k+1-U_k.
\]
The second expression is nonnegative. At $c\le0$, $|U_k+U_{k+1}|\le1/\sin(\theta/2)\le2$. Pair indices $k,k+1$ for even $k$ from 2 through 56. Thus after multiplying by $2(1-c)$ we get at least
\[
 \sum_{k=2,4,\ldots,56}(2k+1)\min(\Delta^2 a_k,\Delta^2 a_{k+1})-2H a_H .
\]
This is positive for $H\ge60$. The [exact comparisons](../artifacts/campaign61/diagonal.json) use $H=60$ and $H a_H$ is decreasing thereafter by the consecutive ratio. For $0\le c<1$, $D_H\ge-1/(4\cos(\theta/2)(1+\cos(\theta/2)))\ge-1/4$. Already $A_2=2+2c$ gives $2\Delta^2a_2>a_{60}/4$. At $c=1$ all terms are positive.

For $H<60$ the negative endpoints in the table are checked as fractions. For the other cases set $c=2t-1$. The archive gives dyadic subintervals on which the Bernstein coefficients of the polynomial are nonnegative and at least one is positive. Positivity on the interior and a direct check at shared endpoints suffice. For the derivative isolated zeros do not prevent strict increase. The [test](../test_composition61_diagonal.py) checks the intervals by a separate change of variable.

**Moving continuously in dimension.** For $d'>d$ the ratio $b_{d'}(h)/b_d(h)$ equals $d/d'$ times the $h$th moment of a beta variable of parameters $d+1,d'-d$. Changing dimension therefore averages radial Poisson extensions and pays a positive scalar. The Poisson kernel at $0<r<1$ is even and strictly decreasing with circular distance. Its convolution with an even decreasing function of $|\theta|$ preserves this ordering. Split that function into a constant plus positive layers of centred arcs. The derivative of the convolution for an arc of half-width $a$ is proportional to the kernel at $\theta+a$ minus that at $\theta-a$, negative on $(0,\pi)$ if $0<a<\pi$. For an odd function positive on the upper semicircle, pair the inputs at $\phi,-\phi$. The kernel at $\theta-\phi$ exceeds that at $\theta+\phi$ there. This proves both threshold statements after averaging. The argument also permits stopping at **any** of the finite heights. It does not require the terminal series to converge on the whole boundary.

## Why a folded observation can still separate every Gaussian direction

Take rationals $c,c'$ with odd denominators and $c,c'\equiv1\bmod128$. For $d=1,2,3$ and every $H\ge1$ there is the sharper identity
\[
 v_2(P_{d,H}(c)-P_{d,H}(c'))=v_2(c-c')+v_2(P'_{d,H}(1)).
\]
It also holds for dimensions four and five at the heights that fold. The high congruence is supplied by the geometry. Indeed
$1-\Re T_p=2(4uv(u^2-v^2)/p^2)^2$ is a multiple of 128 since one of $u,v$ is even. Each positive visit stays in this class since $T_j$ has integral coefficients and $T_j(1)=1$.

Here are the details for $d=3$. Put $n=H+3$ and $k=\lfloor\log_2 n\rfloor$. Every coefficient of $2^kP_{3,H}$ is integral at two. Among three consecutive denominators at most one has valuation greater than one, and the factor two in the numerator pays for a second even entry. We claim the derivative at one of the scaled polynomial has valuation
\[
 \lambda(n)=
 \begin{cases}
 4,5 & n=12,13 \text{ respectively},\\
 0 & n=2^k,2^k+1,\\
 2 & k\ge4,\ n=3\cdot2^{k-1},3\cdot2^{k-1}+1,\\
 1 & \text{otherwise}.
 \end{cases}
\]
To see this use $T'_h(1)=h^2$. Partial fractions, with $\mathcal H_j$ the harmonic number, give
\[
 P'_{3,H}(1)=2\mathcal H_{n-2}+1/(n-1)+9/n-11/2 .
\]
The claimed valuations for $n=4,\ldots,15$ by substitution are $0,0,1,1,0,0,1,1,4,5,1,1$. For $k\ge4$ one of the last two denominators at $2^k$ dominates when present. Otherwise the unique highest binary denominator of the harmonic sum is $2^k$. Its contribution dominates unless $n$ or $n-1$ is $3\cdot 2^{k-1}$. In those two cases multiply by $2^{k-1}$. Modulo four the harmonic part contributes $1+2$ and the exceptional fraction contributes $3$. The scaled sum has valuation one. This proves the claim. In particular the two extra small cancellations are genuine.

Now the difference quotient of $2^kP$ at $c,c'$ equals its derivative at one modulo 128, by polynomial expansion. Since $\lambda\le5$, taking valuations proves the identity. No rounding argument is used.

For $d=1$ use $n=H+1$ and the same $k$. The derivative is an integer plus $\mathcal H_n$, of valuation $-k$. For $d=2$ take $n=H+2$. The derivative is $n+3-3\mathcal H_{n-1}-4/n$. Its valuation is $-k$ except at a power of two, where it is $1-k$. The scaled coefficients are integral in each case. At $d=4$ and $H=2,4,6$ the scaled derivative valuations are $0,3,0$ when scaling by the maximum power of two in any positive-height denominator. At $d=5,H=2$ the valuation is zero in that convention. The height-zero constant cancels. All remaining positive integer dimensions and heights are covered by the continuous comparison.

**Return tests.** At height two on the full circle the tetrahedral ambiguity is $c+c'=-5/4$. For example $-1$ and $-1/4$ tie. They are separated by height one. For the entire Gaussian family there is no need to change height or buy a second real measurement to remove such a tie. To recover orientation a further sign still matters. For $d\ge2$ that sign can always be taken from the imaginary coordinate at the same height. On an arbitrary population without an angle promise the pair of heights one and two includes a strictly increasing measurement. If the instrument can start at height one this also resolves the folded angle directly. None of these exact inverse statements prices the cost of obtaining a real value.

The role of the arithmetic context can now be isolated. The congruence argument works on a whole rational arc in the topology at two. It uses no primality criterion. The denominator of a **supplied** split direction explains why different positive visits give different folded inputs. Measuring an unmarked unit orbit, changing the coefficients of the angular mixture or summing over first-return displacements is a change of receiver. The separation result cannot be applied after these operations without testing them.
