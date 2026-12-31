# The two interior prices after a Coxeter gallery is full

[Guide](campaign60_calibrations.md) · [Prediction log](sixty/calibrations_local.md) · [Exact calculation](sixty/calibrations_localmetric.py) · [Pivots, inverses and widths](../artifacts/campaign60/calibrations_localmetric.json) · [Checks](../test_composition60_calibrations_local.py)

**Knowing which metric was used saves one product in each of two disjoint regimes at order six. At order five no disclosure can save a product on this panel.** Retain the [historical galleries](campaign59_gocstep.md#retaining-the-products-changes-the-coxeter-experiment), including their physical coordinates. The two length-$m$ paths have the same endpoints. After the thirteen independent products have been installed, changing the sign of a lift of a chamber acts trivially on every conjugate. Changing one metric entry and compensating on the other diagonal can still change the price.

## Request and tariff

For $m=5,6$ put $x=2\cos(\pi/m)$ and
\[
 S=\begin{pmatrix}-1&x\\0&1\end{pmatrix},\qquad
 T=\begin{pmatrix}1&0\\x&-1\end{pmatrix},\qquad
 G_t=\begin{pmatrix}2+t&-x\\-x&2-t\end{pmatrix}.
\]
Demand $AB$ and the four entries for every $A h Y_t h^{-1} B$, where $h$ runs over the group, $Y_t=JG_t=D+tE$, $D=JG_0$, $J$ is the positive quarter turn and $E$ the swap. The metric is positive throughout $|t|\le1/16$. Keep the scaled generator throughout. Use the same absolute Euclidean tolerance $\epsilon=10^{-3}$ per real coefficient row of length sixteen and gain at most 100, measured by the sum of absolute readout coefficients. Free linear readout follows installation. Each new purchase is a product of an arbitrary real left and right linear form.

The **retained** experiment keeps the actual first independent purchases on each path. The ranks are $7,10,12,12,13$ on the first five visits at order five and $7,10,13$ at order six. The **fresh** experiment keeps just the seven products at the identity. Both demand the whole family, regardless of which path installed the products. For known sign the installer learns $t$ before buying further products. For hidden sign it knows $|t|$ and has to install one list from which either request can be answered after the sign arrives.

| Absolute perturbation | Order five retained | Order six retained, known | Order six retained, hidden | Fresh five | Fresh six, known | Fresh six, hidden |
|---:|---:|---:|---:|---:|---:|---:|
| 0 |14|14|14|11|11|11|
| $1/65536$ |14|14|14|11|11|11|
| $11/10000$ |15|14|15|13|12|13|
| $31/10000$ |16|15|16|15|14|15|
| $1/16$ |16|16|16|16|16|16|

These are **total** product counts. The [fresh calculations](#fresh-products-at-the-two-interior-probes) close both intermediate prices. At zero error the retained price is fourteen at zero, sixteen at every nonzero perturbation. Fresh prices at zero error are eleven and sixteen. Retaining products can make the next purchase cheaper while charging more for the whole gallery.

## A trace is the complete missing measurement

Write $L(Z)_{\alpha\beta}=\sum_i Z_{i\alpha,\beta i}$ and discard its scalar part. The old calculation gives zero on every chamber purchase. By saturation its kernel is exactly the retained space. Use the traceless coordinates
\[
 E,\qquad F_0=\operatorname{diag}(-1,1),\qquad J,
\]
orthonormal with inner product $\langle X,Y\rangle=\operatorname{tr}(X^TY)/2$. The least norm lift of a traceless matrix $H$ occupies each diagonal block with $H/2$ and has Euclidean norm $\sqrt{\langle H,H\rangle}$. An off-diagonal requested entry already belongs to the retained span. Each diagonal entry has the **same** trace $hY_t h^{-1}$.

Consequently $j$ purchases suffice precisely when some $j$-plane in this three-space is within $\epsilon$ of every required trace. Necessity follows by projection. For sufficiency buy $\operatorname{tr}(A)$ times the right form with coefficient $H$ for an orthonormal basis of the plane. Subtract the least norm lift of the error from each exact request. It now has an available trace. No additional error is charged.

This argument respects the gain cap. Complete each path's actual pivots to a basis by the three purchases with right coefficients $E,F_0,J$. In the inverse, the sums on the first thirteen coefficients are at most 70 for each coordinate row and 54 for each exact $D$ or $I$ row. These bounds use outward rational evaluation of the two quadratic fields. Below, the sum of absolute entries of any conjugate of $E$ is at most eight. Thus replacing $D$ by a perturbed conjugate and allowing for the lifted error costs at most $70(8/16+4\epsilon)$ extra. Changing the three trace purchases to the chosen plane's basis does not affect the first thirteen coefficients, since the right factor depends linearly on the trace. The remaining gain is at most $\sqrt3$ times the norm of the desired projected trace, less than six. The sum is below 100.


## Which traces are present?

Set $c=x/2$, $s=\sqrt{1-c^2}$ and $U=SE$. Then $T=ESE$, $ST=U^2$, and
\[
  U^j E=\cos(j\pi/m)E+\sin(j\pi/m) F,\qquad
  F=(F_0-cJ)/s,\qquad D=2(J-cF_0).
\]
In particular the sum of absolute entries of $U^jE$ is at most $\sqrt{4+4(1+c)^2/s^2}<8$. The determinant sign takes every conjugate of $D$ back to $D$. After this freely reversible sign, the perturbation exponents in $U^jE$ are $4k$ and $4k+2+m$ modulo $2m$. Thus order five supplies a **decagon**, already closed under changing $t$ to $-t$. Order six supplies a **triangle** at the three cube roots of unity. Requiring both signs fills the hexagon.

Each panel spans the full three-space as soon as $t\ne0$. At zero just $D$ is needed. The identity and the three traceless readings also span every elementary coefficient in each of the four output blocks. This gives the exact fresh lower bound of sixteen off zero.

## The last tolerance threshold

Let $t$ now denote the absolute perturbation and put $q=s/\sqrt{1+c^2}$. The least possible maximum error with two more purchases is
\[
\begin{array}{ll}
 \delta_5(t)=t q\cos(\pi/10),&\text{either sign rule},\\
 \delta_{6,\pm}(t)=t q\cos(\pi/6)=t\sqrt{3/28},&\text{hidden sign},\\
 \delta_{6,+}(t)=3t/\sqrt{88+48t+7t^2},&\text{either fixed sign}.
\end{array}
\]
The sixteenth purchase is necessary precisely when the relevant $\delta$ exceeds $\epsilon$.

To check the first two formulas take a unit normal $n$ and write $r=\langle D,n\rangle$, $a=\langle E,n\rangle$, $b=\langle F,n\rangle$. Opposite perturbations force the maximum absolute reading to be $|r|+t$ times the polygon support on $(a,b)$, where only the support is multiplied by $t$. For $r=0$ the two coordinates on the unit circle in $D^\perp$ scale by $1,q$. Thus the minimum is at least $tq$ times the inradius of the regular polygon, attained on the $F$ axis after projecting it into $D^\perp$. In general decompose $n=n_0+\rho D/\|D\|$. The support can decrease from its value at $n_0$ by at most $|\rho|\|F\|$, and $\|n_0\|\ge1-|\rho|$. The linear charge $|\rho|\|D\|$ exceeds this possible loss and the loss from shortening $n_0$ for every $\rho\ne0$ on the tested interval.

For a fixed triangle maximize $\|n\|^2$ subject to its three readings lying in $[-1,1]$. At a maximum the three readings $z_j$ may all be taken at vertices. In the positive case
\[
 r=(z_0+z_1+z_2)/3,\quad
 a=(2z_0-z_1-z_2)/(3t),\quad b=(z_1-z_2)/(\sqrt3\,t).
\]
Here $\|n\|^2=a^2+7b^2+8\sqrt3\,br+7r^2$. The largest value occurs at $(1,1,-1)$ or its negative. The opposite sign for $t$ exchanges $z_1,z_2$ in selecting a maximizer. Inverting the maximum length gives the third formula. At $t=0$ continuity or direct inspection gives zero.

## The first tolerance threshold

One more purchase cannot be avoided, since the average trace is $D$ and has norm above two. On the symmetric panels exactly one suffices through $t=\epsilon$. The line of $D$ works because the projection of $F$ perpendicular to $D$ has length $q$. Conversely the two readings $D\pm t E$ force an average squared distance of at least $t^2$ from any line, by orthogonality and $\|D\|>t$.

For a single triangle the following exact criterion applies at every $t$. Write its three vectors as $w_j$. The distance from zero to the closed triangle with vertices
\[
           w_j/\sqrt{\|w_j\|^2-\epsilon^2}
\]
must be at least one. Indeed a unit vector along an admissible line must pair to at least one with each displayed vertex, after choosing its sign by $D$. The three pairings have the same sign since each original vector is within $1/4$ of their average and the line is within $\epsilon$ of that average. Conversely use the direction to the nearest point of the triangle and the supporting hyperplane inequality there.

For the two new probes there are simple explicit checks. At $11/10000$ choose the line of $D+3t E/14$, reversing the perturbation if needed. Projecting the perturbations perpendicular to $D$ gives a triangle enclosed by the circle with centre $3E/14$ and radius $11/14$. Use in the new line the same $D$ coefficient as in each original target. The remaining distance is at most $11t/14+(3/14)t^2$, since $|\langle F,D\rangle|/\|D\|^2<1$. This fits. At $31/10000$ a line would have to be within $\epsilon$ of $D$, hence at distance at least $\sqrt{1-\epsilon^2/7}$ from $E$. Subtract the average of the other two traces from the first to obtain $\pm3tE/2$, whose distance from the line would have to be at most $2\epsilon$. The inequalities conflict.


## Fresh products and the date of the lift

With seven at the identity the [four absent coordinates](campaign59_gocstep.md#stability-under-a-genuine-metric-change) on $D+tE$ give a permuted diagonal of least magnitude $2-t$. Any three-purchase repair has total Frobenius error at least that large on these four rows, exceeding $2\epsilon$. For an upper bound put $C=I+D$ and append products 1,2,3,6 of the standard list on $(AC,CB)$. The stored coefficient rows produce $AB,ADB$ exactly. The perturbation costs error at most $8t$ when ignored, enough for $1/65536$. At the other end extend the seven by the nine coordinate purchases in the receipt. Their gain bounds from exact coordinate rows and $D$ keep all outputs below 100 on the whole interval.

To see why $1/16$ requires all sixteen even at tolerance, take a unit vector orthogonal to any proposed smaller installation. Each of its four blocks is a traceless matrix since $AB$ belongs to the old span. At least one has norm at least $1/(2\sqrt2)$ in the three-space convention. Pairing against that block forces row error at least $\delta_m(t)/\sqrt2$, greater than $\epsilon$.

The retained numerical price counts independent installed products on either route. For either order no gallery movement separates $h$ from $-h$ by these conjugations or by the seven scalar products. At six one **different** binary disclosure matters at both new probes. Knowing the sign before purchase saves exactly one. Once the number and span of purchases are frozen, revealing the sign at readout cannot obtain the lower price. A single physical observation at any available interior chamber can supply the sign. Use the two known alternatives $hY_{\pm t}h^{-1}$ and pair with a unit direction of their difference using a calibrated probe. Even a single row of $A$ and column of $B$ suffices by singular vectors. The largest singular value of $hEh^{-1}$ is at least one by determinant, so an observation with absolute error $\epsilon<t$ separates. This is a measurement of the actual action on a chosen input before installation, charged separately. Repeating an endpoint quote of the **price** cannot do it. In the [arrow problem](campaign60_calibrations_local.md) the retained product forgets a factor sign by a different mechanism.


## Fresh products at the two interior probes

[Exact fresh purchases](sixty/calibrations_localfresh.py) · [Products and errors](../artifacts/campaign60/calibrations_localfresh.json)

Give up the intervening gallery products and start just with the seven. The two sign savings **both** survive. A different obstruction gives the lower bounds, since there is no longer a saturated trace plane.

Let $d$ be the dimension missing from a proposed installation. Choose an orthonormal basis of this missing space, and write its blocks at each output $i,j$ as
\[
           (a E + b F_0 + w J)/\sqrt2 .
\]
Here $a,b,w\in\mathbb R^d$, one coefficient per omitted direction. The blocks are traceless since the ordinary product is present. Pairing with the seven installed products gives just three more constraints
\[
 b_{00}+b_{01}=b_{10}+b_{11},\qquad
 a_{01}=w_{01}-b_{01},\qquad a_{10}=b_{10}-w_{10}.
\]
In each block use the orthogonal variables
\[
 \rho=\sqrt{1+c^2},\qquad u=(b+cw)/\rho,\quad v=(w-cb)/\rho .
\]
Omitted dimensions charge a total
\[
                  d=\sum_{i,j}(\|a\|^2+\|u\|^2+\|v\|^2).
\]
Since each requested row has projection of norm at most $\epsilon$ on the whole missing space, the average request on each block gives $\|v\|\le p=\epsilon/(2\sqrt2\rho)$. Write $f=(b-cw)/s=q u-2cv/(s\rho)$ and $l=\epsilon/(\sqrt2 t)$. At every angle $\theta$ of the actual panel one has
\[
             \|2\rho v/t+a\cos\theta+f\sin\theta\|\le l.
\]
Use either sign for a disclosed triangle, with the corresponding angles.

**At $t=11/10000$.** If $d\ge4$, a unit combination of the omitted directions kills all four $b$ coefficients by their linear relation. It then has $|w|\le \epsilon/(2\sqrt2)$ on each block, and both off-diagonal $a$'s have that same bound. On a symmetric panel $\pm E$ gives $|a|\le l$ on each diagonal block. Together the squared norm is at most $2l^2+6\epsilon^2/8<1$. On a triangle with $d\ge5$ kill also the first diagonal $a$. The difference of the first vertex from the average of the others gives $|a|\le 4l/3$ on the remaining diagonal. Again the squared norm is below one. This proves lower prices 13 and 12.

**At $t=31/10000$.** In order five use the two angles $\pm72^\circ$ to get $\|f\|\le l/\sin(72^\circ)$. Thus $\|u\|<0.527$, and $\pm E$ gives $\|a\|\le l$. The summed norm bound gives $d<1.32$. For a single triangle use the two angles at opposite heights to get $\|f\|\le2l/\sqrt3$. Hence $\|u\|<0.699$ and $\|a\|\le4l/3$, giving $d<2.33$. For the hexagon each angle is paired with its opposite. At $\pm60^\circ$, adding the squares after cancelling the common centre by antipodes gives
\[
       \tfrac14\|a\|^2+\tfrac34\|f\|^2\le l^2 .
\]
In the Euclidean direct sum of these two components replace $f$ by $qu$, increasing the radius by at most $\sqrt3 c p/(s\rho)$. Since $3q^2/4=3/28<1/4$, we obtain
\[
         d\le 4\left[\frac{28}3
             \left(l+\frac{\sqrt3 c p}{s\rho}\right)^2+p^2\right]<1.96.
\]
The three lower prices are therefore 15,14,15.


### Attainment by simple products in the old coordinates

At the smaller probe take the earlier eleven, shifting their centre from $D$ to $D+(t/5)E$ for a single triangle with its **signed** $t$. Append one product with left coefficients $(0,1,1,0)$ and right coefficients $(2,1,1,2)$. This almost balances the two diagonal swap directions in the omitted space. For the symmetric panels keep the centre $D$ and buy two products. Use left coordinate 0 with right vector $(-c,0,1,0)$ and left coordinate 2 with $(0,-c,0,1)$, in zero-based row order.

At the larger probe on either symmetric panel take one omitted normal with $b=(1,9/10,9/10,1)$ in block order, $w=cb$, off-diagonal $a$ given by the required relations and diagonal $a$ zero. For the single triangle take two omitted normals. Their coordinates are given by the eighteen signed integers in the [verifier](sixty/calibrations_localfresh.py), scaled by $10^{-9}$. Read these numbers in pairs as $b_{00},b_{01},b_{10},a_{00},a_{11}$ followed by the four $(2/t)(w-cb)$ in block order. The three old relations specify the rest. Reverse both input address orders for the negative triangle. The positive coordinates were found by numerical minimization of the largest of the twelve squared projected lengths with an orthogonality constraint. The finite rational coordinates, after rounding, suffice without assuming either exact orthogonality or attainment of a numerical optimum.

For a proposed left factor of each additional purchase, annihilating the omitted normals is a system of one or two homogeneous equations on the right factor. Keep two or three columns respectively and use the signed maximal minors. Normalize by one specified coordinate. The stored choices of left factors and columns give eight or seven actual rank-one purchases. For every installation compute an exact basis of the annihilator of the whole purchase list, append it to the purchases, and solve for each requested coefficient row in this full basis. The last terms are precisely the orthogonal error. The retained terms give the actual linear decoder. The archive rounds each absolute coefficient outward in its quadratic field before evaluating these bounds.

| Probe | Panel | Products | Gain at most | Squared error at most, in units of $10^{-12}$ |
|---|---|---:|---:|---:|
|0.0011|five|13|13|411470|
|0.0011|six, one sign|12|10|787464|
|0.0011|six, hidden|13|10|257090|
|0.0031|five|15|14|993030|
|0.0031|six, one sign|14|12|999370|
|0.0031|six, hidden|15|15|611566|

The final triangle is close. An assumption that the lifted centre stays fixed would miss this installation. The direct return test is to locate the first tolerance at which the two omitted dimensions no longer fit, retaining the rank-one realization and the gain bound separately. Then test when a buyer who has already installed an initial gallery segment first loses this option.
