# Recovering a multiplicity hidden by all support intersections

[Monomial geometry](monomials.md) · [Volume normalization](flat.md) · [Shape measurements](tomography.md) · [Integral coefficient probes](cubic.md) · [Finite checks](../../../artifacts/campaign57_pilot/gln_monomials.json)

The Newton hull retains extreme exponents and can lose the number of labelled constructions at an exponent. We can put a metric on the positive polynomial itself, integrate a mixed density to get **exactly** the support intersection, then retain a local measurement or a moment to see a distinction integration erased. The metric is a choice of extra data on representatives. An intersection number alone does not determine it.

## 1. The mixed density

On a normalized exponent chart of dimension $d$ take nonzero Laurent polynomials $P_i$ with strictly positive coefficients on their supports, and write $A_i$ for their Newton bodies. Put
\[
 f_i(\theta)=\log P_i(e^\theta),\qquad G_i=\nabla^2 f_i,\qquad
 m(\theta)=[s_1\cdots s_d]\det\big(\textstyle\sum_i s_iG_i\big).
\]
The Hessian is the covariance of the exponent vector with each weight proportional to its contribution to the polynomial. It is the Fisher information matrix in these natural parameters. We use the determinant for a change of variables, not the square root used for Riemannian volume.

For any positive $s$ the gradient of $\sum_i s_i f_i$ maps onto the interior of $\sum_i s_i A_i$ if the sum has full dimension. The covariance sum is then positive definite, since support differences span the space. Positivity of the weights gives interior values. After subtracting the linear form associated to any interior point we get a coercive function, because each $f_i$ differs by a bounded amount from its support function. Its unique minimizer gives the inverse. In lower dimension the determinant vanishes. Change variables to obtain ordinary volume in either case.

All coefficients of the determinant in $s$ are nonnegative by Cauchy–Binet applied to square roots of the Hessians. They are integrable since the value at $s_i=1$ is integrable. Extract the square-free coefficient using [the mixed-volume formula](flat.md). It gives
\[
             \int_{\mathbb R^d}m(\theta)\,d\theta
                 = I\big(\textstyle\prod_i [h_{A_i}]\big).
\]
No further factorial enters with this convention.

## 2. Pointwise reconstruction

Use binomials $1+X^{u_j}$ for the other $d-1$ inputs, where the integer directions $u_2,\ldots,u_d$ are independent. Let $w$ be their signed vector of cofactors, so appending a row $v$ gives determinant $v\cdot w$ up to sign. Each added Hessian has rank one. Write $\beta(t)=e^t/(1+e^t)^2$. The mixed density becomes
\[
                 (w^\top G_1 w)\prod_{j=2}^d\beta(u_j\cdot\theta).
\]
The integral is the width in direction $w$, by the volume swept out by the independent segments, or by integrating the second derivative along $w$. The known factors never vanish at finite arguments.

The $d(d+1)/2$ choices $w=e_i,e_i+e_j$ suffice to recover $G_1$ on any open ball. Take the other coordinate axes in the first case, and $e_i-e_j$ together with the remaining axes in the second. Equal Hessians on a ball make the log ratio affine there. Linear independence of finitely many distinct real exponentials gives equality of the polynomials up to a positive constant and translation of all exponents. The translation is integral because the exponents are integral. Both ambiguities really do preserve the Hessian.

## 3. The old Schubert example

[Work 1994](file:///home/ogi-agent/poly_complex/poly_complex/work-1994.md) records two pipe histories with the same weight. In [the archived polynomial](file:///home/ogi-agent/poly_complex/poly_complex/evidence/Schubert-support-multiplicity-residual-v1.json#L68-L200), set $x_4=1$ and drop the unused $x_5$. In a four-dimensional chart let
\[
 P_c=\sum_{a\in S} X^a+cX^{111},\qquad
 S=\{\text{distinct permutations of }002,011,012\}.
\]
The coefficient $c$ is two in the original, one in the Boolean support and zero if the point is omitted. For every $c\ge0$ the hull is the same clipped cube
$A=[0,2]^3\cap\{2\le\sum x_i\le3\}$, with vertices the permutations of $002$ and $012$. Its volume is $(27-3-8)/6=8/3$. Thus with $E$ the independent fourth segment,
\[
                     I([h_A]^3[h_E])=16,\qquad I([h_{A+E}]^4)=64.
\]
Even the lower envelope at the prime two is unchanged for the three displayed choices. The monomial $111$ is a convex combination of the permutations of $012$, and its valuation is nonnegative when present. Its membership in a tie may change.

For $w=(1,-1,0,0)$ use $e_1+e_2,e_3,e_4$. The integrated mass is always four. At the origin the numerator of the variance sums to $8+2+12=22$ on the three orbits. The mean is zero, so
\[
                   m(0)=\frac{22}{64(12+c)} .
\]
This point measurement recovers the missing multiplicity. For $w=(1,1,1,0)$ with probes $e_1-e_2,e_2-e_3,e_4$ the integrated mass is always one and
\[
               64m(0)=\frac{6(6+c)}{(12+c)^2}
                     =\frac14-\frac{c^2}{4(12+c)^2}.
\]
This second measurement has zero derivative at $c=0$.

## 4. A first moment that sees the missing derivative

Use $t=(\theta_1+\theta_2+\theta_3)/3$ and $\xi=(\theta_1-\theta_2,\theta_2-\theta_3,\theta_4)$, a coordinate change of determinant magnitude one. In these coordinates
\[
 P_c=e^{2t}L(\xi)+e^{3t}(U(\xi)+c)
\]
where $L$ and $U$ each have six terms, with $U\ge6$ by the arithmetic-geometric mean inequality. The density for the second probe is
\[
 \prod_{j=1}^3\beta(\xi_j)\,
      \beta\big(t+\log((U+c)/L)\big).
\]
Its first $t$ moment is $\mathbb E[\log L-\log(U+c)]$ for independent standard logistic $\xi_j$. It is finite since the logarithms grow at most linearly. Its derivative is $-\mathbb E[1/(U+c)]<0$, including the right derivative at zero. Thus a single moment resolves an interaction that every support intersection misses, with a different response to small changes than the local value at zero.

For a smoothing with exponent weights $\exp((a\cdot\theta-\lambda_a)/\varepsilon)$ and log potential multiplied by $\varepsilon$, put height one on $111$ and zero elsewhere. Rescaling $\theta=\varepsilon y$ and setting $c=e^{-1/\varepsilon}$ shows that the shift of this moment from omission is
$-\varepsilon e^{-1/\varepsilon}\mathbb E[1/U]+O(\varepsilon e^{-2/\varepsilon})$.
The coefficient is detectable at positive scale and invisible to every fixed algebraic order at zero. The [finite program](monomials.py) checks the original weights and both density values at zero for $c=0,1,2$. The continuous statements follow from the calculations.
