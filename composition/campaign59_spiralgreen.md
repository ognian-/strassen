# Green measurements on the wrong chart and the right clock

[Forecast](fiftynine/spiralgreen.md) · [Calculations](fiftynine/spiralgreen.py) · [Records](../artifacts/campaign59/spiralgreen.json) · [Tests](../test_composition59_spiralgreen.py) · [Context protocol](context/README.md)

A displacement of the **receiver alone** can reverse the movement score. The discarded harmonics in a correct flux measurement can identify the direction of a miss.

## Which scale was held fixed?

Use the supplied Green comparison with $b=s=1$. At each independent restart draw two independent planar points and ask both at the same uniform squared threshold. At squared observations $Y_1,Y_2$ in $[0,1]$, two misses have probability $p=E\min(Y_1,Y_2)$ and disagreement has probability $d=E|Y_1-Y_2|$. A common fixed unit scale gives $p=d=1/3$. The nominal exponent is $p/d$ and movement score $d-p$. Each pair costs two membership calls.

1. Map a uniform disk by an arbitrary invertible real matrix $B$. Transport the gauge to $\|B^{-1}x\|$. Both readings survive, including a common rotation. Instead take $B=\operatorname{diag}(1,1/2)$ and leave the gauge round. Now $Y=a(\theta)U$ with $U$ uniform, $\theta$ uniform independent and $a=1-\tfrac34\sin^2\theta$. The geometry is fixed. Conditional on angles the Green movement formula applies with two different effective scales. Thus $d-p=E[(a-a')^2/(2\max(a,a'))]>0$ strictly and $d+2p=5/8$. The experiment can be coupled path by path to **random renewals of a radial scale**. No number of these bits alone distinguishes the two mechanisms.
2. Keep the disk round. Translate the receiver by $j$ radii and normalize distances by $1+j$. At $j=1$ the squared distance has decreasing density $f(y)=4\arccos\sqrt y/\pi$. This law itself has a nonconstant uniform scale mixture, with mixing density $-y f'(y)$ by integration by parts. The same strict inequality follows.
3. At $j=3$, $Y=(9-6X+\|x\|^2)/16$ with $X$ the first coordinate in a unit disk. Hence $\mu=19/32$, $\operatorname{Var}Y=(9+1/12)/256$. Cauchy gives $d-p=3d/2-\mu\le 3\sqrt{2\operatorname{Var}Y}/2-\mu<0$. Such a reading **excludes** the proposed radial renewal mechanism at this exponent. It does not exclude displacement of a sensor.

| Receiver | Two misses | Disagreement | Movement | Apparent exponent |
|---|---:|---:|---:|---:|
|Transported ellipse|0.33333|0.33333|0|1|
|Round on ellipse|0.18147|0.26206|0.08059|0.69248|
|Displaced by one|0.22671|0.29658|0.06987|0.76440|
|Displaced by three|0.48533|0.21684|−0.26849|2.23820|

The numerical checks split the angle square at equal scale, or integrate squared survival by the disk lens area. Both quadrature orders 32 and 64 agree to $10^{-11}$ with the area and first moment tests. Those discrepancies are checks. The sign proofs use no numerical tolerance.

## A paid direction and a hidden seam

Give the upper semicircle two possible angular densities $(1\pm\cos\theta/2)/\pi$. Use the same independent radial density $\alpha r^{\alpha-1}$, $0<r<1$, for $\alpha=1,3/2,2$. Every centred radial transcript agrees in law. One extra sign of the first harmonic has mean $\pm1/\pi$ and is sufficient in distribution. Majority on $N$ independent signs has each error at most $\exp(-N/(2\pi^2))$ by the bounded-variable inequality. A full measurement of the first cosine instead gives means $\pm1/4$. The degree-$k$ weak Euler rule reverses the radial attenuation $\alpha/(\alpha+k)$. It cannot supply an angular measurement which the detector omitted.

On a separate two-sector test let $\rho=c r^{\alpha-2}$ and use physical area. The radial field $\rho x/\alpha$ integrates to the weighted area by divergence. Its normal component on a ray is **zero**, even at a genuine jump in $c$. The rotated field $\rho Jx/\alpha$, $J$ a positive quarter turn, has outgoing ray flux $\pm c/\alpha^2$, integrated to radius one. With $c=1$ and a second chart reflected in the common ray, forgetting to transport $J$ gives a spurious sum $2/\alpha^2$. Transport gives zero. Double the second density and the signed remainder is $-1/\alpha^2$. Inner boundary masses vanish as $O(r^\alpha)$. For overlapping arcs $[0,\pi],[\pi/2,3\pi/2]$ of common density one, the area is $(\pi+\pi-\pi/2)/\alpha$. The two intervening ray terms of the sum cancel against the intersection with its own oriented endpoints. The same formula works on any subdivision with transported values. An annular chart supports $d\theta$ of period $2\pi$ even with every seam matched, so agreement of traces leaves a separate cycle observation. These are local compatibility and period tests of the sort used by the [chart calculation](campaign59_charts.md), at specified measures.

## A clean disk on the moving well

Use [the gradient correction](campaign59_precision.md#a-fresh-reading-independent-of-old-errors), measuring offsets and radii in units of $\sqrt A$, gradients in units of $\sqrt A$, and flux in units of $A$. At the root start and terminal date take $S=2^{256}$, depths $A=S,3S$. These dates have no active intermediate platform transition. The centre at the second date is the endpoint. Translation cancels after forming the queried offset from it. Tests deliberately place a disk relative to the centre to assess the instrument. A searcher needs the branch guarantee separately.

Let $h$ be the normalized offset, $P$ its squared projection on the chosen plane, $B=1-1/A-\|h\|^2$, $r=R^2$, and $u=h\cdot n$ for outward unit normal $n$. On a clean disk the normal reply divided by $6R$ is $(B-r-2Ru)^2(1+u/R)$. Its mean $Q=\Phi/(12\pi R^2)$ gives a separable table
\[
              Q-r^2=(B-2P)(B-2r).
\]
Every two by two minor across planes and radii vanishes. The common radius factor vanishes at $2r=B$ and the plane factor at $2P=B$. Both are positive on the [inversion ball](campaign59_precision.md). Two radii at one such plane recover $B$ as twice the intercept divided by the negative slope, then each plane needs just one mean to recover $P$. Vanishing minors are necessary. They do not prove the well was found. Independently integrating the planar trace divided by 12 uses disk moments $E|x|^2=r/2$, $E|x|^4=r^2/3$, $E(h\cdot x)^2=Pr/4$. It agrees exactly over rationals with each square rule at both radii, both dates, three offsets, three planes and two rotated frames. Opposite readings alone in a direction give the same product with $2P$ replaced by $4u^2$.

### What the Coxeter rotations forget

The rotation groups of $A_2,B_2,G_2$ have orders 3, 4 and 6. Only the triangle aliases a nonconstant term into the mean. For $z=h_1+i h_2$ and starting angle $\theta$, the triangle mean is
\[
              Q+R\,\Re(z^3e^{-3i\theta}).
\]
Thus two phase shifts $0,\pi/6$ and a square recover a signed cubic. In reverse, the phase-sensitive observation predicts the alias of every rotated triangle. A square kills it, a hexagon also kills it, and an arbitrary orientation cannot replace a known rotation mark. These are instances of the order selection in a Niven measurement. For $(3,-2,4,1,-1,0)/128$ at $R=1/16$, the two excesses in the first plane are $-2.68221\cdot10^{-7}$ and $-1.37091\cdot10^{-6}$.

For **fixed linear normal rules** at generic small radius four sites are minimal for $Q$ and seven for $Q$ plus the complex cubic. Indeed the profiles as the offset varies span all Fourier modes $0,\pm1,\pm2,\pm3$. Circle shifts isolate each mode. The cubic coefficient is nonzero for a nonzero projection, the second is proportional to $2r-B$, and the linear coefficient for small projection is nonzero on the inversion ball. With at most three prescribed points, the squared modulus of the monic polynomial vanishing there is a degree-at-most-three trigonometric polynomial with positive mean. With six or fewer points, multiply the monic polynomial by $e^{-3i\theta}$, then retain a real or imaginary part with nonzero third harmonic. Seven equispaced readings recover all the coefficients by discrete Fourier inversion. At nonzero projection the phase of the first harmonic also resolves the threefold ambiguity, since its multiplier has the sign of
\[
           (B-r)^2-4r(B-r)+3rP>0
\]
on the inversion ball. The lower bounds are for linear functionals on the full span. They do not assert nonlinear lower bounds for the restricted manifold of well profiles.

### Errors, prices and a counterexample

With error $\eta$ per normalized gradient, the flux error is at most $2\pi R\eta$, or $2\eta/R$ per disk area. Aligned normal errors attain it. Taking the cubic coefficient from seven sites gives error at most $2\eta/(6R^2)$ on $z^3$. Direction is poorly conditioned near zero. All these prices count independent sites. The flux and area bounds also hold with original $R,\eta$ in original units.

For a separate local inverse, take just the six positive axis normal components at $h+Re_i$, without their antipodes. Write the resulting vector as $G(h)$. On $\|h\|+R\le1/8$ each derivative row differs from $6 e_i^t$ by at most $6(2/A+6/64)$, by differentiation. Consequently $G$ is strongly monotone with constant $c=6[1-\sqrt6(2/A+6/64)]>4.6$ at the tested depths. The map $h\mapsto h+(y-G(h))/6$ followed by projection onto this trial ball is a contraction. Its fixed point has error at most $\sqrt6\eta/c$ by the projection inequality. Fewer fixed continuous scalar readings cannot embed an open six-ball by invariance of domain. A single full-vector reading retains the established $\eta/4$ inverse. In the archived perturbation the axis errors all have the same sign. The measured ratios stay below 0.427 and 0.175 respectively. Neither scalar receiver reduces the query price of that local inverse.

At $h=(1/2,0,\ldots)$ and $R=3/4$, direct integration on the surviving arc gives $Q\simeq0.11479$, the square gives 0.09082 and extending the polynomial gives 0.22266. At $7/8$ these become 0.09385, 0.07913 and 0.39087. At radius two the boundary vanishes while enclosing the well. Flux is a consistency and orientation test inside a verified branch. The [gradient search cost](campaign59_precision.md) still applies.

## Research omissions and constraints

### Policy restrictions

None in this experiment.

### Interrupted investigations

None.

### Mathematical obstacles

Linear lower bounds leave nonlinear normal-only receivers open. Determine the minimum joint flux and signed recovery count when the clean profile family is promised.

### Technical limitations

The lens and cutoff values are numerical. The clean divergence checks are exact. No finite empirical sample is used to infer a transition law.

### Scope deviations

The two platform dates use known truth to place the instruments for verification. A fresh acquisition must pay the original search price. No claim concerns a moving cutoff inside a disk.
