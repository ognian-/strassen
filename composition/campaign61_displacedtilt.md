# LXI · A second reason the eleven-product spectrum stops short

[Forecast](sixtyone/displaced.md) · [Code](sixtyone/displacedtilt.py) · [Exact receipt](../artifacts/campaign61/displacedtilt.json) · [Tests](../test_composition61_displacedtilt.py) · [Earlier bracket and normalization](campaign60_turnprice.md#the-remaining-interval-at-eleven)

Hold the original seven products fixed. Each requested row allows Euclidean residual $10^{-3}$, with coefficient absolute sum at most 100. In the perturbed order-three experiment the supremum of the displacement $t$ at eleven products, or twelve with any one missing, now belongs to an interval of width $10^{-39}$.

$$
\begin{aligned}
 t_L &= 0.000707106824041502651765755075561605895,\\
 t_H &= 0.000707106824041502651765755075561605896.
\end{aligned}
$$

The first is feasible and the second impossible. There is also a negative result about the proposed method of closing the old gap. **No nonnegative reweighting of the squared response errors can close it** by the sum of the five lowest eigenvalues. We give a strict witness at $t_M=0.000707106824041502651765755075564>t_H$. The stronger upper bound uses the identity $R^2=R$ for a single projection. This is a distinction between choosing a subspace and averaging separate certificates. We leave equality of the two operational thresholds and exact attainment of their suprema open.

## A balanced diagonal tilt

Use the [nine coordinates of LX](campaign60_turnprice.md#closing-the-four-dimensional-transition) on the orthogonal complement of the old seven. Write $p=(P+Q)/2,\ q=(P-Q)/2$ for the active diagonal slopes, $a,c$ for the half-difference and half-sum of their residuals, and $r,s$ for half-sum and half-difference of the off-diagonal residuals. Their full squared norm is

$$
 G=p^2+q^2+6f^2+11h^2+5u^2+ha-uc+(a^2+c^2)/4+(r^2+s^2)/2.
$$

Use a missed five-plane with free $(u,h,P,Q,f)$ given by

$$
 a=Ah+Bq,\qquad c=C_p p,\qquad r=Cf,\qquad s=Dh+\beta q .
$$

The exact terminating rationals are `A,D,TRUE` in [the program](sixtyone/displacedtilt.py), with the tuple in order $B,C,\beta,C_p$. The tilt $B\simeq 1.8617935534\cdot10^{-18}$ and the opposite tilt $C_p\simeq-1.8617934406\cdot10^{-18}$ almost cancel in each of the two signed diagonal comparisons. Setting the diagonal correction to zero suppresses this freedom.

If $N$ has these five basis rows in the physical sixteen coordinates, its projection is $N^\top(NN^\top)^{-1}N$. Exact rational evaluation of all 28 quadratic errors at zero and $t_L$ gives strict slack in each, recorded in units of $10^{-55}$ rounded down. Interpolation gives all intermediate parameters. To turn this into **actual products**, use the [five centres and their right inverses](campaign60_turnprice.md#a-strict-saving-by-relaxing-the-old-answer). Each untilted constraint matrix has entrywise absolute sum at most 16. The right inverses of the five-constraint Jacobians have maximum row sum at most $5/2$. Each new constraint matrix differs by absolute sum at most $0.000349$. In a fixed-point box of radius $0.0004$, displacements of the input factors are at most $0.001$, so the residual after linear correction is bounded by

$$
 16(0.001)^2+0.000349(1.001)^2<0.0004 .
$$

The continuous map from the box to itself gives a zero at each centre. Each new product row moves in absolute sum by less than $0.033$. For each of the twelve losses, let $V$ be the square matrix of the surviving centre rows and the five untilted complement rows. The receipt checks $0.033\|V^{-1}\|_\infty<1$ and bounds $\|yV^{-1}\|_1/(1-0.033\|V^{-1}\|_\infty)$ by 100 for every target $y$ at both endpoints. Deleting the last five coefficients leaves precisely the orthogonal residual. Deleting a fixed extra product gives eleven clean products.

For the obstruction to weighting, take the second tuple `PAIR` in the same model, with $C_p=0$. Form another plane by reversing $B,\beta$ simultaneously. Both projections separately fail at $t_M$. Their average is a positive contraction of trace five and passes **every** squared reading strictly at $0,t_M$. Thus the minimum trace of any weighted sum over five-planes cannot exceed its value on this mixture. At least one of the two genuine planes has no larger weighted sum. This statement concerns the spectral relaxation on the old perpendicular space, without gain or product constraints in that relaxation.

## A quantitative test that excludes mixtures

Suppose some eleven rows including the original seven work at $t_H$. This is necessary also with twelve rows after loss of one new purchase. Choose any orthogonal projection $R$ onto five missed dimensions, using $G$-orthonormal coordinates. Identify coordinate functionals with their Riesz vectors. Put $e=10^{-6}$ and $T=t_H^2$. Both signs must meet the bound, so the same argument applies to any larger displacement by convexity. Weight the diagonal pairs equally and use the [off-diagonal sign weights of LX](campaign60_turnprice.md#the-remaining-interval-at-eleven) with difference $(\nu-T/2)/t_H$ of absolute value below one. This requires

$$
 \operatorname{tr}(RL)\le(1+2w)e,\qquad
 L=T(p^2+q^2)+Y(f^2+h^2)+a^2+c^2+K(r^2+s^2)+2J(fr+hs),
$$

where $Y=8wT,\ K=2w(1-T/4+\nu),\ J=4w\nu$. The code takes $\nu\simeq2.35294129915\cdot10^{-7}$ and bisects the balancing equation

$$
 B(z)=Y-11z-z^2/(4-z),\qquad K-T/2-J^2/B(T)=0
$$

in $w$, using the **lower** bracket point at resolution $10^{-62}$.

Three eigenvalues are low. These are zero in $(u,c)$, the low root $H$ of $B(z)-J^2/(K-z/2)=0$ in $(h,a,s)$, and the low root $F$ of $Y-6z-J^2/(K-z/2)=0$ in $(f,r)$. All lie below $T-4.99\cdot10^{-7}$. The axes $p,q$ have value $T$. The middle root $\tau$ in $(h,a,s)$ solves $K-z/2-J^2/B(z)=0$ between $T-10^{-52}$ and $T$. The other root in $(f,r)$ is $Y/6+2K-F>T+4\cdot10^{-21}$. The remaining two roots are at least four, from the pure $a$ test and the $u,c$ high eigenvalue five. Sign changes in the stated disjoint intervals certify the counts by dimension.

Expand the trace in this basis about $T$. The total budget for all nonnegative defects, including any slack in the weighted response inequalities, is at most

$$
 \delta=(1+2w)e-2T-H-F+(T-\tau)<7\cdot10^{-36}.
$$

Indeed each low diagonal deficiency $1-R_{ii}$ costs $T-\lambda_i$ and each high occupancy $R_{ii}$ costs $\lambda_i-T$, with the entire benefit of occupying $\tau$ already credited. Hence total low deficiency, occupancy of the high $(f,r)$ axis, and total occupancy of the two other high axes are respectively bounded by

$$
 l=\frac{\delta}{4.99\cdot10^{-7}},\qquad d=\frac{\delta}{4\cdot10^{-21}},\qquad m=\frac{\delta}{4-T}.
$$

Write $\eta=R_{\tau\tau}$. The two diagonal tests imply $R_{pp}+R_{qq}\le e/T$, hence $\eta\ge\eta_0=2-e/T-d-m>0$. Also $\eta<1/2$. In fact the two off-diagonal signs give $\|Rs\|\le10^{-3}$. The unit $\tau$ vector before normalization has $(h,a,s)=(z,\gamma z,1)$ for $z=-J/B(\tau)\in(0,3\cdot10^{-8})$ and $\gamma=\tau/(2-\tau/2)$. Its normalization divisor is

$$
 N=\sqrt{1/2+(11+\gamma+\gamma^2/4)z^2}.
$$

Thus $\|s\|^2=2$ and $s(\tau)=1/N$ leave a perpendicular component of norm below $10^{-5}$. Now $R^2=R$ forces

$$
 R_{\tau p}^2+R_{\tau q}^2
 \ \ge\ \eta_0(1-\eta_0)-l-d-m.
$$

The off-axis squares in any low column sum to at most its deficiency. In a high column they sum to at most its occupancy. The inequality follows by subtracting these bounds from $\eta(1-\eta)$. A mixture can evade this lower bound.

To see the conflict, put $xRy=\langle x,Ry\rangle$. Both signs of each diagonal reading must fit, so their accumulated weighted slack gives

$$
 t_H\big(|(a+c)R(p+q)|+|(c-a)R(p-q)|\big)\le\delta .
$$

Consequently the vector $(aRp+cRq,\ aRq+cRp)$ has norm at most $\delta/t_H$. Split it by eigenaxes in its first arguments. The $\tau$ contribution has length at least

$$
 (\gamma z/N)\sqrt{\eta_0(1-\eta_0)-l-d-m}.
$$

The low axes contribute at most $10^{-14}\sqrt l$. Only $H$ contributes there, with $|a(H)|\le H/((2-H/2)\sqrt{11})$. The high $(f,r)$ axis and $p,q$ have both diagonal coordinates zero. On the other two high axes $a(i)^2+c(i)^2\le\lambda_i$ since the remaining form is positive semidefinite. Each axis uses only one of $a,c$. Cauchy–Schwarz bounds the sum of their contributions by $\sqrt{2\delta/(1-T/4)}$. The receipt uses outward rational endpoints for every radical and root. In units $10^{-18}$ the lower bound is greater than **3.723586516** while the three upper terms together are less than **3.723586465**. This contradiction proves the claim.

The transfer is two-way. The signed decoder's two actual errors expose an off-diagonal matrix entry missed by the weighted trace. In return, the projection identity identifies which diagonal tilts to balance in the physical purchase. A next test is a rank-sensitive bound using joint constraints on the two high axes, then rechecking the gain after a loss without allowing independent projections at the two signs.
