# Finite calibration at the nine sites

[Commitments](sixtyone/displaced.md) · [Earlier leading prices](campaign60_polelimit_phase.md) · [Direct readout](campaign60_polelimit.md) · [Finite optimization](sixtyone/displacedphase.py) · [Exact proposals and bounds](../artifacts/campaign61/displacedphase.json) · [Physical replay and tangent checks](../test_composition61_displacedphase.py)

The best common third phase in the limiting experiment was $225^\circ$ for all three error laws. **At a finite displacement the three prices require different adjustments.** For example at $+10^{-6}$ the best one-error design in our certificates uses a negative half-angle tangent of magnitude $2.41421291255737$. On the same-site pair the magnitude increases to $2.41421293733141$. Even the all-pairs design differs from the one-error choice in the fourteenth decimal place. Installing the one-error design on that task costs more than its certified optimum.

The individually adjustable library makes a more pronounced change. A fourth phase can be placed within $4.1\cdot10^{-6}$ radians of a primary. This allows the contacts on $bdi$ to attain the same tightly bounded prices under either one or two deletions. The potential cost of inverting nearly coincident phase directions enters the proof.

## Prices at actual displacement

Use the [original normalization and placement rule](campaign60_polelimit.md#the-physical-question) throughout. Optimize before the placement and erasures are disclosed. The adversary can omit the two helpers on a line and concentrate the loss at the remaining site. The linear decoder knows the survivors but has no error locations. One error costs the largest absolute coefficient for a single output. Two at one site cost the largest sum on distinct products there. Two anywhere cost the largest sum over all distinct products. Maximize over all outputs. The table gives the optimum times $|\varepsilon|$ at each actual displacement, with absolute uncertainty below $10^{-10}$ in the displayed units. With absolute input error bounded by $\sigma$, multiply by $\sigma/|\varepsilon|$. Each row applies for either one or two erasures with the respective number of helper purchases.

| Displacement | Phase choice | One error | Two, same site | Two anywhere |
|---|---|---:|---:|---:|
| $-10^{-6}$ | Common |108.19428594166|184.69921114420|216.38855198210|
| $+10^{-6}$ | Common |108.19595390796|184.70205854086|216.39188791464|
| $-10^{-6}$ | By site |80.30194603961|137.08399227647|149.83662020955|
| $+10^{-6}$ | By site |80.30110519766|137.08256456996|149.83794676970|

For each entry the archive stores two outward integers with denominator $10^{14}$, at distance at most three units. The lower bound is over **all** eligible real phases. The upper endpoint uses the corresponding rational half-angle tangents in `designs`. Entries `one`, `same` and `two` optimize the corresponding columns separately. Their `local` versions allow site-dependent choices. The other columns of a receipt report the cost of using **that design** on the other objectives against their universal lower bounds. The estimated cost on each displayed maximizing event is also a lower bound for that particular design to within two units of the upper endpoint, by the same forced coefficients. The direct original monomial replay is a numerical cross-check.

## The finite response on a line

Use $V(u)=(1-u)/(1+u)$ and $q=1+\sqrt2$, $k=1/q$. Install phases $1,i$, then $d(u)=(1+iu)/(1-iu)$ and at the relevant sites $d(w)$. The real factors producing any such phase are the previous factors multiplied by $1+iu$ and its reciprocal. Any surviving pair must be real-linearly independent.

At site $h$ write $X_h+iY_h=\Gamma_h$ for the current column of the desired readings. Force sums on a triple $T$, with one contact $d$ and two primary pairs elsewhere. For each of the six possible survivor pairs in order $01,02,12,03,13,23$, normal coordinates are
$$
 (1,1),(1,u),(V(u),1),(1,w),(V(w),1),
 \left(\frac{1-uw}{1+uw},\frac{u+w}{1+uw}\right).
$$
Only the first three are needed under one deletion. Denote the normal at the contact by $(r,s)$. The forced sum at a site is the dot product of its normal with $(X,Y)$. For the other six sites, interpolate the sums affinely on the **displaced** chart. Set
$$
 L_{hi}=\varepsilon\frac{\det P_{T,i\leftarrow h}}{\det P_T},\qquad
 v_h=\sum_{i\in T} L_{hi}(r_i X_i+s_i Y_i)-\varepsilon(X_h+Y_h)
       = A_h+B_h r+C_h s .
$$
Here $P_i=(1,\Re x_i,\Im x_i)$. A helper with just three phases and $d(u_h)=c+is'$ has the unique three coefficients, already multiplied by signed displacement,
$$
 \varepsilon X_h-c\,a_h v_h,\qquad
 \varepsilon Y_h-s'a_h v_h,\qquad
 a_h v_h,\qquad a_h=\frac{1+u_h^2}{2u_h(u_h-1)} .
$$
Thus the third magnitude is $K(u_h)|v_h|$ with $K=|a|$. This exact identity replaces the leading cofactor factorization, which no longer holds for all six recipients simultaneously. A single vulnerable site and two omissions force **these** coefficients at the other six. Every lower test below is performed on that legal placement. Extra fourth phases on healthy sites can be ignored in the upper constructions.

## Why the common optimum can be enclosed by two tests

Concentrate damage at $e$ on $def$. Keep the entries at $h=c,i$ separately. For column 13 with normal $(1,u)$ or column 4 with normal $(V(u),1)$ the third-coordinate obstruction before $K$ has the form $|A+B t|$, where $25<A<26$ and $118<B<119$. The constants can differ at each site and column. The sign of both has been reversed where necessary.

Only $u<-1$ can be competitive. In $(0,1)$ the cost of the primary pair alone has factor $K\ge q$. Elsewhere outside $u<-1$ put $x=\max(u,V(u))>1$. Here $K(u)=K(x)$ decreases to $1/2$. For $x\le2$ use $K(2)=5/4$ with the primary pair. For $x>2$ use $(A+2B)/2$. For two arbitrary errors add the two sites on the same column. For a pair at one site, the sum is at least $(1+1/\sqrt2)$ times the third magnitude minus $9\cdot10^{-6}$, by taking the larger phase coordinate. These inequalities exceed the displayed upper bounds.

Put $x=-u$, $y=-V(u)=(1+x)/(x-1)$, so $x,y>1$ and $K(-x)=K(-y)$. The magnitude on column 13 is bounded below by
$$
                 K(-x)(Bx-A)
$$
and on column 4 by its counterpart in $y$. Both functions increase in their own variable for all values above one. Differentiating the expression after clearing positive factors gives $B(x^4+2x^3-x^2)+A(-x^2+2x+1)>0$. For a single error maximize these bounds over the two recipients. For two unrestricted errors add them. For two errors at one site use either companion of the third coefficient. The resulting signed lower bounds for the $x$ branch are
$$
   \frac{x}{x+1}(Bx-A)+\sigma\varepsilon X_h,\qquad
   \frac{x+1}{2x}(Bx-A)+\sigma\varepsilon Y_h
$$
with $\sigma$ the sign of the third coefficient. The $y$ branch interchanges the companions. Again both increase. The underlying identity is $(1-c)K(-x)=x/(x+1)$ and $(1-s')K(-x)=(x+1)/(2x)$.

At **any** proposed $x_0$ take the smaller of the two lower bounds from $x_0$ and its partner $y_0$. Every candidate has either $x\ge x_0$ or $y\ge y_0$. Bisection finds tight proposals. The receipt verifies the upper bound against the entire envelope, including the fourth phase at $w=-1/4$. The rational common control $u=-12/5$ costs over $108.90$ in the one-error case for both signs.

## Why allowing local choices introduces a new contact

The decisive new source is $b$ with recipient $e$, even though $e$ itself was the obstruction for the common bank. Here are the restrictions used to avoid assumptions about proximity to the leading minimizer. It is enough to consider bills below $80.4,137.2,150$ respectively.

1. At $e$ we must have $0<u_e<1$ and hence $K(u_e)\ge q$. With $u_e<-1$ the previous two diagonal tests on $c,i$ force at least $k(118q-26)$ each on a common column. In the remaining intervals split $x=\max(u_e,V(u_e))$ at $r=1.435$ for the first two laws and $r=1.33$ for two errors anywhere. Below it use the primary $bdi$ obstruction of magnitude above 33 at $e$ times $K(r)$. Above it use $k(25+118r)$ on both $c,i$. The same-site bound in the previous section applies in both tests.
2. For two errors anywhere we also need $z=\max(u_f,V(u_f))\in(1,2.7)$. Inside $(0,1)$ the primary $bdi$ obstruction exceeds $73q$. In the third quadrant the $f$ contact on $def$ charges both $c,i$ at least $k(169+25q)$. For $z>1$ on either remaining branch use column 4 or 13 according to which parameter equals $V(z)<0$. On that column add the two lower bounds $k(C-DV(z))$, using each site's own $169<C<170$ and $25<D<26$. The smaller of the two column sums is increasing and already above 150 at $2.7$ by the actual constants.
3. At $b$ we must have $u_b<-1$. As a recipient on $def$ the primary response before $K$ exceeds 46. This excludes $(0,1)$ using the same-site pair as needed, and excludes $1<\max(u_b,V(u_b))\le1.2$. For a larger positive parameter the $bdi$ test at $e$ alone exceeds 81. For two unrestricted errors the same column at $f$ adds enough even at factor $K(2.7)$, and the same-site estimate exceeds 138 at $e$.

For $x=-u_b$ and $y=(x+1)/(x-1)$, take columns $4,8,13,17$ on line $bdi$. The branch of $v_h$ on $(1,-x)$ has signed lower bound
$$
           |C_h| x-\operatorname{sgn}(C_h)(A_h+B_h)
$$
on the absolute value. Use the other branch $( -y,1)$ with $B_h,C_h$ exchanged. For one error take the maximum on each branch at $e$ and multiply by $q$. As before the smaller of the two at a chosen crossing is a lower bound everywhere. These two contacts force $x$ close to $1.836389$ or $3.391237$ depending on the sign. Both choices are far from the limiting control $q$.

For two errors anywhere weight the simultaneous tests at $e,f$ on a common column by $q,K(z_0)$ respectively. This is a lower bound for $z\le z_0$ on maximizing over columns and taking the lesser of the two crossing tests. For $z\ge z_0$ use the increasing $def$ test from step 2. Take the smaller. The program alternates the two balances three times to propose $x_0,z_0$. No convergence assumption is used. At the positive displacement the cheaper orientation takes $u_f=V(z_0)<0$. At the negative displacement it takes $u_f=z_0>1$.


## A pair at the same site needs a second variable

Write $z=u_e\in(0,1)$ for this section only. Use either companion of the third coefficient at $e$. If $m x+b$ denotes the preceding signed lower test and $\sigma$ the chosen sign, the two lower bounds are
$$
          \frac{m x+b}{g_i(z)}+t_i,\qquad
          g_0=z(1-z),\quad g_1=\frac{2z(1-z)}{(1+z)^2},
          \quad (t_0,t_1)=\sigma\varepsilon(X_e,Y_e).
$$
They follow by adding the corresponding signed primary entry to the signed third magnitude. The same expressions apply for $y$, with the sign and slope of that branch. The two additive offsets make the leading ratio $1+1/\sqrt2$ insufficient.

Suppose the bill were at most $H$. Each left test gives
$$
       x-1\le L(z)=\frac{(H-t_i)g_i(z)-b-m}{m}.
$$
Each right test gives $y-1\le R(z)$ in exactly the same way. All tested $m$ are positive. As $(x-1)(y-1)=2$, necessarily $L,R>0$ and $LR\ge2$ for every such pair. Both $g_i$ are concave on the interval. For the second, $g_1''=12(z-1)/(1+z)^4$. Thus $\log L+\log R$ is concave on its positive domain, which is an interval. At the proposed $z_0$ it suffices to find two tests with positive $L,R$ and product below two, one with positive derivative of the product and one with negative derivative. The first excludes all $z\le z_0$, the second excludes $z\ge z_0$. This proof does not require the numerical optimizer to find or identify every active inequality.

The certificates in `veto` give the left column and companion followed by the right column and companion. At positive displacement they are $(8,0,4,1)$ and $(8,1,4,1)$. At negative displacement they are $(13,1,13,0)$ and $(13,1,13,1)$. These are two explicit measurements of a higher-order constraint. Testing only one active column or dropping the $\varepsilon X,\varepsilon Y$ offsets would erase the effect.

## Upper checks and outward rounding

Each proposed menu is evaluated on all nine exceptional triples, all contacts per triple, all eighteen outputs, and every allowed survivor pair. The two errors anywhere always use one common output. The lower proof can use the first three survivor pairs even for two losses. For the upper bound we test all six pairs in that experiment, including the additional phase near the primary at $b$. There are three further checks.

* Every primary or helper coordinate of $\Gamma$ has real and imaginary parts bounded by 9. On the proposed menus each normal has coordinate sum in absolute values below 8. At any forced site, inversion of two phase directions costs less than 6 per coefficient **after scaling**. This follows by the two-by-two adjugate test in `guards`. On an ordinary triple the sum of absolute interpolation coefficients, after scaling, is below $30\cdot10^{-6}$, so scaled sums cost less than $.00216$. The three-phase helper formula with $K<3$ suffices outside it.
* With at most two forced sums and damage split across two sites, the forced pairs are primary. Pad by prescribed zero sums to a stable triple. For every pair of sites some extension has maximum scaled interpolation row sum below $8\cdot10^{-6}$. The resulting unscaled sums have size at most $8\cdot18=144$. Every remaining three-phase inverse is checked by determinants with right sides bounded by $(9,9,144)$. Each scaled coefficient is below 42, hence even two errors cost below 84. This check is needed because an inverse near the primary can be very large. An incomplete erasure pattern can be extended to a full one within the same placement.
* For a concentrated loss with fewer than three forced sites, all other sites have their first three phases available. Drop one helper on each of enough other sites to force a triple. The possible contact normals have already been tested. Undamaged omissions use the primary normal. These cases exhaust the [rank-valid placement rule](campaign60_polelimit_phase.md#what-is-optimized).

For the geometry, start from the [isolating intervals and velocities](fiftynine/poles.py) and the [continuation equation](campaign60_polelimit.md#uniform-control-at-equality). At each sign of $\varepsilon$ enclose $x=x_0+\varepsilon(v+\varepsilon d)$ in the same fixed-point chart. With $w=v+\varepsilon d$, $a=1/x_0^2+x_0/2$, set
$$
  g=\frac1{x_0^2(x_0+\varepsilon w)}-\frac14,\quad
  b=g w^2,\quad d\longmapsto
     \frac{\bar a b-\bar b}{|a|^2-1}.
$$
The first interval pass on the square of radius 4096 checks the image lies inside and the Euclidean derivative norm is below one half. Nine further contractions narrow the enclosure. Invert the finite moment matrix on the resulting intervals with a pivot excluding zero on every step. Recompute the interpolation determinants for all 84 triples. The script uses 68 decimal places in interval arithmetic. The numerical interval implementation is trusted.

Let $T=10^{22}$. Store each coordinate of $\Gamma$ and each $L_{hi}$ with radius $2/T$, checking the outward inequalities directly. We have $|L_{hi}|<16$ on exceptional triples. In units $1/T$ one rounded product of such a coefficient with a real or imaginary coordinate of the target has error below 52. The sum of the two such products per site and the signed local terms gives each $A,B,C$ error below 500 units, and each signed local term error below 4. In the lower tests shave 2,000 units from slopes and intercepts before multiplying unbounded parameters and 10 units from the local offsets. In the upper tests truncate each phase normal and each multiplier $a,ac,as'$ separately to the same grid. The normal bound 8, multiplier bound 3, input bounds 16 and 9 and at most six interpolation products give error below $10^5$ units even for a sum of two coefficients. Add $10^6$ units before rounding up to the reporting grid. Thus pricing the selected libraries makes no small-angle approximation. The lower tests do not require a fixed minimum angle.

**Return.** The active source at $b$ appears because a small displacement tilts a reading that was insensitive to that coordinate at zero. Try the same exchange of donor and recipient on the retained seven-product error problem. In reverse impose a physical angular margin or a bound on inverse coefficients at every helper rather than only on the final answers. The first crossing where the nearly coincident fourth phase stops paying is a concrete next test. The enclosures here cover the two stated displacements. They do not prove a continuous family of optimal phases or uniqueness.
