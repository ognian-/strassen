# Pricing the order-three turn and insuring its products

[Predictions](sixty/turnprice.md) · [Previous thresholds and inputs](campaign59_gocstep.md#the-exact-last-threshold-for-the-perturbed-metric) · [Orders five and six](campaign60_calibrations_localmetric.md)

Keep the seven original Strassen products. Buy additional real products of two linear forms. With $A,B$ real two by two inputs, retain $AB$ and request all four entries of $Ah(D+tE)h^{-1}B$ for all six order-three chambers. Here $D=(1,-2,2,-1)$ in row order, $E$ swaps the two coordinates, and $0\le t\le 1/16$. A readout may have Euclidean error $\epsilon=1/1000$ in its sixteen coefficients and absolute decoder coefficient sum at most 100. Count every scalar product. A cheaper installation must meet both constraints simultaneously.

## Price table

Let $a_-,a_+$ be the lower and upper thresholds divided by $\epsilon$ from [the final spectral bounds](#the-remaining-interval-at-eleven), and let
$b=\sqrt{T_4}/\epsilon$ from the [exact four-dimensional threshold](#closing-the-four-dimensional-transition). Set $x=t/\epsilon$. Install the extra products before knowing which products will disappear. Announce failed addresses before decoding. In the following intervals the first three prices are exact except for the indicated range.

| $x$ | No loss | Any one loss | Any two losses | Maximal erasure sets checked on the stated witness | Gain strictly below |
|---|---:|---:|---:|---:|---:|
| $0\le x\le a_-$ | 11 | 12 | 13–14 | 12 singles on 12 | 100 |
| $a_+\le x\le b$ | 12 | 13 | 14 | 91 pairs on 14 | 90 |
| $b<x\le 5/\sqrt{18}$ | 13 | 14 | 15 | 105 pairs on 15 | 96 |
| $5/\sqrt{18}<x\le 5/\sqrt{12}$ | 14 | 15 | 16 | 120 pairs on 16 | 73 |
| $5/\sqrt{12}<x\le \sqrt{67/18}$ | 15 | 16 | 17 | 136 pairs on 17 | 77 |
| $\sqrt{67/18}<x\le 62.5$ | 16 | 17 | 18 | 153 pairs on 18 | 80 |

The one omitted interval $(a_-,a_+)$ has the bounds of its neighboring rows. At zero, requiring the original turn exactly closes the 13–14 range at 14. With two losses the four-plane construction gives the upper bound throughout the first row, with gain below 90. The earlier twelve-product witness has gain below 52 on its shorter interval. Extending to the final lower endpoint uses the larger gain budget. If instead new purchases can be made *after* learning the losses, buying exact replacements of the damaged products restores a minimum no-loss list at one replacement per loss. This changes when the extra products must be chosen.

[All bounds and counts](../artifacts/campaign60/turnprice.json) · [Verification program](sixty/turnprice.py) · [Independent checks](../test_composition60_turnprice.py). The starting bound of eleven uses the [four private coordinates](campaign59_gocstep.md#stability-under-a-genuine-metric-change). The last transition uses the [earlier one-dimensional obstruction](campaign59_gocstep.md#the-exact-last-threshold-for-the-perturbed-metric). The new calculations concern the simultaneous directions, true scalar product realizations, the strict savings at both early transitions and failure of entire products.


## What two signs buy in a lower bound

Let $k$ orthonormal directions in the coefficient space be missed by every purchased product. Regroup each into the four output positions as in the [last threshold proof](campaign59_gocstep.md#the-exact-last-threshold-for-the-perturbed-metric). Every block $Z$ is traceless, since the seven give $AB$. Now each entry of $Z$ is a vector of length $k$, one component for each missed direction. Take the vector pairings $r,p,q$ against $D,E,F$ with $F=(1,-1,0,-1)$. For every block, and $w=p,q,p+q$, projection of **both signs** gives

$$
 \|r\|^2+t^2\|w\|^2+2t|\langle w,r\rangle|\le\epsilon^2 .
$$

Discarding the last term as in the previous bound costs precision near a transition. In each diagonal block use

$$
18\|Z\|^2=4\|p\|^2+10\|q\|^2+10\|p+q\|^2
-8\langle q+(p+q),r\rangle+5\|r\|^2 .
$$

After multiplying by $t^2$, the two terms with coefficient 10 pay for the mixed term, since $8t\le20$. The remainder in $\|r\|^2$ has coefficient at most $5t^2-24$. Thus $t^2\|Z\|^2\le4\epsilon^2/3$.

On each off-diagonal block write its upper-left entry as $b$. The actual purchases constrain the block to one of the forms

$$
 \begin{pmatrix}b&b\\r/2&-b\end{pmatrix},
 \qquad
 \begin{pmatrix}b&-r/2\\-b&-b\end{pmatrix}.
$$

Here $w=2b\pm r/2$ occurs up to a sign. Then $\|Z\|^2=3\|w\|^2/4\mp3\langle w,r\rangle/4+7\|r\|^2/16$. The same inequality absorbs the last two terms and gives $t^2\|Z\|^2\le3\epsilon^2/4$. Summing over the four blocks proves

$$
             k\,t^2\le\frac{25}6\,\epsilon^2.
$$

At equality and $t>0$ the missed directions must have $r=0$ everywhere. Thus exact preservation of the unperturbed turn becomes compulsory at a threshold in a problem allowing approximate answers.

## Five coordinates hidden by the old answer

When all $r$ vanish the missed space lies in a fixed five-space $K$. With input entries flattened in row order, its matrix is

$$
 \begin{pmatrix}
 A&B&(A+P)/2&B\\
 (P-A)/2&0&-A&-B\\
 C&V&0&(V+Q)/2\\
 -C&(Q-V)/2&-C&-V
 \end{pmatrix},
 \qquad
 A=u-h,\quad V=u+h,\quad B=f+h,\quad C=f-h.
$$

Here $A,B$ inside the displayed array are scalar coordinates. Indeed the seventh and sixth products impose $A+B=C+V$ once trace and the two off-diagonal conditions are imposed. The remaining old equations follow by substitution. For general $r$, add $-r_{ii}/4,+r_{ii}/4$ to the upper-right and lower-left entries of each **diagonal output block**, and fill the two zeros in the displayed array by $r_{12}/2,-r_{21}/2$ respectively. This is the entire nine-space perpendicular to the seven purchases. The norm on $K$ is

$$
 5u^2+11h^2+6f^2+(P^2+Q^2)/2.
$$

On $K$ the squared projection error divided by $t^2$ is the squared norm on the missed space of one of
$P,Q,(3A\pm P)/2,(3V\pm Q)/2,B,C,2B,2C$.
The table gives simultaneous witnesses. In the middle column take the span in coordinates $(u,h,f,P,Q)$. In the second row $x=\sqrt{39/19}, y=\sqrt{57/13}$. The first row uses the [earlier integral vector](campaign59_gocstep.md#the-exact-last-threshold-for-the-perturbed-metric).

| Missed dimension $k$ | Subspace | Largest squared slope |
|---:|---|---:|
| 1 | $(4,0,3,0,0)$ | $18/67$ |
| 2 | $(1,0,\sqrt{11/19},x,x)$ and $(0,1,0,y,-y)$ | $12/25$ |
| 3 | $(1,0,-13/\sqrt{91},113/28,113/28)$ and $(0,1,0,7/4,-7/4)$ and $(1,0,5\sqrt{91}/78,0,0)$ | $18/25$ |
| 4 | $3(P+Q)+2f=0$ | $56/55$ |
| 5 | all of $K$ | $2$ |

For a basis written as rows $N$ in the sixteen coordinates, evaluate a functional on them to give a row $L$. Its squared norm on the span is $L(NN^\top)^{-1}L^\top$. This checks the table with only square roots. The [verifier](sixty/turnprice.py) does the arithmetic directly against each of the 28 original targets. Rows two and three attain the simultaneous inequality exactly. It matters that the missed subspaces can be different at each price. There is no assumption of a nested sequence of approximations.

## Bounding the four-dimensional transition

On any four-plane of $K$ the weighted sum of squared restricted norms of $P,Q,2B,2C$ with weights $1/2,1/2,3/4,3/4$ is at least
$2+(3/2)(34/33)-1=(5/2)(56/55)$.
Indeed the full norms squared are $2,2,34/33,34/33$, respectively. Passing to the hyperplane loses the weighted sum of squares evaluated at its unit normal. That sum is
$(P^2+Q^2)/2+6(f^2+h^2)\le1$.
This proves sharpness with $D$ exact.

There is a useful stronger bound when $D$ may be distorted. Drop the $r$ terms from four orthonormal missed directions to map them into $K$. Write $\eta=\tfrac12\sqrt{\sum_{ij}\|r_{ij}\|^2}\le\epsilon$. The dropped matrix has Frobenius norm at most $\eta$. Therefore the four remaining vectors are independent, with least singular value at least $1-\eta$. The same weighted sum on those vectors is at least $(1-\eta)^2(5/2)(56/55)$. In the other direction, the old two signs give
$t^2\|P\|^2+\|r_{11}\|^2\le\epsilon^2$ and likewise for $Q$. For the other two, use $2B=w-r_{12}/2$ and $2C=w'-r_{21}/2$. Expanding and paying for the mixed term gives
$t^2\|2B\|^2+(1-t^2/4)\|r_{12}\|^2\le\epsilon^2$
and the corresponding inequality for $2C$. Every $r$ thus has weighted coefficient at least $1/2$. Consequently

$$
 (5/2)\epsilon^2\ \ge\
 (5/2)(56/55)t^2(1-\eta)^2+2\eta^2.
$$

Minimizing over $\eta$ proves
$t^2\le (55/56)\epsilon^2/(1-5\epsilon^2/4)$.
Before using the eigenspaces, the resulting bracket for the transition from twelve to thirteen has width below $6.3\times10^{-10}$ in $t$.

## Closing the four-dimensional transition

The preceding bracket came from discarding the direction of the correction. Retain the entire nine-space perpendicular to the seven purchases. Let $T=t^2$, $e=\epsilon^2$ and let $\lambda$ be the smaller generalized eigenvalue in the block below. The sum of the four smallest eigenvalues gives **the exact threshold**. It is

$$
 T_4=\frac{\sqrt{501759884800009}-22399977}{20800000},
 \qquad
 0.000991031210257914<\sqrt{T_4}<0.000991031210257915.
$$

This lies strictly above the best threshold with $D$ exact. [Witnesses and gain](../artifacts/campaign60/turnedge.json) · [Verification](sixty/turnedge.py) · [Independent check](../test_composition60_turnedge.py).

Write $a=(r_{11}-r_{22})/2$, $c=(r_{11}+r_{22})/2$, $d_i=r_{12},r_{21}$ for the two off-diagonal residuals. Use the same weights $1/2,1/2,3/4,3/4$. The weighted inequalities of the preceding section bound by $5e/2$ the trace over four orthonormal directions of the quadratic form

$$
 L=T((P^2+Q^2)/2+6f^2+6h^2)+a^2+c^2+
 \tfrac34(1-T/4)\sum d_i^2 .
$$

Orthonormality uses the full squared norm

$$
 G=(P^2+Q^2)/2+6f^2+11h^2+5u^2+ha-uc+
 (a^2+c^2+\sum d_i^2)/4 .
$$

In $u,c$ one eigenvalue is zero. In $h,a$ the smaller eigenvalue $\lambda$ minimizes
$(6T h^2+a^2)/(11h^2+ha+a^2/4)$. Its determinant equation is

$$
 (6T-11\lambda)(1-\lambda/4)-\lambda^2/4=0.
$$

For $T>0$ this eigenvalue is positive and at most $6T/11$. The larger eigenvalue in either two-dimensional block is at least four, by restricting to the residual axis. The off-diagonal residual axes have eigenvalue $3(1-T/4)>T$. The remaining triple $P,Q,f$ has eigenvalue $T$. The four lowest thus sum to $2T+\lambda$. In a $G$-orthonormal eigenbasis any four-plane puts weight in $[0,1]$ on each eigenvalue with total four, proving the trace lower bound. Since $\lambda$ is nondecreasing in $T$, the threshold equation $2T+\lambda=5e/2$ is unique. Substitution gives the stated positive root with $0<\lambda<T$.

For equality take $T=T_4$ and

$$
 \gamma=\frac{\lambda}{2-\lambda/2},\qquad
 H=11+\gamma+\gamma^2/4,\qquad
 \eta=\sqrt{\frac{4T}{e-4T/H}-6}.
$$

Take the plane $c=d_1=d_2=0$, $a=\gamma h$, $P+Q=-2\eta f$. This retains the minimizing $h,a$ line and the two required directions in the triple. Both off-diagonal maxima are exactly $4T(1/H+1/(6+\eta^2))=e$. The two diagonal $P,Q$ readings have equal squared errors and their $r$ directions are perpendicular to their slopes. Trace equality forces both errors to equal $e$ as well. The other diagonal errors are at most

$$
 9T/20+(\gamma+(3/2-\gamma/4)\sqrt T)^2/H
       +T(1+\eta^2/(6+\eta^2))/4<e.
$$

The formula follows by using the residual correction to $(3A\pm P)/2$ and $(3V\pm Q)/2$ and the orthogonal coordinates $u,h,f,(P-Q)/2$. At zero the only residual has squared size $\gamma^2/H<e$. Convexity covers the entire interval with the new plane held fixed.

For this plane the [second verifier](sixty/turnedge.py) uses the same seven new seeds as for the untilted four-plane. It brackets a new determinant root within **one thousandth** either side of the stored centre, using interval signs through 85 bisections. The gain proof below certifies every two-loss readout. The stronger lower bound at zero with two losses and $D$ exact still uses the original untilted four-plane.

The same eigenvalue sum does not settle the first transition. Taking five eigenvalues here gives $3T+\lambda$, still less than $5e/2$ at $T=e/2$. Weighting the two off-diagonal costs separately is essential there.

## A strict saving by relaxing the old answer

The first price has a surprise. With eleven products and all unperturbed answers exact, the missed space is $K$ so the maximum $t$ is $\epsilon/\sqrt2$. Relaxing exactness strictly increases it. This remains true with twelve installed and one disclosed loss. Before the spectral improvement below, the first upper and lower bounds on the **largest feasible** $t$ are

$$
 \epsilon\sqrt{(1+\beta^2/2)/2}
 \ \le\ t_{\max}\ \le\
 \epsilon\left(2-\frac{\epsilon^2}{2}\frac{1-(17/33)(1-\epsilon)^2}
                                      {1-\epsilon^2/4}\right)^{-1/2},
 \qquad \beta=0.00049218.
$$

Here and below a bound on the largest feasible value also applies to the supremum if attainment is unknown. The endpoints are about $0.0007071068240091$ and $0.0007071068241325$. Their gap is under $1.4\cdot10^{-13}$. The previous exact-$D$ endpoint was $0.0007071067811865$.

**Necessity.** Choose five orthonormal missed directions. The operation of dropping $r$ from them has least singular value at least $1-\epsilon$, as above, and now fills all of $K$. Thus both $\|2B\|^2,\|2C\|^2$ on the five directions are at least $(34/33)(1-\epsilon)^2$. Assuming $t\ge\epsilon/\sqrt2$, either off-diagonal $r$ has squared norm at most
$\epsilon^2(1-(17/33)(1-\epsilon)^2)/(1-\epsilon^2/4)$
by the two signs. Next take two orthonormal directions with $A=B=C=0$, so $V=0$. On those two the norm formula is exactly

$$
 2=(\|P\|^2+\|Q\|^2)/2+
 (\|r_{11}\|^2+\|r_{22}\|^2)/8+(\|r_{12}\|^2+\|r_{21}\|^2)/4.
$$

The first two terms together are at most $(\epsilon/t)^2$ by the signs for $P,Q$. This proves the claimed upper bound.

**Sufficiency.** Tilt $K$ by setting $r_{12}=\beta P,r_{21}=\beta Q,r_{11}=r_{22}=0$. The coefficient of $P^2+Q^2$ in its metric grows from $1/2$ to $1/2+\beta^2/4$. Thus the diagonal $P,Q$ readings become slightly easier. The diagonal companions are already strictly cheaper. The largest possible squared off-diagonal error is bounded by

$$
 t^2(34/33)+2\beta^2(1+t/2)^2.
$$

This stays below $\epsilon^2$ at the proposed endpoint. The direct exact check covers all rows there and at zero. Convexity covers the interval. This argument would fail if no actual products realized that perpendicular space.

**Building the products.** Write $x|y$ for a rank-one purchase. Start from the old seven plus the following five, in the same row order.

$$
\begin{aligned}
 &(0,1,0,0)\mid(0,1,0,0),\qquad (0,0,1,0)\mid(0,0,1,0),\\
 &(1,-1,-1,1)\mid(1,1,1,1),\quad (1,1,-1,0)\mid(1,1,-1,0),\\
 &(0,1,-1,-1)\mid(0,1,-1,-1).
\end{aligned}
$$

The old seven already annihilate the tilted space. Adjust each new product separately. With the five unit coordinate vectors of $K$ in order $u,h,P,Q,f$, let $F_0(x,y)$ be the five pairings with $xy^\top$ and $J$ their derivative at the listed pair $v$. Direct rational arithmetic gives $JH=I$ for $H=J^\top(JJ^\top)^{-1}$ and maximum row sum of $|H|$ at most $5/2$ for all five. Define $F_\beta$ using the tilted basis. For $\|z\|_\infty\le0.0003$, set $s=0.00075$. The continuous map

$$
 z\longmapsto z-F_\beta(v+Hz)
$$

has maximum norm bounded by $16s^2+\beta(1+s)^2/2<0.0003$. Indeed the first derivative cancels, each untilted matrix has entrywise absolute sum at most sixteen and a tilt moves just one entry in each affected matrix. Brouwer's theorem supplies a fixed point in the box. One can also iterate the map, whose Lipschitz bound there is $(5/2)(32s+\beta(1+s))<1$. Every product row changes by absolute sum at most $16(2s+s^2)<1/40$. The same bound includes the tilted basis rows. The gain check below works throughout these boxes, for any single loss. This proves existence with a convergent real construction, without assuming that floating-point products annihilate the space exactly.

## The remaining interval at eleven

Return the spectral argument to the first price. It gives the following rational bracket for the supremum of $t$ at eleven products and also at twelve with one loss.

$$
\begin{aligned}
 t_- &=0.000707106824041502651765738,\\
 t_+ &=0.000707106824041502651765760 .
\end{aligned}
$$

The first is attained, the second is impossible, and the difference is $2.2\cdot10^{-26}$. These are exact rational certificates, given in [the program](sixty/turnlimit.py), [the receipt](../artifacts/campaign60/turnlimit.json) and [the independent check](../test_composition60_turnlimit.py). Resolving the small interval still requires an argument. The gain cap and the original normalization remain fixed.

**Why change the weights?** The four-dimensional calculation used all four active forms at comparable prices. At eleven the two diagonal slopes already meet the budget while the off-diagonal ones have room. Weight each diagonal by $1/2$ and each off-diagonal by $w$ of order $t^2/4$. The latter choice balances the price of an unused residual direction against the diagonal slope. For $T=t_+^2$ put

$$
 w=0.000000125000001364749393914,\qquad
 \nu=0.000000235294129915074929714 .
$$

Write $p=(P+Q)/2,\ q=(P-Q)/2$ locally, and put $r=(d_1+d_2)/2,\ s=(d_1-d_2)/2$. For the active off-diagonal slopes $x+d/2$, with $x=2B,2C$, take the convex combination of the two squared errors $(d\pm t_+(x+d/2))^2$ with difference of weights $(\nu-T/2)/t_+$. Its absolute value is below one. This produces $Tx^2+2\nu xd+(1-T/4+\nu)d^2$. Average the two signs equally on the diagonals. Feasibility at any greater parameter implies the same inequalities at $t_+$ by the two signs, regardless of what decoder was used.

Use the same full metric $G$ as for the four-dimensional calculation. Its diagonal in the order $p,q,f,h,u,a,c,r,s$ is $(1,1,6,11,5,1/4,1/4,1/2,1/2)$ and the two mixed terms remain $ha-uc$. The weighted form is now

$$
 L=T(p^2+q^2)+8wT(f^2+h^2)+a^2+c^2+
 2w(1-T/4+\nu)(r^2+s^2)+8w\nu(fr+hs).
$$

Its trace on five missed directions must be at most $(1+2w)e$. Count negative pivots of $L-zG$ in the seven coordinates after $p,q$, using exact symmetric elimination. At

$$
 z_1=4.54545464274301099\cdot10^{-14},\quad
 z_2=8.33333351169545886\cdot10^{-14},\quad T
$$

the counts are respectively one, two and three. The two omitted eigenvalues equal $T$. Since $L$ is positive semidefinite, the five smallest eigenvalues therefore sum to at least $z_1+z_2+2T>(1+2w)e$. This proves the upper bound.

**A different kind of tilt.** Instead of adding two independent diagonal signals to the off-diagonal residuals, add just their difference with opposite signs. At $t_-$ use $a=c=0$ and

$$
 r=-0.00000047058828635841326648947328957\,f,\qquad
 s=-0.00000047058825070778582933958990341\,h
       +0.0006963106659458703579700\,q .
$$

The small multiples of $f,h$ make opposite signs almost equally expensive. These rational numbers were selected by balancing the two active pairs and the eigenvalue constraint. The first numerical proposal failed the exact off-diagonal test by about $1.35\cdot10^{-23}$ after a floating division. Recomputing the candidate at higher precision and retaining rational endpoints gave the stated successful test. No rounding allowance is added to the requested tolerance.

Evaluate all 28 squared errors on the new rational plane at zero and $t_-$ using its exact Gram inverse. All are strictly below $e$. For the same five pairs as before, the largest entrywise sum of a change to any basis matrix in $u,h,P,Q,f$ is less than $0.000349$. Increase the fixed-point box to $0.0004$, giving displacement at most $0.001$. The resulting bound $16(0.001)^2+0.000349(1.001)^2<0.0004$ again gives existence. Each product row changes by less than $0.033$ in absolute sum. For each of the twelve deletions the exact rational inverse at the centre, with this enlarged radius, gives gain below 100 even when charging all sixteen coordinates of the intermediate decoder. This argument also protects the original products against erasure. It leaves the separate question of thirteen purchases against two losses open.


## Where a second spare fails

Suppose the unperturbed turn and ordinary product are required **exactly** at $t=0$. Thirteen installed products with any two losses cannot work. In fact, after any two new slots disappear, the surviving eleven must span exactly $K^\perp$. This follows because the old seven plus the four $D$ targets have rank eleven by the [four private coordinates](campaign59_gocstep.md#stability-under-a-genuine-metric-change). Hence every product must lie in $K^\perp$.

The geometry of **rank one** inside this space matters. Over the reals the nonzero products there belong to just four families, up to scale.

| $x$ | $y$ |
|---|---|
| $(a,b,0,0)$ | $(0,b-a,0,a)$ |
| $(0,0,a,b)$ | $(b,0,a-b,0)$ |
| $(a,b,-a,-b)$ | $(a,a,-b,-b)$ |
| $(a,b,-b,a-b)$ | $(a,b,-b,a-b)$ |

For verification take $x=(a,b,c,d)$, $q(a,b)=a^2-ab+b^2$, $s=ac-ad+bd$. The five equations for $y$ come from the coefficients of $A,B,C,P,Q$ after eliminating $V$. On doubling those equations, two maximal minors are $4q(a,b)(s+q(c,d))$ and $-4q(c,d)(s+q(a,b))$. With both pairs nonzero, positivity gives $s=-q(a,b)$ and $q(c,d)=q(a,b)$. The line and ellipse have the two displayed solutions, distinct for every nonzero pair. With one pair zero the first two rows apply. Substitution gives the stated null vectors. The equation matrix has rank three on each family. For instance the sum of the squares of its three-row minors is a positive homogeneous sextic for each family, checked in the [independent test](../test_composition60_turnprice.py) by excluding real roots in one affine chart and checking infinity.

Each family spans at most three dimensions by quadratic dependence on $a,b$. Among thirteen purchases some four therefore have dependent rows. Delete two new products outside these four. At least two of the six new products are still available, so all seven original purchases remain. The remaining eleven are dependent, a contradiction. Fourteen suffice by the four-plane construction, which reproduces $D$ exactly. Use the explicitly listed twelve products without any tilt ($\beta=0$) for the single-loss case. The same gain certificate applies to the centre of each box. Combined with the preceding lower bounds, the exact cost at zero for zero, one and two losses is **11, 12, 14**. With ordinary tolerance the second-loss lower bound remains thirteen. The dependency proof uses exact membership and does not settle that one-product gap.

## How to verify the witnesses

The [integer seeds](sixty/_turnseeds.py) give all additional purchases for $k=0,\ldots,4$. For $k\le3$ take the given left factor $x$ and form the rows $x^\top N_i$, treating each missed direction as a four by four matrix. Pad to three rows as recorded. Use their alternating three-column minors for the right factor $y$, multiplying it by the last seed entry over $10^6$. For $k=4$ the last component of $x$ is instead a real zero of the determinant of those four rows. The seed contains the first three components, a root centre in millionths, a zero-based row to omit before taking minors, and the multiplier numerator over $10^7$. Opposite signs one millionth either side and 100 steps of exact bisection bracket a root. The minors supply the missing equation as well because the full determinant vanishes. The scales of the new purchases are part of the witness. The seven old products and the target retain their original units. Rescaling new inputs is allowed here. A bound on their coefficients or on noise before multiplication would be a different experiment.

For every maximal allowed deletion form the square matrix $B$ of surviving purchases followed by the missed basis. Inverting computes the exact projection decoder in the first $16-k$ columns of $B^{-1}$. A rounded inverse alone would be insufficient. Write $L=2^{36}$, enclose $B$ about $J/L$ with integer $J$ and row-sum radius $\delta$. For $k<5$ interval arithmetic checks $\delta=16/L$. For $k=5$ the centre entries are exact dyadics, and the tilt estimate allows $\delta=\lfloor L/40\rfloor/L$ since the actual bound is below $0.0241$. Let $R/L$ be the proposed inverse and use maximum absolute row sum throughout. Check with integers that

$$
 \rho=\|L^2I-JR\|_\infty/L^2+\delta\|R\|_\infty/L<1.
$$

This proves invertibility. For target $T$, put $w=TR/L$. The absolute decoder sum is bounded by the sum on its first $16-k$ entries plus $\|w\|_1\rho/(1-\rho)$ by the geometric series. The check covers both endpoints up to $1/500$ for $k\ge1$ and $1/16$ for $k=0$. Affinity handles all intermediate $t$. All deletion choices include losses among the original seven. To install fewer spares, omit new products at the start and count them as the first deletions. For necessity, consider only losses of new products, leaving all seven mandatory ones.
