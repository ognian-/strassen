# Matching a wheel inequality with finite radii

Use the [LIV six labelled conductances](campaign54_metric.md#the-separating-measurement) on the central ray $T=T(.51)$, unit hub, arbitrary order and no angle-sum constraint. Limit **every** rim radius to $R\ge2^{24}-1$. The maximum $\lambda$ with $\lambda T$ in the convex hull of these wheels is attained. Its representation by distinct conductance vectors is unique, with exactly five positive masses, and four of its wheels use the full allowance.

| Cap $R$ | Maximum scale | Support value for this cap |
|---:|---:|---:|
| 16,777,215 | .898508742692461 | 2.076022605446362 |
| 33,554,431 | .898508745917701 | 2.076022664621937 |
| Infinite, closed hull | .898508749142938 | 2.076022723797557 |

At infinite cap the original sharp support remains unattainable by any probability mixture of finite wheels. The loss of the best finite construction is
\[
 \lambda(\infty)-\lambda(R)
 =\frac{\kappa}{1+R}+O((1+R)^{-2}),\qquad \kappa\simeq .10822093042037.
\]
The product of the loss by $1+R$ stays in $[.108203807,.108238039]$ over the whole stated interval.

## Construction and proof

Let $\tau=R/(1+R)$, and use $u=r/(1+r)$ on each rim. The order and coordinates of A remain low, high, low, high with $(a,b,a,b)$. Change B to low, low, high, high with $(\tau,c,d,e)$. For moments $M=(C,H,L)$ given by cross sum and the high and low internal entries, put $F=C+jH+kL$. Solve
\[
 \nabla_{a,b} F(A)=0,\quad \nabla_{c,d,e}F(B)=0,\quad
 F(A)=F(B)=h,\qquad M(T)=\rho M(A)+\sigma M(B).
\]
Use the [rational contraction test](fiftyfive/_proofbox.py) in a common radius $2\cdot10^{-6}$ around the LIV center in all nine variables. The largest certified row bound is below .857 uniformly over the closed interval for $\tau$. The [calculation](fiftyfive/radiuscap.py) repeats the global support proof with the changed domain. Each strict increasing direction used to discard a box now requires that its upper coordinate endpoint lie **below the smallest cap**. Every earlier exclusion survives, with 136,882 and 313,383 leaves. The same positive Hessian pivots for $-F$ hold in the retained boxes, restricting to the three free coordinates for B. Strict increase above .65 in the other coordinate there forces that coordinate to the current cap. Symmetry gives stationarity on all four A coordinates. Thus the only support maxima are the indicated shapes up to allowed assignments and reflection.

By linearity $\lambda=1/(\rho+\sigma)$ is an upper bound. Its attainment requires matching the labelled cross entries. The old two independent $2\times2$ systems cease to apply because the capped low terminal also conducts. Use the four columns $B_{ij}$ assigning B in order $(i,2-i,j,4-j)$ for $i=0,2$ and $j=1,3$. Solve
\[
 \sum_{ij}\beta_{ij}(B_{ij})_{\rm cross}=(T-\rho A)_{\rm cross}.
\]
Interval Gaussian elimination certifies invertibility and positivity. Summing gives $\sum\beta_{ij}=\sigma$ by the C equation, since $C(B)>0$. The H and L equations now give all remaining entries. The masses are $\lambda(\rho,\beta_{01},\beta_{03},\beta_{21},\beta_{23})$. Conversely $L(A)>L(B)$ forces the mass on A for equality. Invertibility forces all four other masses. This also applies to arbitrary probability mixtures since the nonnegative support deficit must vanish almost surely at equality.

Differentiate the moment equations at fixed instantaneous normal. The stationary terms vanish, leaving
\[
 \frac{d\lambda}{d\tau}
   =\lambda\sigma\,\frac{\partial_\tau F(B)}{F(T)} .
\]
This gives the uniform bound and the leading coefficient by evaluation at one. Analytic dependence follows from the contraction and the nonsingular formulas through that endpoint. The earlier central support, with its normal held fixed even across caps, is sharp only in the limit. The current inequalities follow the cap and have exact finite witnesses.

The [certificate](../artifacts/campaign55/radiuscap.json) uses decimal places 9 on the uniform tube, 40 at sample points, 12 for contraction numbers rounded down, 24 on outward derivatives and the [LIV conventions](campaign54_metric.md#global-support-proof) for the other controls. [Tests](../test_composition55_trianglejoint.py) reconstruct the six responses from physical radii, triangular incidences and hub elimination, also at $3\cdot2^{24}-1$. The size restriction comes from the chosen common interval and support boxes. The first loss of a positive mass or change of maximizing shape at smaller caps remains open.
