# R3 · How a change of metric becomes an operator

[Campaign R](../campaignR.md) · [Data and checks](metric.py) · [Archive](../../artifacts/campaignR/metric.json)

## The derivative of Regge curvature

Return to the [XLVII disks](../campaign47_proofs.md). They use a triangulated surface with positive radii $r_i$, edge lengths $r_i+r_j$, and log coordinates $u_i=\log r_i$. The geometry is intrinsic to those triangles. [Chow and Luo](https://arxiv.org/abs/math/0211256) give the circle-packing Ricci flow setting. Here we derive the operator and a finite step control for the particular experiment. There is no surface hypothesis on an arbitrary RDIC cell complex.

Let $K_i$ be $2\pi$ minus the angle sum at an interior vertex, or $\pi$ minus the sum on a boundary. For one triangle with radii $r,x,y$ and angle $\theta_r$ at $r$, the half-angle formula gives
$$
\sin^2(\theta_r/2)=\frac{xy}{(x+r)(y+r)},\qquad
\partial_{\log x}\theta_r=\frac{\sqrt{rxy/(r+x+y)}}{r+x}.
$$
The second equality follows by differentiating the first. It is symmetric in $r,x$. Each triangle contributes this positive weight to the edge joining $r$ and $x$. The numerator is its inradius by Heron's formula. Invariance under common scaling supplies the diagonal. Thus $D_uK=L$ is exactly a weighted graph Laplacian with these weights summed over incident triangles. In particular
$$v^\top Lv=\sum_{ij\ \mathrm{edges}} w_{ij}(v_i-v_j)^2.$$
Every connected component has a constant scale direction. Fixing a boundary meeting every component makes the interior block positive definite. Consequently fixed-boundary curvature is injective on the interior log radii by integrating along the straight segment between any two inputs. This is a uniqueness statement for prescribed defects, with no automatic existence claim.

Under continuous flow $\dot u_I=-K_I$ with fixed boundary, $\dot K_I=-L_{II}K_I$. The curvature itself diffuses with a changing operator. At a flat solution the linear response of interior log radii to boundary data is $-L_{II}^{-1}L_{IB}$. Substituting it into the boundary response yields the Schur complement $L_{BB}-L_{BI}L_{II}^{-1}L_{IB}$, precisely the elimination law of [the older electrical work](../../poly_complex_atg.md#elimination-electrical-response-and-information).

This also distinguishes two Laplacians in the project. On one equilateral triangle the new per-edge weight is $1/(2\sqrt3)$, equal to half the opposite cotangent. With radii $(1,1,3)$ the weight on the edge between the unit vertices is $\sqrt{3/5}/2$. The opposite angle has cosine $7/8$, so half its cotangent is $7/(2\sqrt{15})$. They differ. XLVII's mass-normalized cotangent interpolation acts on scalar fields on a fixed mesh. This derivative acts on log radii. One can equip it with a vertex mass matrix but that choice changes time.

The independent [two-interior disk](metric.py) has six triangles and unequal radii. All 36 centred finite differences agree with the symmetric matrix to $10^{-8}$, its rows sum to zero, total defect with boundary is $2\pi$, and the interior determinant is about 4.97649707. These are numerical checks of the derivation.

## A step size for every one-centre fan

For $n\ge3$ fixed positive boundary radii, $K(u)$ increases from $(2-n)\pi$ to $2\pi$ as centre log radius runs from $-\infty$ to $+\infty$. Each of the two weights from a triangle is strictly below $1/2$ since $\sqrt{rxy/(r+x+y)}<\sqrt{rx}\le(r+x)/2$. Therefore $0<K'(u)<n$. There is one flat radius. The explicit iteration
$$u_{\rm next}=u-K(u)/n$$
lies strictly between $u$ and the root unless already there, by the mean value theorem. The sequence converges to the root and contracts geometrically on its initial compact interval since the minimum derivative there is positive. For boundary radius one the solution is $\csc(\pi/n)-1$. A larger step can overshoot, as the unit step near the equal four-fan demonstrates.

On the 100 archived costs, start as before at radius $\sqrt2-1$. After eight steps the maximum absolute defect changes from 0.0766811145 at step $1/8$ to 0.0012913324 at $1/4$. Every recorded fan improves. The experiment reuses the known four costs. It does not predict a hidden fourth cost or imply an advantage in search. The proof covers arbitrary positive fan boundaries. A multi-interior parallel update couples coordinates and requires its own bound.

## A smooth interpretation of the same missing scale

For positive masses $x_i$, set $S=\sum x_i$, $p_i=x_i/S$. Then
$$\sum_i \frac{dx_i^2}{x_i}=\frac{dS^2}{S}+ S\sum_i\frac{dp_i^2}{p_i}.$$
Expand $dx_i=p_i\,dS+S\,dp_i$ and use $\sum dp_i=0$. The angular part becomes four times the unit-sphere metric in square-root coordinates. The [homogeneous Pascal action](../pascal_projective.md) of appending one letter $j$ moves $p$ by $(e_j-p)/(S+1)$. Two equal normalized points can therefore have unequal next moves. In a piecewise chart one may glue along equal angular coordinates for a static measurement. Propagating the next move requires the lost total or an equivalent rule for it.

**A hyperbolic family with a real shape.** To retain location and scale jointly, take one $N(\mu,\sigma^2)$ observation and an independent Gamma observation with shape $(d-1)/2$ and rate $\sigma^{-2}$ for real $d>1$. At integer $d$ the latter is half the sum of squares of $d-1$ additional centred normal observations. At $d=1$ omit that component. Use the Fisher metric, the expected outer product of scores. The normal contributes diagonal $1,2$ divided by $\sigma^2$ using its centred second and fourth moments. The Gamma scale score is $2(Y/\sigma^2-(d-1)/2)/\sigma$, adding $2(d-1)/\sigma^2$. Independence and zero-mean scores remove the cross term. In $x=\mu/\sqrt{2d}$,
$$ g=\frac{d\mu^2+2d\,d\sigma^2}{\sigma^2}
=2d\frac{dx^2+d\sigma^2}{\sigma^2}.$$
For the conformal metric $e^{2f}I$, $K=-e^{-2f}\Delta f$ with $f=\tfrac12\log(2d)-\log\sigma$, so $K=-1/(2d)$. Translations in $x$ and common dilations preserve the metric. Their infinitesimal fields are $\partial_x$ and $x\partial_x+\sigma\partial_\sigma$. The third field $(x^2-\sigma^2)\partial_x+2x\sigma\partial_\sigma$ has vanishing off-diagonal symmetric derivative and both diagonal derivatives $2x$, cancelled by the derivative of the conformal factor. These are three explicit Killing fields.

The dimension parameter changes curvature while the manifold still has two coordinates. The integer calibration uses a distinguished first direction. If the observations share scale noise the independence proof must be redone. No isometry to the disk mesh has been shown. The common transferable calculation is taking a derivative before throwing away a scale or boundary variable.
